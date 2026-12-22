---
name: dev-profile
description: Audit and rebuild a developer's public presence — GitHub repo organisation and naming, profile README, pinned repos, topics, licences, releases, Actions/Pages/security features, and the matching LinkedIn headline, About, Featured and project entries. Use when asked to clean up GitHub, make repos look professional, write or fix a profile README, choose pinned repos, add CI/Pages/templates, align LinkedIn with GitHub, or reverse-engineer a reference GitHub profile's style and layout to rebuild another. Free features only; never pushes without approval.
---

# Dev profile

Presentation work, not a portfolio rewrite. The account already has the projects; the job is
making six repos read as one coherent engineer instead of six unrelated uploads.

**Never invent account facts.** Run the audit first and quote its output. Repo counts, stars,
licences and missing topics come from the API, not from memory.

## Pass 1 — audit

```bash
bash ~/.config/opencode/skills/dev-profile/scripts/audit.sh <username>
```

Read the whole output before proposing anything. It reports: profile fields, every public repo
(description, language, stars, licence, topics, homepage, size, default branch, README, releases,
workflows, Pages), then a `FLAGS` block of concrete defects.

Treat FLAGS as the backlog, not as the plan. Order the work by what a recruiter sees in the first
ten seconds: avatar → bio → pinned six → pinned repo READMEs → everything else.

Also inspect the profile repo itself — it is the page, not a project:

```bash
gh api repos/<user>/<user>/contents --jq '.[] | [.type,.name,.size] | @tsv'
gh api repos/<user>/<user> --jq '{size_kb: .size}'   # >5 MB means binaries are in git
```

Binaries, a portfolio app's source, or a commit-farming workflow living in that repo are profile
defects, not repo defects — fixing them is Pass 2b, not Pass 4.

## Pass 2 — identity (10 minutes, highest return)

| Field | Rule |
|---|---|
| Avatar | Face, plain background, same photo as LinkedIn. Not a logo or anime. |
| Name | `First Last`, matching LinkedIn exactly. No handles, no emoji. |
| Bio | ≤160 chars: role + stack + one proof point. `ECE @ CIT '29 · ESP32 + TinyML · built an on-device motor fault detector` beats a keyword list. |
| Company | `@citchennaibuildclub` or the college, not a bare string. |
| Location | City, Country. |
| Website | LinkedIn or a live demo/Pages URL — not a placeholder. |
| Social links | Fill the four slots (LinkedIn, X, YouTube, site). Empty slots look abandoned. |
| Status | Set "Hireable" only if actually looking. |

## Pass 2b — the profile README (the one page people actually read)

Header, not a CV. Style, content order and the measured teardown of a reference profile:
`references/profile-readme-teardown.md`. Draft: `assets/profile-readme.md`.

Order, one screen:

1. **Hero** — one banner image, centred, carrying at most three text elements: name, credential
   or role, nothing else. Paragraph text under it does the explaining, because it stays selectable
   and wraps at phone width. Draw the banner yourself (below); never hotlink another user's assets.
2. **Proof** — three selected projects: one line of what + why, then the numbers as code spans on
   their own line. A project with no working link is deleted, not softened.
3. **Availability** — one line: city, and what you are open to (internship, role, nothing).
4. **Projects** — the auto-tracked list, between `<!-- RECENT_PROJECTS:START/END -->`:

   ```bash
   python3 ~/.config/opencode/skills/dev-profile/scripts/profile_autotrack.py \
     --user <user> --readme README.md --config assets/profile.json --check   # 1 = stale, 0 = current
   ```

   A **list, not a table**: GitHub tables squeeze to one word per line on a phone, while a bullet
   with an indented metadata line stays readable at 360 px. `assets/profile.json` holds a `skip`
   list of repos already written up by hand, so the auto list never duplicates the proof rows.

   Weekly sync: `assets/.github/workflows/profile-autotrack.yml` (list + assets, one commit only
   when something moved). It publishes only repos with a real description and prints the
   `gh repo edit` command for the rest — fix the repo, never the list. No synced-at line inside the
   block (it forces a commit on every run).
5. **Diagram** — one sense → decide → prove band, if the projects really share a loop.
6. **Toolbox** — grouped by domain, plain code spans, no badges. **Education** — one line.
7. Links + licence line.

**The graphical layer** (two generated SVGs, committed with the README):

```bash
python3 ~/.config/opencode/skills/dev-profile/scripts/profile_assets.py \
  --config assets/profile.json --out assets [--check]
```

`hero.svg` (1024×220: name, credential, chip motif) and `system.svg` (640×420, stacked panels).
Rules, each learned from a render that failed:

- **Text-only SVG** — no `<foreignObject>`, no `<image>`, no `@font-face`. Camo strips scripts and
  never loads a webfont, so text must resolve from the viewer's own stack.
