# Plugins

## Packed in this repo

### `todo-progress` (local plugin)

- **Path:** `plugins/todo-progress/` — original at `~/.config/opencode/plugins/todo-progress/`
- **Package:** `todo-progress@1.0.0` (ESM, exports `./tui` → `tui.tsx`)
- **Loaded from:** `config/cli.json` → `"plugins": ["/Users/tarakesh/.config/opencode/plugins/todo-progress"]`
  (`install.sh` rewrites the path for the current machine)
- **What it does:** draws the todo progress bar in the CLI session title,
  e.g. `███░░ 2/3 · <title>`, from the last `todowrite` call in a session;
  restores the original title when the plan is completed or cancelled.
- **Config it relies on:** `experimental.todo: true` in `config/opencode.jsonc`
  (the `todowrite` tool is opt-in in OpenCode V2).

## External plugins (installed by OpenCode, not vendored)

Listed in `config/opencode.jsonc` under `"plugins"`. OpenCode resolves and
caches them on startup (`~/.cache/opencode/npm/...`).

| Plugin | Source | Version seen locally | Provides |
|---|---|---|---|
| `oh-my-opencode-slim` | npm | `3.0.8` | Orchestrator/specialist agents (orchestrator, oracle, fixer, designer, librarian, explorer), free-model fallback presets, the custom `hookrate` agent, managed skills (deepwork, simplify, codemap, …), and the bundled MCP servers `context7` + `gh_grep`. Configured by `config/oh-my-opencode-slim.jsonc`. |
| `opencode-parser` | npm | `2.0.1` | Document parsing (PDF / Office / images / OCR) tools. |
| `github:vercel/vercel-plugin` | git (`vercel/vercel-plugin`) | pinned by OpenCode cache | Vercel agent skills/agents and the `vercel` MCP server. |

`config/package.json` pins `@opencode-ai/plugin@1.18.14`, the API used by
local plugins such as `todo-progress`.
