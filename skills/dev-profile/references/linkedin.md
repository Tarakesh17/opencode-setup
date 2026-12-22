# LinkedIn

LinkedIn states; GitHub proves. Same claims, different length. Anything here must be traceable to
a repo, demo, certificate or role.

Verified 11 Dec 2026 against LinkedIn Help and the live profile. Limits change without notice —
re-check in the form before pasting.

## Limits

| Field | Limit | What actually shows |
|---|---|---|
| Headline | 220 | ~65–70 in search, comments, suggestions |
| About | 2,600 | ~300 chars before "see more" |
| Experience title | 100 | full |
| Experience description | 2,000 per role | ~2–3 lines |
| Education description | 1,000 | ~2 lines |
| Skill | 80 chars each, **100 skills max** | first 3 on the profile card |
| Featured | unlimited, 400 displayed | first 3–6 scanned |
| Post | 3,000 | ~700 before "see more" |
| Comment | 1,250 | ~3 lines |
| Connection note | 200 | full |
| Banner | 1584 × 396 px, ≤8 MB | 4:1 |
| Photo | 400 × 400 min (1000 × 1000 safe) | circle crop |

## What is live, what is gone

Gone — do not build advice on these:
- **Creator Mode** (retired 2024; Follow, Featured and analytics are now on every profile).
- **Skill Assessments** (retired; badges removed).
- **Cover Story** video on the avatar (retired 2023, no replacement).
- **Native multi-image carousels** (retired; PDF document posts replaced them).

Live in 2026, and worth using:
- **Vertical video feed** — 9:16 with captions gets reach beyond the network.
- **Conversational AI search** — recruiters describe candidates in plain language; exact keywords
  in headline and About still anchor the match.
- **Verification** — government ID, work email, or colleague/university vouching. A badge is a
  cheap trust signal; a student can often verify through the college.
- **Name pronunciation** — useful if your name gets misread.
- **Newsletters** — free, and they notify subscribers; only worth it with a publishing cadence.
- **Analytics** — saves, sends/shares, and in-network vs out-of-network reach now visible.
- **AI-content moderation** — repetitive, generic posts are suppressed. First-hand detail wins.

## Audit, not guesswork

Two scripts, both local, no scraping of anyone else:

```bash
# 1. read your own profile through the Firefox login (headless, throw-away profile)
python3 scripts/linkedin_fetch.py https://www.linkedin.com/in/<you>/ --out /tmp/me.txt

# 2. check it against the limits and the banned-phrase list
python3 scripts/linkedin_audit.py /tmp/me.txt
```

`linkedin_fetch.py` copies only LinkedIn cookies into a temporary Firefox profile, scrolls the
profile and its `details/*` pages, and prints the text a visitor sees. It deletes the profile on
exit and never writes server-side. Delete the output file when done.

`linkedin_audit.py` exits 1 on any blocker. Use `--json` when another tool consumes it.

## Headline

The headline is a search field that also reads as a sentence. Formula:

`<role> @ <place> | <degree/year or focus> | <3–4 stack keywords> | <one proof>`

Example:
`ER&D Trainee @ Brakes India | ECE '29 @ CIT Chennai | ESP32 · TinyML · Embedded C · Python`

Rules:
- Front-load the first 65 characters: that slice is all search, comments and suggestions show.
- Use the words a recruiter types: `embedded`, `firmware`, `ESP32`, `TinyML`, `Python`, `C++`.
- Mirror the current role, but do not stop at it. "Trainee at X" alone is 23 characters of nothing.
- No `Aspiring`, `Passionate`, `Seeking opportunities`, no emoji. Emoji break matching and date the
  profile.
- Keep the same name spelling as GitHub and your résumé.

## About

The first ~300 characters carry the section; the rest is for the reader who clicked.

Structure:
1. **Who + what**, one sentence, with the role and the domain.
2. **Proof**, one project, the hard part, the measured result. Numbers.
3. **Two more projects** in one line each, with links.
4. **Stack**, two lines, grouped: firmware / host-side / analysis.
5. **What you want**, one sentence — internship, collaboration, or nothing.
6. **Links**, plain URLs: GitHub, demo, email.

Length: 800–1,800 characters is the working range. 2,600 exists; using it without substance reads
as padding. Anything under ~400 wastes the second-largest keyword field on the profile.

## Experience

- The **current role goes first and must have bullets.** An empty current role is the most visible
  gap on a student profile.
- Format per bullet: `Action → method → result`, with a number or a shipped artifact.
- 3–5 bullets per role; the 2,000-character limit is not a target.
- Do not list your degree as a job. Education covers it; a duplicate "Student" entry adds nothing.
- Projects with no employer belong in Projects or Featured, not as fake experience.

Bullets that pass:
- "Cut boot-to-first-reading latency from 4.2 s to 900 ms by moving sensor init off the Wi-Fi path."
- "Built a 3-node ESP32 rig; logged 2,400 samples used to set the fault threshold."

Bullets that fail: "Worked on various projects", "Responsible for", "Helped the team".

## Featured

3–6 items, in this order:
1. Strongest repo (link — a preview card renders).
2. Demo video, **uploaded natively** (9:16, captions, under 60 s).
3. Second repo, different domain.
4. Résumé PDF.
5. Live demo / Pages dashboard.

An item with no link is a claim. The section is the only place that shows work instead of
describing it.

## Skills

- Up to 100; **the first three are what the profile card shows.** Order by what you want to be
  hired for, not alphabetically.
- 20–35 relevant skills is the useful range. Beyond that, relevance dilutes.
- Delete entries that are course titles ("Introduction to Programming Using Python…") or vague
  ("AI Prompting", "Vibe Coding") on an embedded profile. They occupy slots recruiters filter on.
- Only list what you can defend for five minutes. Endorsements are noise; a repo is evidence.

## Recruiter search

Recruiters search by title, location, skills, industry, and Boolean strings. Weight roughly:
headline > About/experience text > skills > the rest.

- Put the exact target title in the headline (`Embedded Software Intern`, `Firmware Engineer`).
- Spell out both forms where they differ: `C++` and `C/C++`, `IoT` and `Internet of Things`.
- Location matters: `Chennai, Tamil Nadu, India` beats a blank field.
- "Open to work" is a filter. On if looking, off if not — a stale banner costs credibility.

## Posting

- One post per shipped project, not a content calendar. Two a month beats ten in a week.
- Vertical video and PDF document posts get distribution; a bare link gets throttled.
- Open with the result, not "I am thrilled to announce".
- One image or a native video, three hashtags max, repo link at the end.
- Saves and sends matter more than likes; in 2026 they are visible in analytics.
- Generic AI-written posts are actively suppressed. First-hand numbers, failures and photos are not.

## Anti-patterns

- Copying the GitHub README into About — different reader, different length.
- A 40-item skill list with no project behind any of it.
- Certificates above real work in Featured.
- `#OpenToWork` frame plus "not looking" in About. Pick one.
- Requirement lists ("seeking a challenging role…") with no evidence of anything built.
- Third-party profile-score tools that ask for the login.

## Checklist

- [ ] Headline has role + 3 searchable keywords in the first 65 chars.
- [ ] Current role has 3+ quantified bullets.
- [ ] About first 300 chars stand alone and contain a number.
- [ ] Featured has 3–6 items, all reachable, strongest first.
- [ ] Top three skills match the headline.
- [ ] No course titles or vague skills in the skill list.
- [ ] Every link resolves; GitHub link present.
- [ ] Photo and name match GitHub; custom URL set.
- [ ] Public profile checked in a private window.
