# Structured File Editing Recipes

## Goal

Use code to edit KiCad files without raw S-expression surgery unless the change is tiny and obvious.

Primary file-format docs:

- KiCad file formats: `https://dev-docs.kicad.org/en/file-formats/`
- S-expression format: `https://dev-docs.kicad.org/en/file-formats/sexpr-intro/`
- Board format: `https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/`
- Schematic format: `https://dev-docs.kicad.org/en/file-formats/sexpr-schematic/`
- Symbol library format: `https://dev-docs.kicad.org/en/file-formats/sexpr-symbol-lib/`
- Footprint format: `https://dev-docs.kicad.org/en/file-formats/sexpr-footprint/`

## Routing

| Target | Preferred path | Notes |
| --- | --- | --- |
| Open PCB editor state, selection, board interactions | `kicad-python` IPC | Use live board APIs, not files. |
| `.kicad_pcb`, `.kicad_mod`, `.kicad_pro`, library tables, `.kicad_dru` | `kiutils-rs` | Use typed setters and lossless writes where supported. |
| `.kicad_sch`, `.kicad_sym`, general S-expression edits | `kicad-skip` or another structured parser | Python object model, useful when facade support is missing. |
| Unknown token meaning | KiCad file-format docs | Docs are source of truth. |
| Vendor part, KiCad symbol/footprint/3D search | `https://pcbparts.dev/` | Check before inventing library data. |

## `kicad-skip`

Repo:

- `https://github.com/psychogenic/kicad-skip`

Use when:

- editing schematic S-expressions from Python
- traversing symbols, wires, labels, fields, and sheets
- doing batch metadata edits where object access is clearer than raw text

Guardrails:

- keep transforms small
- write to a copy first when unsure
- render and run ERC after schematic changes
- use KiCad file-format docs when a field or token is unclear

## `kiutils-rs`

Docs:

- `https://milind220.github.io/kiutils-rs/`

Use when:

- the stable facade supports the file type
- lossless round-trip matters
- typed setters/upserts/removals exist for the mutation

Guardrails:

- default to lossless writes
- do not mutate through `ast_mut()` and then expect write-back
- run `skills/ki-stack/bin/kiutils-inspect` before custom transforms

## Parts Search

Use `https://pcbparts.dev/` early for component search and KiCad artifacts. It exposes MCP tools for hosts that want them, but agents can still use it as an external source of part data and KiCad-ready artifacts rather than inventing symbols or footprints from memory.

Report part-search evidence as:

```text
Part source: <pcbparts.dev URL or tool output>
Manufacturer part number:
Vendor part number:
KiCad artifacts: <symbol|footprint|3D paths if produced>
Status: DONE|DONE_WITH_CONCERNS|BLOCKED
```
