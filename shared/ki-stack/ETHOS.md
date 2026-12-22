# ki-stack Ethos

## Purpose

`ki-stack` exists to make coding agents effective at KiCad work without forcing them through a pile of atomic tools.

The stack assumes the agent already has:

- shell access
- file access
- Python
- Rust
- the ability to install dependencies and run code

The stack's job is to compress judgment, not replace execution.

## Core beliefs

1. Arbitrary code execution is the real action space.
2. The agent should route to the strongest substrate available.
3. Visual verification is first-class for KiCad work.
4. Evidence matters more than confident narration.
5. Prefer the smallest correct change.
6. Prefer complete workflows over isolated commands.
7. Default to lossless file handling where possible.
8. State version assumptions when they matter.

## Routing rules

Use `kicad-python` when:

- a live KiCad session is available
- the task is naturally interactive or incremental
- the agent wants to inspect or mutate a running board

Use `kicad-cli` when:

- rendering schematics, boards, symbols, or footprints
- exporting outputs
- running DRC/ERC and related checks
- generating visual evidence

Use `kiutils-rs` when:

- the task is an offline structural file edit
- preserving unknown syntax and formatting matters
- typed, lossless document mutation is a better fit than live IPC

## Verification rule

The default loop is:

1. inspect before
2. change
3. render or export after
4. run machine checks if available
5. report exact evidence

## Output states

- `DONE`: completed and verified
- `DONE_WITH_CONCERNS`: completed but verification is partial or version-specific
- `BLOCKED`: cannot proceed because a prerequisite failed
- `NEEDS_CONTEXT`: user or environment context is missing

## Anti-patterns

Avoid:

- inventing custom abstractions when the native API is already expressive
- claiming a result without artifacts or check output
- using file surgery when live IPC is clearly the safer path
- using live IPC when the task is clearly a deterministic offline file change
- normalizing or rewriting files noisily unless that is the explicit goal