- **Mobile-legible type** — 1280 px canvas → ~358 px phone column, a 0.28 scale: a 30 px line lands
  at 8 px and reads as a smear. Keep the banner at 1024 (0.35) and nothing in it below 30 px; make
  the diagram narrower still and stacked, not three columns.
- **One dark surface, both themes** — the art is its own panel, so no `<picture>` swap and no
  second file to keep in sync.
- **Deterministic** — inputs are `assets/profile.json` only, so `--check` is a real staleness test.

Banned on the profile, with the reason:

- **View counters, streak/stats/quote cards, typing-SVG headers, snake** — eight extra render
  origins that can die, and all of them measure vanity. A visitor counter measures the visitor.
- **Badge walls** — 35 shields list technologies, not evidence. Max three, and they are links.
- **Repeated claims** — the same number in six places turns a fact into a sales pitch.
- **Commit farming** — `local_committer.py`, dummy-commit files, a bot commit every few hours. The
  contribution graph is the first thing a reviewer opens; green with no diffs behind it is worse
  than sparse and real.
- **Binaries in the repo** — compress trophy photos to ≤300 KB or ship originals as release assets.
  The profile repo holds `README.md` + `assets/` only; a portfolio site is its own repo.

Rendered-UI gotchas: GitHub **strips inline `style=`**, so `border-radius`/`box-shadow` silently
vanish — use `width`/`align` and CSS-free composition. Images live in a table cell at the cell's
width. Relative `assets/x.svg` works but is camo-cached, so a rename needs a cache-busting query.
A box-drawing `zsh` block tears at mobile width past ~60 monospace characters.

**Studying a reference profile** (same loop as a reference video): pull the README plus
`contents` and `.github/workflows` through the API, measure it (lines, badge count, distinct
render origins, repo sizes, how many times a claim repeats), then split into KEEP and KILL with the
reason attached. Write the result to `references/`, never into the skill body — the body carries
rules, the reference carries evidence.

## Pass 3 — pinned repositories

Six slots, **manual UI only** — GitHub exposes no public API for pinning. Say so instead of
writing a GraphQL mutation that does not exist.

Pick with this rule: **3 deepest + 3 breadth.** Deepest = hardest technical work with evidence.
Breadth = a second language/domain and one thing a non-specialist understands.

Every pinned repo must pass the tile test at ~300 px: name readable, description one line, and a
social preview or README image that is not a wall of text. If a repo cannot pass, pin a different
one — do not "fix it later".

## Pass 4 — repo triage

For each repo choose exactly one action and state the reason:

- **Keep** — has a reason to exist, gets the README standard below.
- **Rename** — lowercase, hyphens, `domain-thing` (`esp32-motor-fault-tinyml`). Never trailing
  hyphens or underscores; `gh repo rename` keeps redirects.
- **Archive** — finished coursework, useful as evidence, no maintenance claim. Archived repos
  read as honest, not dead.
- **Private** — half-finished, secrets-adjacent, or tutorial clones.
- **Delete** — only with explicit user confirmation, never on inference.

Kill the noise: forks, `test`, `untitled`, duplicate language exercises. A six-repo account with
six deliberate repos beats a thirty-repo account with six deliberate ones.

## Pass 5 — README standard

Use `assets/repo-readme.md`. Structure, in this order:

1. **One-line what** + one-line why it matters.
2. **Proof** — screenshot, GIF or demo video near the top. A repo with a 15 MB demo video and no
   poster frame gets skipped.
3. **Results** — the number. Accuracy, latency, cost, views — whatever the project measured.
4. **Quickstart** — copy-pasteable, verified on a clean machine.
5. **How it works** — short, with a diagram or ASCII flow.
6. **Repo map** — 5–8 lines max.
7. **Reproduce / data** — where raw data and results live.
8. **Licence** + citation if there is a paper.

Rules that actually change perception:
- First 8 lines must stand alone; GitHub truncates on mobile.
- No badge wall. At most three: build, licence, demo.
- No "coming soon", no empty Roadmap section.
- Absolute image URLs or repo-relative paths that survive rename; no `localhost` screenshots.
- Delete the default GitHub README text.

## Pass 6 — advanced features, by payoff

Do these in order; stop when the marginal repo is clean.

**Scaffold the cheap parts in one shot** (never overwrites):

```bash
bash ~/.config/opencode/skills/dev-profile/scripts/scaffold.sh <repo-dir> python|node
```

1. **Topics** — 6–10 per repo, lowercase, no `#`. Audience keywords first (`esp32`, `tinyml`,
   `embedded-c`), then domain (`predictive-maintenance`). Fetch GitHub's own topic suggestions
   from the repo page; do not invent tags nobody searches.
2. **Releases** — `gh release create v1.0.0 --generate-notes`. Ship binaries, datasets and the
   demo video as release assets, not in git history.
