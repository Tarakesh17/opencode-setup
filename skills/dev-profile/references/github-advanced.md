# Advanced GitHub features

Free-tier features only. Versions below were current at the last check (Dec 2026) — re-verify with
`gh api repos/OWNER/action/releases/latest --jq .tag_name` before writing them into a workflow.

## Profile README

Mechanics, and the three ways it silently fails:

1. Repo name must equal the username **exactly**, including case.
2. Repo must be **public**.
3. `README.md` must be at the repo root on the default branch.

Kept private, it renders nothing. The repo itself appears in the repo list unless you pin others;
that is expected and harmless.

Content rules: one screen, no badge wall, 3–5 links, current work at the top. A profile README is
a header, not a CV — the CV is LinkedIn. Avoid third-party stat cards: they add a request to
someone else's server, break when that service dies, and mostly measure vanity.

`assets/profile-readme.md` is a filled draft; order, banned patterns and the rendered-UI gotchas
are in Pass 2b of `SKILL.md`; the measured teardown of a reference profile is
`references/profile-readme-teardown.md`.

**Auto-tracked project list.** Markers in the README, a scheduled Action rewriting between them:

```
<!-- RECENT_PROJECTS:START -->
- **[repo](url)** — description from the repo, cut on a word boundary
  `Python` · Dec 2026
<!-- RECENT_PROJECTS:END -->
```

A list, not a table: a four-column table at 360 px collapses to one word per line, while a bullet
plus an indented metadata line stays readable. Generator `scripts/profile_autotrack.py` (stdlib
only), workflow `assets/.github/workflows/profile-autotrack.yml`. It publishes only repos with a
real description — `GGG`, `test`, `go through the repo`, empty and idle ones are skipped and
reported with the `gh repo edit --description` that would fix them. `--config assets/profile.json`
supplies a `skip` list so repos written up by hand in the proof section never reappear here.

Same workflow, second generator: `scripts/profile_assets.py` redraws `assets/hero.svg` and
`assets/system.svg` from the same config, so the banner, diagram and list stay one unit. Four rules
learned the hard way: keep the run **weekly** (six-hourly only adds bot commits), never write a
synced-at timestamp into the block (it changes every run and guarantees a diff), commit **only**
when `git status --porcelain` is non-empty, and keep the whole assets folder under 1 MB — a
profile repo that grows binaries is a profile defect.

## Pinned repositories

Six slots, **UI only**. GitHub has no REST or GraphQL mutation for user-pinned repos (GraphQL
exposes `pinnedItems` for reading only). Hand over a click list:

1. Profile → **Customize your pins**.
2. Tick six, save, then open the profile in a private window and check the tiles.

Selection: 3 deepest + 3 breadth. Every pinned repo needs a description, a licence and an image.

## Social preview

**UI only** (Settings → General → Social preview). 1280×640 PNG, ≤1 MB. It is what shows in Slack,
X, LinkedIn and Discord link unfurls — the cheapest branding win on the platform. Do the pinned
six, skip the rest.

## Actions: pinning and permissions

Pin major versions. `@master` is how supply-chain incidents happen.

| Action | Current |
|---|---|
| `actions/checkout` | `v7.0.1` |
| `actions/setup-python` | `v7.1.0` |
| `actions/setup-node` | `v6` |
| `actions/cache` | `v6.1.0` |
| `actions/upload-artifact` | `v7.0.2` |
| `actions/download-artifact` | `v8.0.2` |
| `github/codeql-action` | `v2.27.6` |
| `actions/dependency-review-action` | `v5.0.1` |

`v7` / `v6` tags track the latest patch; pinning the exact patch is stricter but needs Dependabot
to stay sane. For a portfolio, major tags + Dependabot is the right trade.

Baseline workflow rules:
- `permissions: contents: read` at top level; widen per job only.
- `concurrency: { group: ${{ github.workflow }}-${{ github.ref }}, cancel-in-progress: true }`.
- `timeout-minutes` on every job. Default is 6 hours.
- Cache by lockfile hash, not by date.
- Artifacts for anything a human might want: reports, plots, built binaries.

## Pages

Two modes: **Deploy from a branch** (simple) or **GitHub Actions** (correct for anything built).
For a static dashboard, Actions is better because the build is reproducible and the branch stays
clean.

```bash
gh api -X POST repos/OWNER/REPO/pages \
  -f 'build_type=workflow' 2>/dev/null || \
gh api -X PUT repos/OWNER/REPO/pages -f 'build_type=workflow'
```

