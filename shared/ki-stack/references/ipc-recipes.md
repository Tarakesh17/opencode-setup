# IPC Recipes

## Goal

These are the highest-value `kicad-python` patterns for coding agents.

## Install

```bash
pip install kicad-python
```

## Minimal connection

```python
from kipy import KiCad

with KiCad() as k:
    print(k.get_version())
```

## Inspect current board

```python
from kipy import KiCad

with KiCad() as k:
    board = k.get_board()
    print(board.name)
    print(len(board.get_nets()))
    print(len(board.get_footprints()))
    print(len(board.get_tracks()))
```

## Use commit sessions

```python
from kipy import KiCad

with KiCad() as k:
    board = k.get_board()
    commit = board.begin_commit()

    title = board.get_title_block_info()
    title.title = "Agent Edited Board"
    board.set_title_block_info(title)

    board.push_commit(commit, "Update title block")
```

If the result looks wrong or the script detects a problem:

```python
board.drop_commit(commit)
```

## Useful board methods

Inspection:

- `get_as_string()`
- `get_nets()`
- `get_tracks()`
- `get_vias()`
- `get_footprints()`
- `get_pads()`
- `get_zones()`
- `get_items()`
- `get_selection()`
- `get_selection_as_string()`
- `get_stackup()`
- `get_title_block_info()`

Mutation:

- `begin_commit()`
- `push_commit()`
- `drop_commit()`
- `create_items()`
- `update_items()`
- `remove_items()`
- `set_active_layer()`
- `set_visible_layers()`
- `set_origin()`
- `set_title_block_info()`

Verification and export:

- `refill_zones()`
- `save()`
- `save_as()`
- `export_svg()`
- `export_pdf()`
- `export_render()`

## Routing guidance

- Prefer IPC for live state and live edits.
- Prefer `kicad-cli` for rendering and checks across versions.
- Prefer `kiutils-rs` for structural offline file edits.

## Copy-paste board examples

See:

- `skills/ki-stack/references/ipc-board-workflows.md`
- `skills/ki-stack/examples/ipc/hello_kicad.py`
- `skills/ki-stack/examples/ipc/board_inventory.py`
- `skills/ki-stack/examples/ipc/layer_overview.py`
- `skills/ki-stack/examples/ipc/selection_dump.py`
- `skills/ki-stack/examples/ipc/footprint_report.py`
- `skills/ki-stack/examples/ipc/update_title_block.py`
- `skills/ki-stack/examples/ipc/save_board_copy.py`
