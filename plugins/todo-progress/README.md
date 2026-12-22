# todo-progress

Progress bar for the CLI dashboard, rendered in the **session title**:

```
███░░ 2/3 · Progress test
```

- **Bar**: five cells, filled by `completed / total` over the last `todowrite`
  call in the session (cancelled items are dropped from both numbers).
- **Scope**: every open tab plus the session currently on screen. Opening an old
  session decorates it immediately, because the plugin reads that session's
  message history rather than listening for new events.
- **Restore**: once every item is completed or cancelled the bar is removed and
  the original title is restored. The original is recovered by stripping the
  `███░░ n/m · ` prefix, so renaming a decorated session by hand is picked up on
  the next tick instead of being overwritten.

## Why the title

In OpenCode 2.5.1 a TUI plugin slot (`prompt.footer.status`, `sidebar.content`,
…) is rendered once at mount. Signals, text swaps and re-registered claims
inside it never repaint — verified with probes. The session title is host state
and updates live in the tab bar, the session list and the terminal title, so a
small poller (2 s) writes the bar there. `todowrite` parts reach the local
message store only after a sync, which the poller does for each open session.

The footer slot is still claimed, with empty text, purely to learn which session
the user is looking at.

## Files

- `tui.tsx` — the plugin.
- `package.json` — `exports: { "./tui": "./tui.tsx" }`.
- Registered in `~/.config/opencode/cli.json` (`plugins`); the `todowrite` tool
  itself is enabled by `experimental.todo` in `~/.config/opencode/opencode.jsonc`.
