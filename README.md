# opencode-setup

Backup of my OpenCode (v2.6.4) environment: configuration, MCP servers, plugins,
agents, commands and **67 skills**, restorable on a new machine with one script.

No secrets are committed — OAuth tokens and the local-service password live
outside git (see [Secrets](#secrets-not-in-this-repo)).

## Contents

| Area | Path | Count |
|---|---|---|
| Config | `config/opencode.jsonc`, `config/oh-my-opencode-slim.jsonc`, `config/cli.json`, `config/package.json` | 5 files |
| MCP servers | `config/opencode.jsonc` (+ plugin-bundled ones) | 10 |
| Plugins | `plugins/` + `config/opencode.jsonc` | 4 (1 local, 3 external) |
| Agents | `config/agents/` | 3 |
| Commands | `config/commands/` | 5 |
| Skills | `skills/` | 67 |
| Restore | `install.sh` | 1 script |

## MCP servers

Status from `opencode mcp list` on 29 Dec 2026: 7 connected, 3 need auth
(`composio`, `pollinations`, `vercel`). `composio` connects after
`opencode mcp auth composio`; `pollinations` once `POLLINATIONS_API_KEY` is
exported.

| Server | Type | Configured in | Notes |
|---|---|---|---|
| `mcp-cut` | remote | `config/opencode.jsonc` | Local Kinocut cutter server at `http://127.0.0.1:5656/mcp`. Drop the entry if you do not run it. |
| `mcp-video` | local | `config/opencode.jsonc` | `~/.local/bin/mcp-video`, timeout 120 s. Install once: `uv tool install mcp-video --with "cryptography<49"` (1.6.21+ requires `cryptography>=50`). |
| `ffmpeg` | local | `config/opencode.jsonc` | `npx -y mcp-ffmpeg` (needs Node). |
| `hf-image` | remote | `config/opencode.jsonc` → `mcp.servers.hf-image` | `https://huggingface.co/mcp`. OAuth: `opencode mcp auth hf-image`. Free ZeroGPU quota: 5 GPU-min/day. Exposes `gr1_z_image_turbo_generate` (Z-Image-Turbo, Apache-2.0) and `dynamic_space` (Qwen-Image, edits, Wan 2.2 video). |
| `composio` | remote | `config/opencode.jsonc` → `mcp.servers.composio` | `https://connect.composio.dev/mcp`. App connectors (GitHub, Gmail, Notion, …): OAuth with `opencode mcp auth composio`, then connect only the apps actually needed inside Composio. |
| `pollinations` | remote | `config/opencode.jsonc` → `mcp.servers.pollinations` | `https://gen.pollinations.ai/mcp/pollinations`, header `Authorization: Bearer {env:POLLINATIONS_API_KEY}`. Get a key at enter.pollinations.ai, set a low budget cap, export `POLLINATIONS_API_KEY`. Do not run `polli harness opencode on` — it changes the default model to `pollinations/openai/gpt-6-sol`. |
| `context7` | remote | bundled by `oh-my-opencode-slim` | Library documentation lookup. |
| `gh_grep` | remote | bundled by `oh-my-opencode-slim` | GitHub code search. |
| `vercel` | remote | bundled by `github:vercel/vercel-plugin` | Needs `opencode mcp auth vercel`. |
| `playwright` | runtime | OpenCode built-in | Browser automation; writes `.playwright-mcp/` in the working directory. |

`hf-image`, `composio` and `pollinations` are stored under the nested
`mcp.servers` key because OpenCode v2.6.4 `opencode mcp add --global --url`
writes them there; the other entries use the legacy flat `mcp.<name>` shape.
Both work together.

## Plugins

- **`todo-progress`** — local TUI plugin (`plugins/todo-progress/`), draws the
  todo progress bar in the session title. Registered in `config/cli.json`;
  requires `experimental.todo: true` (set in `config/opencode.jsonc`).
- **`oh-my-opencode-slim@3.0.8`** (npm) — orchestrator/specialist agents, free
  model fallback preset, custom `hookrate` agent, managed skills (deepwork,
  simplify, codemap, …), bundled MCP `context7` + `gh_grep`. Configured in
  `config/oh-my-opencode-slim.jsonc`.
- **`opencode-parser`** (npm) — document parsing tools.
- **`github:vercel/vercel-plugin`** (git) — Vercel skills/agents and `vercel` MCP.

Details: `plugins/README.md`.

## Agents and commands

- Agents: `embedded`, `hardware`, `review-hw` — `config/agents/`
- Commands: `/bom`, `/debug`, `/flash`, `/power-budget`, `/review-firmware` — `config/commands/`

## Skills (67)

Packed as plain directories (symlinks resolved). Each skill's `SKILL.md` carries
its full instructions.

### Local — 7

- `circuit-simulator` — ngspice simulations: power supplies, filters, impedance, transient.
- `component-sourcer` — component search, BOM optimisation, alternatives (JLCPCB/LCSC, Nexar/Octopart).
- `dev-profile` — audit and rebuild a developer's GitHub profile, README, pinned repos, repos, LinkedIn.
- `embedded-engineer` — senior embedded systems engineer (ESP32/STM32, FreeRTOS, RF, power, peripherals).
- `embedded-review` — embedded firmware code review (memory safety, ISRs, RTOS, UB traps; P0–P3).
- `firmware-debugger` — firmware debugging via GDB/serial monitor, breakpoints, memory, traces.
- `pcb-designer` — KiCad schematic capture, placement, routing, DRC, Gerber export, JLCPCB BOM.

### `~/.agents/skills` — 40

- `ai-video-editor` — talking-head edit: silence/retake cuts with Whisper, code-drawn motion graphics.
- `anti-ai-poster-design` — posters, banners, flyers with a human-design method (HTML/SVG template, examples, lint + pixel audit, Indic typography). From `sayan1997/anti-ai-poster-design` (MIT).
- `code-to-video-cpp` — find a C++ 3D Styles recipe (630 styles), extract the working C++ scene, adapt and render it; ships the full style library. From `petergpt/cpp-3d-styles` (MIT).
- `custom-firmware-bringup` — first-boot checks for custom firmware on reverse-engineered devices.
- `device-companion-dashboard` — host dashboard for 1–2 bpp device panels (dirty-rect refresh, YAML widgets).
- `directing-stickman-videos` — stickman explainer/short video pipelines (storyboards, prompts, render).
- `docx` — Word documents (`.docx`/`.dotx`): create with docx-js, edit OOXML, tracked changes, comments, XSD validation. From `anthropics/skills` (Apache-2.0).
- `ffmpeg-auto-edit` — free ffmpeg auto-editing: cut silence, concat takes, burn captions.
- `firmware-image-analysis` — static analysis of firmware images (partitions, headers, strings, subsystems).
- `firmware-reverse-engineer` — recover memory map, functions, peripherals, protocols from MCU binaries.
- `framed-serial-protocol` — CRC-framed request/response protocols over serial/USB CDC.
- `graphify` — build/query a knowledge graph of a codebase (`graphify-out/`).
- `hardware-recon` — identify a PCB from photos, markings, components; graded evidence claims.
- `headroom` — compress large tool outputs/logs/JSON before sending to an LLM.
- `manim-video` — Manim CE explainers, math animations, architecture diagrams.
- `mcu-safe-backup` — read-only flash backup and recovery path before modifying an MCU.
- `open-edit` — VEED-engine video runs: captions, reframes, layered motion graphics.
- `pdf` — PDF read/extract/merge/split/forms/watermarks/images (pypdf, pdfplumber, reportlab; pypdfium2 fallback). From `anthropics/skills` (Apache-2.0).
- `ponytail` — lazy senior dev mode: smallest change that fully solves the task.
- `pptx` — PowerPoint decks (`.pptx`/`.potx`): pptxgenjs structured decks, themes, charts, validation, thumbnails. From `anthropics/skills` (Apache-2.0).
- `reel-hook-rate` — score a reel's first 3 seconds (0–10) with frame evidence and trend checks.
- `remotion-best-practices` — official Remotion router (v4.0.551): create, markup, captions, maps, Elements, rendering, Studio, upgrade; nested reference docs. From `remotion-dev/skills`.
- `serial-and-usb-recon` — passively capture USB enumeration/boot logs; redact before commit.
- `video-edit` — single entry point routing any video edit to the right specialist skill; §12 covers 3D camera moves, motion tracking and keyframes (`scripts/camkit.py`).
- `video-shotcraft` — Remotion product videos from web pages: shot cards, Ink Press, beat sync, SFX.
- `whisper-cut` — Whisper word timings + silencedetect cut lists, ffmpeg/Remotion render.
- `xlsx` — Excel workbooks (`.xlsx`/`.xlsm`/`.csv`): openpyxl formulas/formatting/charts, LibreOffice recalculation, validation. From `anthropics/skills` (Apache-2.0).

**Instagram agent pack** — 13 skills from `Jakeschincariol/instagram-agent-skill` (MIT). State lives in `~/.config/opencode/instagram/` (`voice.md`, `swipe.md`, `log.md`, `plan.md`); blank template in `templates/voice.md`.

- `ig-reel` — one idea into a Reel: 26 hook formulas scored (`hookscore.py`), spoken script, on-screen text, timed beat sheet (`beats.py`).
- `ig-viral` — what is working in the niche, ranked by multiple over each account's own median; writes the swipe file (`swipe.py`).
- `ig-caption` — caption + hashtags, linted against the 125-character feed cut (`caption.py`).
- `ig-carousel` — cover, slide-by-slide copy and 1080×1350 files.
- `ig-story` — daily story sequence, sticker jobs, DM funnel.
- `ig-profile` — profile score /100 against a 12-part rubric, rewritten in fix-first order (`rubric.json`).
- `ig-plan` — the week: what to post, which format, when, who to engage.
- `ig-human` — strip em dashes, slop words and invisible characters, then score the AI fingerprint (`humanize.py`, `detect.py`, `slop.json`).
- `ig-comment` — comments on other people's posts (nine types).
- `ig-reply` — replies under your own posts, sorted by which ones are worth answering.
- `ig-dm` — keyword delivery, first message, collab pitch, two follow-ups.
- `ig-repurpose` — one long asset into a week of reels and carousels.
- `ig-audit` — post-mortem on what you posted, ranked by outlier multiple.

### kicad-happy — 11

- `bom` — BOM lifecycle across DigiKey, Mouser, LCSC, element14, JLCPCB, PCBWay, KiCad.
- `datasheets` — extract pinouts/specs from component datasheet PDFs; cache per project.
- `digikey` — DigiKey search, pricing/stock, datasheets, spec analysis.
- `element14` — Newark/Farnell/element14 search and datasheets (UK/EU/APAC).
- `emc` — KiCad EMC pre-compliance risk analysis (44 rules, severity-ranked report).
- `jlcpcb` — JLCPCB fab/assembly: BOM/CPL, basic vs extended parts, design rules.
- `kicad` — KiCad project analysis (schematic, PCB, Gerbers, DRC/ERC, cross-checks, PDF schematics).
- `lcsc` — LCSC parts lookup and datasheets via the free jlcsearch API.
- `mouser` — Mouser search, pricing/stock, datasheets (secondary source).
- `pcbway` — PCBWay fab/assembly, design rules, ordering workflow.
- `spice` — ngspice/LTspice/Xyce simulations for subcircuits found in KiCad schematics.

### Ki-Stack — 9

- `ki-stack-orient` — first stop: locate project files, check KiCad CLI/IPC availability, choose a substrate.
- `ki-stack-schematic` — schematic pages, ERC, text variables, sheet rendering.
- `ki-stack-pcb` — board inspection, footprints, pads, tracks, vias, zones, layers, DRC, fab exports.
- `ki-stack-footprints` — footprint libraries: inspect, render, prove footprint edits.
- `ki-stack-symbols` — symbol libraries: inspect, render, prove symbol edits.
- `ki-stack-live` — control a running KiCad session via kicad-python IPC.
- `ki-stack-file-surgery` — offline structural KiCad file edits with kiutils-rs.
- `ki-stack-render` — render schematics/PCBs/symbols/footprints to SVG/PDF/PNG.
- `ki-stack-verify` — verify changes with render-after-edit, DRC/ERC, evidence-first reporting.

> Plugin-managed skills from `oh-my-opencode-slim` (deepwork, simplify, codemap,
> …) and `@hookrate` are defined in config/plugins, not in `skills/`.

## Restore on a new machine

```bash
git clone git@github.com:Tarakesh17/opencode-setup.git
cd opencode-setup
./install.sh
```

`install.sh` backs up anything it replaces (`.bak-<timestamp>`), copies the
configs/agents/commands/plugin, rewrites the two absolute paths
(`cli.json` plugin path, `opencode.jsonc` mcp-video command) for the current
`$HOME`, symlinks all 67 skills into `~/.config/opencode/skills/`, copies
`shared/ki-stack/` to `~/.local/share/ki-stack/skills/ki-stack/`, and seeds
`~/.config/opencode/instagram/voice.md` from `templates/voice.md` if it does
not exist.

Office/PDF skills (`docx`, `xlsx`, `pptx`, `pdf`) also need runtime tools that
are not packed in git: Python `openpyxl`, `python-docx`, `python-pptx`,
`pypdf`, `pdfplumber`, `reportlab`, `pandas`, `pypdfium2`, `defusedxml`; plus
LibreOffice (`soffice`) and `pandoc`. In a project that creates decks/docs run
`npm install docx pptxgenjs` (add `react-icons react react-dom sharp` for icons
in slides). Poppler is not installed: `thumbnail.py` and
`convert_pdf_to_images.py` fall back to pypdfium2; `pdftotext`, `qpdf` and
`tesseract` from the PDF skill are optional.

Then, once per machine:

```bash
uv tool install mcp-video --with "cryptography<49"
opencode mcp auth hf-image
opencode mcp auth composio
opencode mcp auth vercel
export POLLINATIONS_API_KEY=...   # from enter.pollinations.ai (low budget cap); add to ~/.zshrc
opencode mcp list                 # expect: connected for all but maybe composio/mcp-cut/pollinations/vercel
```

Start OpenCode; it installs the three external plugins itself on first start.
`mcp-cut` needs a local Kinocut server on port 5656 — delete that entry from
`~/.config/opencode/opencode.jsonc` if you do not use it.

## What is not in this repo

- **Secrets:** live OAuth state (`~/.local/share/opencode/mcp-auth.json`),
  the Hugging Face token (`~/.cache/huggingface/token`), the Pollinations key
  (`POLLINATIONS_API_KEY` env var; only the `{env:…}` placeholder is in the
  config) and the OpenCode service password
  (`~/.config/opencode/service.json` → placeholder in
  `config/service.example.json`). Re-auth with `opencode mcp auth <name>`.
- **Dependencies / OS noise:** `node_modules/`, `__pycache__/`, `.git/`,
  `.DS_Store`, old `*.bak-*` configs and `backup-*.tar.gz`.
- **Large media of two video skills:** ~1,450 binary media files from
  `directing-stickman-videos` (555 MB assets) and `video-shotcraft` (audio,
  template textures, demo mp4s) are stripped; code, docs, scripts, JSON specs
  and the text parts of `assets/` are kept. Upstream repos and commits to
  restore them: `docs/UPSTREAM.md`.
- **Instagram state:** `voice.md`, `swipe.md`, `log.md` and `plan.md` in
  `~/.config/opencode/instagram/` are personal and stay out of git; only the
  blank `templates/voice.md` is packed.
- **`code-to-video-cpp` is packed complete:** its `library/` (C++ source,
  recipes, stills, previews, index) is 52 MB and is needed for `extract` and
  `sample`, so it travels with the skill.

## Repo map

```
config/     OpenCode configs + service.example.json + agents/ + commands/
plugins/    local todo-progress plugin + notes on external plugins
shared/     Ki-Stack shared bin/, references/, templates/, examples/, ETHOS.md
skills/     67 skills as plain directories
templates/  voice.md — blank Instagram voice profile
docs/       UPSTREAM.md — third-party sources, pinned commits, omitted files
install.sh  restore script for a new machine
```

## Provenance and licences

Most skills are third-party and remain under their own upstream licences
(see `docs/UPSTREAM.md` for repos and commits); this repo is a personal backup
of the installed copies plus my own configs and `todo-progress` plugin.
