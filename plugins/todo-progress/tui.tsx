import { Plugin } from "@opencode/plugin/tui"

/**
 * Progress bar in the session title.
 *
 * TUI plugin slots render once at mount, so a footer contribution cannot update
 * live. The session title is host state and updates live everywhere it is shown
 * (tab bar, session list, terminal title), so the bar lives there.
 *
 * Source of truth: the last `todowrite` tool part in the session's message
 * history — which also makes old sessions work the moment they are opened.
 * `todowrite` reaches the local store only after a sync, so the plugin re-syncs
 * every open session on a short timer.
 *
 * Title shape: `███░░ 2/3 · <original title>` while the plan is unfinished, and
 * the original title alone once every item is completed or cancelled. The
 * original title is recovered by stripping the bar, so a manual rename is
 * picked up on the next tick instead of being overwritten.
 */

type Todo = { content?: string; status?: string }

const CELLS = 5
const PREFIX = /^[\u2588\u2591]+ \d+\/\d+ \u00b7 /

function latestTodos(messages: readonly any[] | undefined): Todo[] {
  if (!Array.isArray(messages)) return []
  for (let i = messages.length - 1; i >= 0; i -= 1) {
    const content = messages[i]?.content
    if (!Array.isArray(content)) continue
    for (let j = content.length - 1; j >= 0; j -= 1) {
      const part = content[j]
      if (part?.type !== "tool" || part?.name !== "todowrite") continue
      const todos = part?.state?.input?.todos
      if (Array.isArray(todos)) return todos
    }
  }
  return []
}

function progressOf(todos: Todo[]): { bar: string; done: number; total: number } | undefined {
  const counted = todos.filter((todo) => todo.status !== "cancelled")
  const total = counted.length
  if (!total) return undefined
  const done = counted.filter((todo) => todo.status === "completed").length
  const filled = Math.round((done / total) * CELLS)
  const bar = "\u2588".repeat(filled) + "\u2591".repeat(CELLS - filled)
  return { bar, done, total }
}

export default Plugin.define({
  id: "todo.progress",
  setup(context) {
    const seen = new Set<string>()
    const busy = new Set<string>()

    const targets = () => {
      const ids = new Set<string>(seen)
      try {
        if (context.ui.tabs.enabled()) {
          for (const tab of context.ui.tabs.list()) ids.add(tab.sessionID)
        }
      } catch {}
      return [...ids]
    }

    const apply = async (sessionID: string) => {
      if (busy.has(sessionID)) return
      busy.add(sessionID)
      try {
        await context.data.session.sync(sessionID).catch(() => {})
        const info = context.data.session.get(sessionID)
        if (!info || typeof info.title !== "string" || !info.title) return

        await context.data.session.message.sync(sessionID).catch(() => {})
        const progress = progressOf(latestTodos(context.data.session.message.list(sessionID)))
        const current = info.title
        const base = current.replace(PREFIX, "")
        const running = progress && progress.done < progress.total
        const next = running ? `${progress.bar} ${progress.done}/${progress.total} \u00b7 ${base}` : base

        if (next === current) return
        await context.client.session.update({ sessionID, title: next })
      } catch {
        // Missing session or a transient RPC error: retry on the next tick.
      } finally {
        busy.delete(sessionID)
      }
    }

    const tick = () => {
      for (const sessionID of targets()) void apply(sessionID)
    }

    const timer = setInterval(tick, 2000)

    // Captures the session the user is looking at. The text is empty; the slot
    // is only here because its input carries the session id.
    const unregister = context.ui.slot({
      append: "prompt.footer.status",
      render: (input) => {
        if (input.sessionID) seen.add(input.sessionID)
        return <text>{""}</text>
      },
    })

    tick()

    return () => {
      clearInterval(timer)
      unregister()
    }
  },
})
