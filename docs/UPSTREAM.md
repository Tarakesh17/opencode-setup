# Upstream sources and omitted files

All 67 skills are packed under `skills/` as plain directories. Dependencies
(`node_modules`, `__pycache__`, `.git`) and the large binary media of two
third-party video skills are omitted to keep the repo small. Nothing that was
omitted is needed to read or edit a skill; the two video skills need their
media only when rendering their built-in examples. `code-to-video-cpp` is the
exception: its 52 MB `library/` is packed because `extract` and `sample` read
it directly.

## Third-party skill sources

| Packed skill(s) | Upstream repo | Commit / version at pack time | Packed | Omitted / how to restore |
|---|---|---|---|---|
| `directing-stickman-videos` | `https://github.com/kaomei/stickman-video-director.git` | `1028782` (24 Nov 2026) + local edits (B10 micro-doc, references, scripts) | `SKILL.md`, `agents/`, `references/`, `scripts/`, `tests/`, `examples/`, `package*.json`, and text/JSON parts of `assets/` (incl. `b10/reference-spec.json`) | 1,451 media files: ~555 MB `assets/` (reference clips, audio library, example renders, fonts) and 51 MB `node_modules/`. Restore: `git clone https://github.com/kaomei/stickman-video-director.git ~/.agents/skills-src/stickman-video-director` then copy the missing `assets/` files next to this copy (our edited text files win). |
| `video-shotcraft` | `https://github.com/Vincentwei1021/video-shotcraft.git` | `59f3e9b` (21 Nov 2026) | `SKILL.md`, READMEs, `references/`, `scripts/`, `template/` (no `public/` media), `demos/` + `gallery/` code/JSON, `assets/` scripts/lib/brand, `shot-polish/`, `workbench/`, `publish/`, `jianying-export/` | `.git` (42 MB), `assets/audio/` (24 MB BGM, attribution in upstream `assets/audio/ATTRIBUTION.md`), `assets/readme/` images, `template/public/` textures, demo/gallery mp4s and `node_modules`. Restore: `git clone https://github.com/Vincentwei1021/video-shotcraft.git ~/.agents/skills/video-shotcraft`. |
| `anti-ai-poster-design` | `https://github.com/sayan1997/anti-ai-poster-design.git` | `6f19a04` (21 Nov 2026) | Complete skill dir — `SKILL.md`, `references/` (4 docs), `assets/template.html`, `examples/` (4 HTML + PNG), `scripts/` (lint, pixel audit, render) — plus the upstream `LICENSE` (MIT) inside the skill dir | — (the repo's root `PORTABLE_PROMPT.md` is not part of the skill) |
| `ig-reel`, `ig-viral`, `ig-caption`, `ig-carousel`, `ig-story`, `ig-profile`, `ig-plan`, `ig-human`, `ig-comment`, `ig-reply`, `ig-dm`, `ig-repurpose`, `ig-audit` (13) | `https://github.com/Jakeschincariol/instagram-agent-skill.git` | `d03c56b` (13 Sep 2026) | Complete skill dirs — `SKILL.md`, `hooks.json` (26 formulas), `slop.json`, `rubric.json`, and the 6 Python tools (`hookscore.py`, `beats.py`, `caption.py`, `humanize.py`, `detect.py`, `swipe.py`); upstream MIT `LICENSE` copied into each skill dir; `templates/voice.md` at repo root | Local edits: state paths `~/.claude/instagram/` → `~/.config/opencode/instagram/` (voice, swipe, log, plan); `ig-viral/swipe.py --out` no longer crashes when the output path has no directory. Omitted: `.claude-plugin/` manifests and repo README. Restore: `git clone https://github.com/Jakeschincariol/instagram-agent-skill.git`. |
| `code-to-video-cpp` | `https://github.com/petergpt/cpp-3d-styles.git` | `21d98c1` (20 Dec 2026) | Complete skill dir — `SKILL.md`, `agents/openai.yaml`, `references/` (8 guides + render library), `scripts/` (`styles.py`, `print_film.py`, `compare_tracks.py`, `check_bones.cpp`), `library/` (`index.sqlite`, 630 recipes, C++ source, stills, previews for 113 and 503, `print_study.py`) — plus the upstream `LICENSE` (MIT) inside the skill dir | `scripts/__pycache__`; the rest of the repo (`films/` 16 long films, viewer, tools, examples, tests) is not part of the skill. Restore: `git clone https://github.com/petergpt/cpp-3d-styles.git` (or its 1.1 GB release zip for all clips). |
| `remotion-best-practices` | `https://github.com/remotion-dev/skills.git` | `2d81424` (21 Dec 2026), skill version 4.0.551 | Complete skill dir — `SKILL.md` router + 14 nested reference dirs (`remotion-create`, `remotion-markup`, `remotion-captions`, `remotion-maps`, `remotion-elements`, `remotion-render`, `remotion-studio`, `remotion-license`, …), 130 files / 452 KB | Upstream repo has no `LICENSE` file; Remotion licence terms apply (free for individuals and teams up to 3 — see the bundled `remotion-license` reference). The repo's 13 top-level `skills/remotion-*` dirs duplicate the same docs for plugin installs and were not copied. Restore: `git clone https://github.com/remotion-dev/skills.git`. |
| `manim-video` | `https://github.com/ApliroAI/manim-video-lab.git` | `6219393` (6 Jul 2026) | Complete skill, minus `.git` | — |
| `bom`, `datasheets`, `digikey`, `element14`, `emc`, `jlcpcb`, `kicad`, `lcsc`, `mouser`, `pcbway`, `spice` (11) | `https://github.com/aklofas/kicad-happy.git` | `6b9767e` (15 Nov 2026) | `skills/` subset only (each skill self-contained, scripts included) | Rest of the repo (docs, installers, other agent manifests). Restore: `git clone https://github.com/aklofas/kicad-happy.git`. |
| `ki-stack-file-surgery`, `ki-stack-footprints`, `ki-stack-live`, `ki-stack-orient`, `ki-stack-pcb`, `ki-stack-render`, `ki-stack-schematic`, `ki-stack-symbols`, `ki-stack-verify` (9) | `https://github.com/Milind220/Ki-Stack.git` | `d5f5d01` (23 May 2026) | 9 skill directories + shared `bin/`, `references/`, `templates/`, `examples/`, `ETHOS.md` under `shared/ki-stack/` | `install.sh` copies `shared/ki-stack/` to `~/.local/share/ki-stack/skills/ki-stack/` (the location the skills expect as `$KI_STACK_DIR`). |
| `docx`, `xlsx`, `pptx`, `pdf` (4) | `https://github.com/anthropics/skills.git` | `719bc4d` (22 Dec 2026) | Complete skill dirs — `SKILL.md`, `LICENSE.txt` (Apache-2.0), `scripts/` (`office/` helpers, validators, XSD schemas, `recalc.py`, `slide_text.py`, `thumbnail.py`, `add_slide.py`, `clean.py`, `apply_theme.js`, `merge_runs.py`, `comment.py`, `accept_changes.py`, PDF form scripts), `pdf/REFERENCE.md` + `FORMS.md` | Local edits (28 Dec 2026): `pptx/scripts/thumbnail.py` rasterizes with pypdfium2 when `pdftoppm` is absent; `pdf/scripts/convert_pdf_to_images.py` falls back to pypdfium2 when poppler is absent. Upstream `skills/` has 19 skills; only these 4 are packed. Restore: `git clone https://github.com/anthropics/skills.git`. |

No upstream git remote was recorded for `ai-video-editor`, `graphify`,
`dev-profile` and the remaining local/`~/.agents/skills` skills; they are
packed as-is from `~/.config/opencode/skills/` and `~/.agents/skills/`.

## Evaluated, not installed (27 Dec 2026)

From the "5 free Claude skills" reel — the #1 pack (`instagram-agent-skill`)
is already packed above.

| Repo | Why not installed |
|---|---|
| `coreyhaines31/marketingskills` (53 skills, 4.9 MB, MIT, 69k stars) | CRO / SEO / ads / copywriting; only `social` is Instagram-relevant and overlaps `ig-reel` + `ig-caption`; the AI-phrase ban is already `ig-human` (`slop.json`). |
| `Remocn/remocn` (91 MB repo; Claude plugin = 5 skills + 2 agents, 132 KB) | Claude-plugin format; real use is `npx shadcn add @remocn/<name>` per component from remocn.dev into a Remotion project (registry 24.7 MB, 3,710 files). Pull later only if a Remotion job needs ready-made scenes. |
| `anthropics/skills` → `skill-creator` (225 KB) | Its eval loop shells out to `claude -p` (`scripts/run_eval.py:71`) and the `claude` CLI is not installed here; skill-building is covered by `reflect`. |

### Office/PDF candidates skipped (28 Dec 2026)

Official `anthropics/skills` document skills (`docx`, `xlsx`, `pptx`, `pdf`) are
packed above; the `doc-coauthoring` skill was skipped (a writing workflow, not
file tooling). MCP alternatives and OS deps evaluated and skipped:

| Candidate | Why not installed |
|---|---|
| `microsoft/markitdown` + `markitdown-mcp` (205k stars, MIT, 14 Dec 2026) | Read-only Office/PDF→Markdown converter. The 4 skills already read files (pandoc, openpyxl, `slide_text.py`, pypdf/pdfplumber); pip extras pull Azure/OpenAI/SpeechRecognition deps. Install later if a "dump any file to markdown" one-liner is wanted. |
| `haris-musa/excel-mcp-server` (4.4k stars, MIT, 27 Dec 2026) | MCP server wrapping openpyxl/pandas; the official `xlsx` skill scripts openpyxl directly with LibreOffice recalc + validation, so no extra long-running server. |
| `GongRzhe/Office-Word-MCP-Server` (2.1k stars, MIT, last push 31 Dec 2025) | Stale (~1 yr); python-docx MCP is superseded by official `docx` (docx-js, tracked changes, comments, XSD validation). |
| `GongRzhe/Office-PowerPoint-MCP-Server` (1.8k stars, MIT, last push 31 Dec 2025) | Stale (~1 yr); superseded by official `pptx` (pptxgenjs, theme, validator, thumbnails). |
| Homebrew `poppler` (`pdftoppm`, `pdftotext`) | On this Intel macOS it needs `cmake` 4.5.2 built from source + 20 missing formulae (gnupg, nss, icu4c@79, harfbuzz, …) — too heavy for 4–5 GB free disk. `pypdfium2` covers PDF→image; `qpdf`/`tesseract` remain optional. |

## Plugin-provided skills

`oh-my-opencode-slim` ships its managed skills inside the npm package
(`~/.cache/opencode/npm/oh-my-opencode-slim@3.0.8/.../src/skills/`), e.g.
`deepwork`, `simplify`, `codemap`, `ponytail` (also installed as a user skill),
and others. They are not copied here because they come with the plugin version
pinned in `config/opencode.jsonc`. The `github:vercel/vercel-plugin` package
brings its own Vercel skills the same way.

## Secrets deliberately not packed

| File | Why |
|---|---|
| `~/.config/opencode/service.json` | OpenCode local-service password; replaced by `config/service.example.json`. |
| `~/.local/share/opencode/mcp-auth.json` | OAuth client state for remote MCP servers; use `opencode mcp auth <name>`. |
| `~/.cache/huggingface/token` | Hugging Face OAuth token backing `hf-image`; re-auth with `opencode mcp auth hf-image`. |
| `~/.config/opencode/opencode.jsonc.bak-*`, `backup-*.tar.gz`, `node_modules/` | Old backups and dependencies. |
