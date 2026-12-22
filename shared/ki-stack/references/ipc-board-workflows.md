# IPC Board Workflows

## Purpose

This file maps common PCB-side agent intents to concrete `kicad-python` examples.

## Example scripts

Location:

- `skills/ki-stack/examples/ipc/hello_kicad.py`
- `skills/ki-stack/examples/ipc/board_inventory.py`
- `skills/ki-stack/examples/ipc/layer_overview.py`
- `skills/ki-stack/examples/ipc/selection_dump.py`
- `skills/ki-stack/examples/ipc/footprint_report.py`
- `skills/ki-stack/examples/ipc/update_title_block.py`
- `skills/ki-stack/examples/ipc/save_board_copy.py`

## Task to example mapping

### Prove the Python IPC connection works

Use:

- `hello_kicad.py`

### Get a quick summary of the current board

Use:

- `board_inventory.py`

This is the first script to copy when the agent needs board name, project path, net count, footprint count, track count, via count, zone count, or top-level title block info.

### Understand active, enabled, and visible layers

Use:

- `layer_overview.py`

This is the right first step before writing layer-aware edits or deciding which board views to render.

### Dump and inspect the current selection

Use:

- `selection_dump.py`

This is the right first step for selection-centric workflows. Prefer this over inventing custom search logic when the user has already selected the relevant objects.

### List placed footprints

Use:

- `footprint_report.py`

This is the right first step for footprint lookup, placement review, and board inventory tasks where the agent needs references, values, library IDs, and positions before editing.

### Make a small, undoable live edit

Use:

- `update_title_block.py`

This demonstrates the commit pattern:

1. `begin_commit()`
2. read state
3. mutate
4. `push_commit()`
5. `save()`

### Save a copy before a risky flow

Use:

- `save_board_copy.py`

This is helpful before bulk edits, experiments, or agent-authored transforms.

## Recommended agent progression

For a new PCB task, prefer this order:

1. `hello_kicad.py`
2. `board_inventory.py`
3. `selection_dump.py` if selection matters
4. `footprint_report.py` if footprint identity or placement matters
5. copy the closest example and modify it
6. verify with `ki-stack-render` and `ki-stack-verify`