Then the workflow needs `permissions: { pages: write, id-token: write }` and a `deploy-pages` job.
Free for public repos. Limits that bite: 1 GB published site, 100 GB/month soft bandwidth, 10
builds/hour. Never host secrets or an API key in a Pages build — it is fully public.

## Issue forms and PR template

`.github/ISSUE_TEMPLATE/bug_report.yml` (YAML forms, not markdown) gives structured fields and
required inputs. `.github/ISSUE_TEMPLATE/config.yml` turns off blank issues and adds contact links.
`.github/pull_request_template.md` with three checkboxes is enough.

Solo repos benefit too: it makes the repo read as maintained, and it gives future-you a checklist.

## Dependabot

`.github/dependabot.yml`, weekly, grouped so you get one PR not nine:

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule: { interval: "weekly" }
    groups: { python: { patterns: ["*"] } }
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule: { interval: "weekly" }
```

Enable "Dependabot security updates" in Settings → Code security as well; that part is separate
from `dependabot.yml` and catches CVEs in transitive deps.

## Security features (all free on public repos)

| Feature | Where | Why |
|---|---|---|
| CodeQL default setup | Settings → Code security | Finds real bugs; one toggle, no workflow file |
| Secret scanning | same | Catches committed keys |
| Push protection | same | Blocks the key before it lands |
| Dependency graph + alerts | same | Free SCA |
| Private vulnerability reporting | same | Gives researchers a channel |

If a key ever lands: rotate it first, then rewrite history. Deleting the commit is not enough —
it stays in forks, caches and the API.

## Rulesets / branch protection

Settings → Rules → New ruleset → target `main`:
- Require a pull request before merging.
- Require status checks: your CI job name.
- Block force pushes.
- **Allow admin bypass** on solo repos, or you will lock yourself out at 1 a.m.

## Environments and secrets

- Repo secrets: Settings → Secrets and variables → Actions.
- Environment (`production`) with required reviewers for anything that deploys.
- Never echo secrets; GitHub masks known values but not transformations of them.
- OIDC (`permissions: id-token: write`) beats long-lived cloud keys where supported.

## Reusable workflows

`.github/workflows/reusable-ci.yml` with `on: workflow_call`, then in each repo:

```yaml
jobs:
  ci:
    uses: OWNER/ci/.github/workflows/python.yml@main
```

Only worth it at 3+ repos with the same stack. Below that, copy the file.

## Badges that do not rot

- Build: `https://github.com/OWNER/REPO/actions/workflows/ci.yml/badge.svg` (live, free)
- Licence: shields.io static (`/github/license/OWNER/REPO`)
- Demo: a plain link, not a badge

Avoid: visitor counters, streak stats, "profile views", trophy cards, typing SVGs. They add
latency, depend on third parties and signal template-following over engineering.

## gh cheatsheet

```bash
gh repo view OWNER/REPO --web
gh repo edit OWNER/REPO --description "..." --add-topic a,b --homepage URL
gh repo rename new-name -R OWNER/old
gh repo archive OWNER/REPO --yes
gh release create v1.0.0 -R OWNER/REPO --generate-notes
gh run list -R OWNER/REPO -L 5
gh run watch -R OWNER/REPO
gh workflow list -R OWNER/REPO
gh api repos/OWNER/REPO/traffic/views   # 14-day window, needs push access
gh api graphql -f query='{ viewer { repositories(first:100){ nodes { name } } } }'
```

## Gotchas

- Action `GITHUB_TOKEN` cannot trigger other workflows (no recursive runs).
- Markdown on GitHub is sanitized: inline `style=` is stripped from `<img>`, `<td>` and `<div>`, so
  CSS-only polish (radius, shadow, gradient) never renders. `width`, `height`, `align` survive.
- README images are proxied through camo and cached by URL: replacing a file behind the same path
  can serve the old bytes, so rename or add `?v=2`.
- `pull_request` from a fork gets a read-only token and no secrets — by design.
- Scheduled workflows are disabled after 60 days of repo inactivity.
- Pages deploy from a private repo needs a paid plan; public is free.
- Deleting a repo does not free its name instantly for reuse in all caches/CDNs.
- Topics are capped at 20 per repo.
- A README image hosted in the same repo is served through camo; relative paths work, but absolute
  `raw.githubusercontent.com` URLs are more reliable in package registries.