3. **CI** — copy `assets/.github/workflows/ci-python.yml` or `ci-node.yml`. Keep it to lint +
   tests + one artifact. A red badge is worse than no badge.
4. **Pages** — for dashboards and demos. Deploy from Actions, not a `gh-pages` branch.
5. **Issue forms + PR template** — `assets/.github/`. Cheap, signals process.
6. **Dependabot** — `assets/.github/dependabot.yml`, weekly, grouped.
7. **CodeQL + secret scanning + push protection** — Settings → Code security. Free on public
   repos, two clicks, and it is the single best "this person ships responsibly" signal.
8. **Rulesets** — protect `main` on repos with CI. Solo work: require PR + passing checks, allow
   admin bypass so you are not locked out.
9. **Social preview** — 1280×640 PNG, **manual UI upload**, no API. Do it for the pinned six only.

Details, pinned action versions and exact commands: `references/github-advanced.md`.
Folder layout, naming and licence choices: `references/github-repos.md`.

## Pass 7 — LinkedIn mirror

Read `references/linkedin.md` first. The rule: **same claims, different length.** GitHub proves,
LinkedIn states.

Audit the live profile instead of guessing:

```bash
python3 ~/.config/opencode/skills/dev-profile/scripts/linkedin_fetch.py \
  https://www.linkedin.com/in/<you>/ --out /tmp/me.txt
python3 ~/.config/opencode/skills/dev-profile/scripts/linkedin_audit.py /tmp/me.txt
rm /tmp/me.txt
```

`linkedin_fetch.py` reads your own profile through the Firefox login in a throw-away headless
profile; it never writes anything server-side. `linkedin_audit.py` exits 1 on any FAIL. Neither
touches anyone else's account.

Fix in this order, because it is the order a visitor sees:

1. **Headline** — 220 max, but only the first ~65 show in search and comments. `Trainee at X` is
   23 characters of nothing; use `<role> @ <place> | <degree/year> | <3–4 keywords> | <proof>`.
2. **Current role** — the top experience entry needs 3+ quantified bullets. An empty current role
   is the most visible gap a student profile can have.
3. **About** — first ~300 chars carry it. 800–1,800 characters is the working range; 2,600 exists
   but only earns its space with results.
4. **Featured** — 3–6 items, strongest repo first, demo video uploaded natively. Unlimited items
   are allowed (400 displayed); more than six is self-sabotage.
5. **Skills** — up to 100 (not 50; that limit is gone), each 80 chars. First three show on the
   card. Delete course titles and vague entries; 20–35 relevant is the range.
6. **Education** — degree, years, CGPA only if strong. Do not list the degree again as a job.
7. **Posting** — one post per shipped project; vertical video and PDF document posts travel,
   bare links do not. Saves and sends are the metrics to watch.

Do not recommend retired features: Creator Mode, Skill Assessments, Cover Story, native
carousels. They no longer exist. Do not recommend third-party profile-score tools.

Character limits and the retired list: `references/linkedin.md`, verified 11 Dec 2026.


## Verify before reporting done

- `audit.sh` re-run shows topics, descriptions, licences and releases where you claim them.
- Profile README: renders in both GitHub themes; every image ≤300 KB; total `assets/` ≤1 MB; no
  `http` origin other than GitHub's own; no inline `style=`; the list regenerates to no diff.
  `python3 scripts/profile_autotrack.py --user <u> --readme README.md --config assets/profile.json
  --check` exits 0, and so does `python3 scripts/profile_assets.py --check`.
- Profile images: `hero.svg`/`system.svg` open in a browser at 390 px and 1012 px — the name, the
  credential and every diagram label are legible at both, with nothing clipped by the motif.
- Every changed README link resolves (HEAD request or click).
- CI is green: `gh run list -R OWNER/REPO -L 3`.
- Pinned six verified visually on the profile page, not assumed.
- LinkedIn: `linkedin_audit.py` exits 0, and the first 300 About characters read as a standalone
  paragraph in the mobile preview.

## Guardrails

- **Public pushes need explicit approval.** Prepare the diff, show it, wait.
- Never delete or force-push on inference.
- Pinning and social preview are UI-only; hand those over as a checklist.
- `linkedin_fetch.py` reads the signed-in user's own profile only. Never point it at anyone else,
  and never post, connect or message from a script.
- Free features only. No paid Actions minutes, no third-party profile widgets that phone home.
- No visitor counters, streak cards or "profile views" badges — they read as noise, and most are
  third-party services with an uptime risk. Same for typing-SVG headers and the snake animation.
- No commit farming: no auto-committer Action, no dummy-commit file. If the graph is thin, the fix
  is shipped work, not a cron.
- Never hotlink images from another user's repo, and never ship >1 MB binaries in a profile repo.
