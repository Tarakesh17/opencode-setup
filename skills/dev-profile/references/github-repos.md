# GitHub repo organisation

## The rule

One repo = one thing a stranger can name in three words. If the description needs "and", split it.
Exception: a build log or a course archive, which is honest as one repo if labelled as such.

## Naming

| Bad | Good | Why |
|---|---|---|
| `ESP32_Motor_Fault_TinyML` | `esp32-motor-fault-tinyml` | lowercase + hyphens; URLs, npm, pip and terminals all survive it |
| `colour-photo-to-pencil-sketch-` | `photo-to-pencil-sketch` | no trailing hyphen, no filler words |
| `stock-helper` | `nse-signal-dashboard` | say the domain, not the vibe |
| `test`, `untitled`, `project1` | delete or rename | reads as clutter at tile size |

Prefix pattern that scales: `platform-thing` (`esp32-…`, `esp32c6-…`, `kicad-…`, `py-…`) or
`domain-thing` (`nse-…`, `cit-…`). Pick one and keep it.

Rename with `gh repo rename new-name -R OWNER/old-name` — GitHub keeps redirects, but old clone
URLs in blog posts will warn. Fix README links in the same pass.

## Folder layouts

### Firmware / embedded
```
firmware/            PlatformIO or IDF project, buildable as-is
  src/  include/  platformio.ini
hardware/            pinout.md, schematic.pdf, photos/, bom.csv
docs/                setup.md, calibration.md, protocol.md
tools/               host-side scripts (serial capture, plotting)
data/                raw captures, small and text-first
results/             plots, metrics, logs
media/               demo.mp4, poster.jpg, wiring.jpg
README.md
```
Keep build output (`build/`, `.pio/`, `dist/`) out of git. Ship `.bin` files as release assets.

### Python tool / data project
```
src/<package>/       importable code only
scripts/             one-shot entry points
tests/
data/                raw/ + processed/ (or a download script — preferred)
notebooks/           only if they are the deliverable
docs/
.github/workflows/
README.md  requirements.txt  LICENSE  .gitignore
```

### ML / experiment
```
paper/               pdf, bib, figures
src/                 training + inference
configs/
data/                raw/ (gitignored if large) + a fetch script
results/             metrics.json, figures
notebooks/
media/
```
Rule: **every number in the README must be reproducible from `results/` or a script.** Otherwise
delete the number.

## README skeleton

`assets/repo-readme.md` is the copy-ready version. Order matters because GitHub truncates on
mobile after roughly eight lines: what → why → proof image → result → quickstart.

Non-negotiables:
- A screenshot, GIF or video poster in the first screen. Text-only repos read as unfinished.
- One measured result with units. "Fast" is not a result.
- Quickstart that was actually run on a clean checkout.
- A licence. No licence means "all rights reserved" by default, which blocks reuse and reads as
  amateur on a public repo.

## Topics

6–10, lowercase, hyphenated, no `#`. Order is irrelevant to the algorithm but put the audience
keyword first when reading them.

Layer them:
1. **Platform/tech**: `esp32`, `esp32-c6`, `platformio`, `python`, `opencv`, `pytorch`
2. **Domain**: `predictive-maintenance`, `vibration-analysis`, `tinyml`, `edge-ai`
3. **Form**: `embedded-c`, `dashboard`, `cli`

Do not tag things you did not use (`machine-learning` on a threshold script). Recruiters and other
engineers click topics; a wrong tag costs more than a missing one.

```bash
gh repo edit OWNER/REPO --add-topic esp32,tinyml,predictive-maintenance,embedded-c
gh repo edit OWNER/REPO --remove-topic test 2>/dev/null || true
```

## Licences

| Intent | Licence |
|---|---|
| Just share it, maximum reuse | MIT |
| Share, but patent-safe | Apache-2.0 |
| Share improvements back (tools) | GPL-3.0 |
| Hardware design files | CERN-OHL-P-2.0 (permissive) or -S (strong) |
| Docs / writing | CC-BY-4.0 |
| Do not want reuse | keep private, or state it explicitly |

Add via UI ("Add file → Create LICENSE") or `gh api`. The `LICENSE` file must be at repo root.
For mixed repos (code + hardware), put `LICENSE` for code and a `LICENSE-hardware` note in the
README. Do not use "MIT" plus a contradictory paragraph in the README.

## Releases and versions

- Tag semantic versions: `v0.1.0` first working, `v1.0.0` first usable by someone else.
- `gh release create v1.0.0 --generate-notes --title "v1.0.0 — what changed"`
- Attach binaries, datasets, PDFs and the demo video as **release assets**, not git history.
  2 GB per asset, unlimited-ish bandwith on public repos.
- A repo with no release and no tags looks like a snapshot. One release is enough.

## Large files

Order of preference:
1. Regenerate from a script (`data/fetch.py`) — best.
2. Release asset.
3. Git LFS (1 GB free storage, 1 GB/month bandwidth; exceeding it silently breaks clones — bad
   for a portfolio).
4. External host (Drive, Zenodo) with a link in the README.

Never commit a `.zip` of your own repo, a `node_modules`, a virtualenv, or a 200 MB raw capture set.
If history is already bloated, `git filter-repo` is the clean fix; a fresh repo with a clean first
commit is often faster and honest (`git log` is not the portfolio).

## Commits

Conventional-ish, imperative, scoped: `feat(firmware): add FFT windowing`,
`fix(api): handle empty watchlist`, `docs: add wiring photo`. No `update`, `final`, `final2`.
Squash-merge PRs so `main` stays readable.

## .gitignore

Minimum for the two common stacks:

```gitignore
# python
__pycache__/  *.py[cod]  .venv/  venv/  .env  .pytest_cache/  *.egg-info/
# node
node_modules/  dist/  .next/  *.log
# embedded
.pio/  build/  *.elf  *.map  .vscode/
# os
.DS_Store  Thumbs.db
# data
data/raw/  *.csv.bz2  *.h5  *.pt  *.onnx
```
Keep `.env.example` committed, `.env` never.

## Docs folder

Only create `docs/` when the README would exceed ~150 lines. Move calibration, protocol and
troubleshooting there; keep the README as the front door. A `docs/` with one stale file is worse
than none.
