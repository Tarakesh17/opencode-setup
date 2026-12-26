# Upstream sources and omitted files

All 49 skills are packed under `skills/` as plain directories. Dependencies
(`node_modules`, `__pycache__`, `.git`) and the large binary media of two
third-party video skills are omitted to keep the repo small. Nothing that was
omitted is needed to read or edit a skill; the two video skills need their
media only when rendering their built-in examples.

## Third-party skill sources

| Packed skill(s) | Upstream repo | Commit / version at pack time | Packed | Omitted / how to restore |
|---|---|---|---|---|
| `directing-stickman-videos` | `https://github.com/kaomei/stickman-video-director.git` | `1028782` (24 Nov 2026) + local edits (B10 micro-doc, references, scripts) | `SKILL.md`, `agents/`, `references/`, `scripts/`, `tests/`, `examples/`, `package*.json`, and text/JSON parts of `assets/` (incl. `b10/reference-spec.json`) | 1,451 media files: ~555 MB `assets/` (reference clips, audio library, example renders, fonts) and 51 MB `node_modules/`. Restore: `git clone https://github.com/kaomei/stickman-video-director.git ~/.agents/skills-src/stickman-video-director` then copy the missing `assets/` files next to this copy (our edited text files win). |
| `video-shotcraft` | `https://github.com/Vincentwei1021/video-shotcraft.git` | `59f3e9b` (21 Nov 2026) | `SKILL.md`, READMEs, `references/`, `scripts/`, `template/` (no `public/` media), `demos/` + `gallery/` code/JSON, `assets/` scripts/lib/brand, `shot-polish/`, `workbench/`, `publish/`, `jianying-export/` | `.git` (42 MB), `assets/audio/` (24 MB BGM, attribution in upstream `assets/audio/ATTRIBUTION.md`), `assets/readme/` images, `template/public/` textures, demo/gallery mp4s and `node_modules`. Restore: `git clone https://github.com/Vincentwei1021/video-shotcraft.git ~/.agents/skills/video-shotcraft`. |
| `anti-ai-poster-design` | `https://github.com/sayan1997/anti-ai-poster-design.git` | `6f19a04` (21 Nov 2026) | Complete skill dir — `SKILL.md`, `references/` (4 docs), `assets/template.html`, `examples/` (4 HTML + PNG), `scripts/` (lint, pixel audit, render) — plus the upstream `LICENSE` (MIT) inside the skill dir | — (the repo's root `PORTABLE_PROMPT.md` is not part of the skill) |
| `manim-video` | `https://github.com/ApliroAI/manim-video-lab.git` | `6219393` (6 Jul 2026) | Complete skill, minus `.git` | — |
| `bom`, `datasheets`, `digikey`, `element14`, `emc`, `jlcpcb`, `kicad`, `lcsc`, `mouser`, `pcbway`, `spice` (11) | `https://github.com/aklofas/kicad-happy.git` | `6b9767e` (15 Nov 2026) | `skills/` subset only (each skill self-contained, scripts included) | Rest of the repo (docs, installers, other agent manifests). Restore: `git clone https://github.com/aklofas/kicad-happy.git`. |
| `ki-stack-file-surgery`, `ki-stack-footprints`, `ki-stack-live`, `ki-stack-orient`, `ki-stack-pcb`, `ki-stack-render`, `ki-stack-schematic`, `ki-stack-symbols`, `ki-stack-verify` (9) | `https://github.com/Milind220/Ki-Stack.git` | `d5f5d01` (23 May 2026) | 9 skill directories + shared `bin/`, `references/`, `templates/`, `examples/`, `ETHOS.md` under `shared/ki-stack/` | `install.sh` copies `shared/ki-stack/` to `~/.local/share/ki-stack/skills/ki-stack/` (the location the skills expect as `$KI_STACK_DIR`). |

No upstream git remote was recorded for `ai-video-editor`, `graphify`,
`dev-profile` and the remaining local/`~/.agents/skills` skills; they are
packed as-is from `~/.config/opencode/skills/` and `~/.agents/skills/`.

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
