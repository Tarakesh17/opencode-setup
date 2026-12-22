# Render Recipes

## Goal

These are the canonical render and export commands `ki-stack-render` should teach and use.

Primary docs:

- `https://docs.kicad.org/master/en/cli/cli.html`

## CLI Surface

`kicad-cli` top-level commands:

- `api-server`: run the IPC API server where supported.
- `fp`: footprint export and upgrade.
- `gerber`: convert, diff, and inspect Gerber files.
- `jobset`: run KiCad jobsets.
- `pcb`: DRC, import, upgrade, render, and export.
- `sch`: ERC, upgrade, BOM, netlist, and schematic exports.
- `sym`: symbol export and upgrade.
- `version`: print version information.

High-value `pcb export` targets:

- fabrication: `gerbers`, `drill`, `pos`, `ipc2581`, `ipc-d-356`, `odb`, `gencad`
- documentation: `pdf`, `svg`, `png`, `dxf`, `hpgl`, `ps`, `statistics`
- mechanical/3D: `step`, `stepz`, `stl`, `glb`, `vrml`, `ply`, `u3d`, `brep`, `xao`, `3d-pdf`

High-value `sch export` targets:

- `bom`
- `netlist`
- `pdf`
- `svg`
- `png`
- `dxf`
- `hpgl`
- `ps`

## Schematic

### SVG

```bash
kicad-cli sch export svg --output out_dir design.kicad_sch
```

### PDF

```bash
kicad-cli sch export pdf --output design.pdf design.kicad_sch
```

Useful flags:

- `--pages 1,2`
- `--theme <theme>`
- `--black-and-white`
- `--exclude-drawing-sheet`

## PCB 2D

### SVG

```bash
kicad-cli pcb export svg \
  --output out_dir \
  --layers F.Cu,F.SilkS,Edge.Cuts \
  --mode-single \
  --fit-page-to-board \
  board.kicad_pcb
```

### PDF

```bash
kicad-cli pcb export pdf \
  --output board.pdf \
  --layers F.Cu,F.SilkS,Edge.Cuts \
  --mode-single \
  board.kicad_pcb
```

Useful flags:

- `--layers`
- `--common-layers`
- `--mirror`
- `--mode-single`
- `--mode-multipage`
- `--fit-page-to-board`
- `--theme`
- `--check-zones`

## PCB 3D render

```bash
kicad-cli pcb render \
  --output board.png \
  --width 1800 \
  --height 1200 \
  --side top \
  --preset follow_pcb_editor \
  board.kicad_pcb
```

Useful flags:

- `--width`
- `--height`
- `--side top|bottom`
- `--background opaque|transparent`
- `--quality high|basic|user`
- `--preset follow_pcb_editor`
- `--zoom`
- `--rotate x,y,z`

## Symbol render

```bash
kicad-cli sym export svg \
  --output out_dir \
  --symbol Device:R \
  library.kicad_sym
```

Useful flags:

- `--symbol`
- `--include-hidden-pins`
- `--include-hidden-fields`

## Footprint render

```bash
kicad-cli fp export svg \
  --output out_dir \
  --footprint SOIC-8_3.9x4.9mm_P1.27mm \
  my.pretty
```

Useful flags:

- `--footprint`
- `--layers`
- `--theme`
- `--black-and-white`

## Raster conversion

If the model needs PNG rather than SVG, convert with `../bin/kicad-svg-to-png`.

## Before/after pattern

1. render before
2. apply edit
3. render after
4. compare paths and note exact commands used
