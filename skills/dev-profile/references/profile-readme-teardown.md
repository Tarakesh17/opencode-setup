# Profile README teardown — github.com/gourab354

Read 14 Dec 2026 from the public API and `repos/gourab354/gourab354/README.md` (189 lines, 11.6 KB).
This is the reference for style, content order and the rendered-UI details in Pass 2b. Numbers are
measured, not estimated — re-measure before quoting them anywhere else.

## What the profile is

| Measurement | Value |
|---|---|
| Public repos | 40 |
| Repos with **no** description | 20 |
| Repos with a placeholder description (`GGG`, `go through the repo`) | 5 |
| Pinned repos | 2 |
| Profile repo size | 29.5 MB (two JPEGs: 14.3 MB and 12.5 MB; one SVG: 823 KB) |
| H2 sections | 7 |
| `shields.io` images | 35 (32 `for-the-badge`, 4 `flat-square`) |
| Third-party render services | 8 — shields, typing-svg, readme-stats, streak-stats, quotes, komarev, raw.githubusercontent, GitHub camo |
| Banner images hotlinked from another user's repo | 5 refs, 3 assets, all `muhammad-fiaz/muhammad-fiaz` |
| Times "4× hackathon winner" is claimed | 6 (typing ×2, HUD table, badge row, prose, `zsh` block) |

## Keep — five patterns that transfer

1. **Centred hero, four lines maximum.** Name, role, one positioning line, links. It is the only
   part visible in a repo tile or a link unfurl, and it works at 300 px.
2. **A proof strip immediately under the hero.** His is "Aura & Accolades HUD": one table where
   every cell is a number. The instinct is right — claim-carrying numbers belong above the fold,
   not in a bullet list at the bottom. The execution is what to fix (see KILL 1).
3. **One metaphor, held across every heading.** HUD / telemetry / dossier / arsenal. Coherence is
   what reads as "designed" — not individual flourishes. Pick one vocabulary and reuse it; do not
   mix "About me", "HUD" and "Arsenal" on one page.
4. **Auto-tracked project table.** A `<!-- MARKER -->` block rewritten by a scheduled Action:
   `permissions: contents: write`, run the generator, commit only if `git status -s README.md` is
   non-empty, `[skip ci]`. The profile stays current without hand edits. Recipe in
   `github-advanced.md`; working offline copy: `scripts/profile_autotrack.py` +
   `assets/.github/workflows/profile-autotrack.yml`.
5. **Theme-aware images via `<picture>` + `prefers-color-scheme`.** One asset per theme, correct
   contrast in both GitHub themes, no JS. Reuse for any SVG/PNG the profile ships.

## Kill — patterns that cost credibility

1. **Repeated claims.** "4× winner" in six places turns a fact into a sales pitch. State a number
   once, next to the thing that proves it, then never again.
2. **Badge wall as proof.** 35 shields are decoration that lists technologies, not evidence of
   anything built. At most three on a profile (LinkedIn, Email, one demo) and zero in a repo.
3. **Third-party render services.** Typing SVG, stats cards, streak cards, quote widgets, snake,
   view counter: 8 extra origins that can rate-limit or die, and every one of them is a vanity
   metric. A visitor counter measures the visitor, not the work.
4. **Art hotlinked from someone else's repo.** The banner, dividers and flames are
   `muhammad-fiaz/muhammad-fiaz` assets. It reads as a copied template, breaks if that user deletes
   the branch, and is somebody else's licence. Ship your own ≤200 KB SVG/PNG in the profile repo.
5. **Commit farming.** `daily_commits.yml` + `local_committer.py` + a 51 KB dummy-commit file push
   a bot commit every 3 hours. The contribution graph is the first thing a reviewer opens; a green
   wall with no diffs behind it is worse than a sparse, real one.
6. **Binaries in the profile repo.** 27 MB of JPEGs for two trophy photos, in a repo that renders
   one page. Compress to ≤300 KB web-sized JPEG/WebP, or put originals in a release asset.
7. **Portfolio source inside the profile repo.** `App.jsx`, `package.json`, `vite.config.js`,
   `tailwind.config.js` are a React site living in `gourab354/gourab354`. Split them; the profile
   repo holds `README.md` and `assets/` only.
8. **Automation that publishes junk.** Its own tracker rendered `GGG` and `go through the repo` into
   the table. A tracker must skip undescribed repos and tell you to fix the description.
9. **Inline `style=` on images.** `style="border-radius:14px; box-shadow:…"` is stripped by
   GitHub's sanitizer — the CSS silently does nothing. Use attributes that survive (`width`,
   `align`) and CSS-free composition.
10. **`zsh` block with box-drawing characters.** Looks sharp on a desktop and drifts apart at
    mobile width because the borders are hand-counted. If a text block must be a box, keep it under
    ~60 monospace characters.

## The graphical layer — measured on a real render

A banner is the one element that has to survive a 3x downscale. Measured in headless Chromium at
GitHub's phone column (~358 px) and desktop column (~980 px):

| Canvas | Scale at 358 px | A 30 px line becomes | Result |
|---|---|---|---|
| 1280 px | 0.28 | 8.4 px | smear — a repo-count strip there was unreadable, deleted |
| 1024 px | 0.35 | 10.5 px | works: name 76 px → 27 px, credential 34 px → 12 px |
| 640 px, stacked | 0.56 | 16.8 px | diagram labels legible at phone width |

What the first two renders actually broke, and the fix:

- **Role text ran under the motif** — a 49-character role at 32 px ended at x≈836 while the chip
  started at 804, clipping "TinyML". The banner now carries name + a 20-character credential
  (`ECE @ CIT Chennai '29`) and the role sentence lives in the markdown line below, where it wraps.
- **Three side-by-side panels failed** — 352 px columns of 17 px text are 5 px at phone width.
  Stacked rows on a 640 px canvas keep their 21 px lines readable. Same information, one third the
  width.
- **A stat strip in the banner failed twice** — at 1280 px it was 6 px, at 1024 px still 7 px. Repo
  counts are not proof anyway; the auto list already shows the repos with their real descriptions.

Rules: text-only SVG (camo strips scripts, never loads a webfont), one dark surface so both themes
render from a single file, nothing below 30 px on a 1024 px canvas, and a diagram narrow enough to
survive a phone.

## What the transferable profile looks like

1. Centred hero: name, role, one line, three links. Own art or none.
2. Proof strip: 3 rows, each a number plus the link that backs it. Delete rows with no link.
3. Now: two sentences on the current project, with one constraint or number.
4. Projects: the auto-tracked 6-row table — latest *described* work only.
5. Toolbox: grouped by domain, plain code spans, no badges.
6. How I work: three bullets, one sentence each.
7. Links + licence line.

Then the UI pass: theme-aware `<picture>`, `width="100%"` on wide art, ≤1 MB total assets,
no third-party render origin, check in both GitHub themes and at 375 px.
