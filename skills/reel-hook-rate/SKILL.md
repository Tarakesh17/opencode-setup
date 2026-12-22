---
name: reel-hook-rate
description: Rate a reel's first-3-seconds hook (0-10 and 0-100), name the hook type, check the title/caption promise, time the payoff, show frame evidence for the score, suggest ordered fixes, and check current web trends for that reel's format before answering. Use when asked to rate, score, judge or improve the hook / opening / first 3 seconds of a reel, or "will this hook people".
---

# Reel hook rate

Scores the **first 3 seconds only**. This is a hook judgment, not a view-count prediction.
Distribution (collab, cover, posting hour) is a separate problem — do not fold it into the score.

## Pipeline (always this order)

### 1. Measure

```bash
~/.venvs/japedit/bin/python /Users/tarakesh/Documents/instagram/channels/hookrate.py VIDEO.mp4 --whisper-model base
```

- Instagram URL: `--url https://www.instagram.com/reel/CODE/`
- Already-downloaded reel: `--code CODE --user CHANNEL`
- Whisper: `base` (cached). Use `--whisper-model none` only if the run must be fast.
- Fetched Instagram media is deleted automatically; keep it with `--keep` only if asked.

Outputs in `channels/hookrate/<slug>/`: `sheet.jpg`, `report.json`, `report.md`.

### 2. Look at `sheet.jpg`

Read the sheet image. Do not score from the JSON alone. Check, in this order:

1. Frame 0 — face? action? product? black/white/logo/still?
2. What the first frame promises — compare it with `caption_first_line` in `report.json`. Is it specific, or generic?
3. Text — is there a line at 0.0 s, is it readable at tile size, does it ask a question or open a gap?
4. Change — does something move/cut/pop before 1.0 s?
5. Emotion — expression, eye contact, tension, surprise. The numbers cannot see this.
6. Mismatch — text says one thing, picture says another.
7. Payoff — when does the promised thing become visible? Read the 3 s in four
   windows: 0.0-0.5 s first frame/text/sound, 0.5-1.0 s first change,
   1.0-2.0 s promise progress, 2.0-3.0 s still holding or stalled.

### 3. Adjust the deterministic score

The script's 0-100 is a **baseline**, not the answer. Move it only with sheet evidence, max ±15 points, and state the reason.

Known script blind spots — correct for these:

- **OCR noise inflates `text_hook`.** Garbled but large text still scores 15 (EP 2 does). If the text is unreadable garbage, cut it to 8-12.
- **OCR misses stylised/kinetic fonts** and text over busy footage. If the sheet clearly shows a legible hook line but OCR is empty, add the points back.
- **YuNet misses profile, back-of-head, helmet and distant faces.** A clear human subject facing away can still be a strong hook.
- **Whisper misreads Tanglish.** Do not penalise a reel because the transcript is empty; check the audio onset and the sheet instead.
- **Motion from a single moving element** can look like a cut in the numbers. Trust the sheet.
- **A logo/wordmark open is not a hook**, however bright it is (Build Club's 3 s near-white logo is the example).
- **A slow, deliberate 1.5-2 s hold can be a good hook** if the frame is tense, a face is mid-expression, or the line lands. Do not reward cuts for their own sake.

Then apply the Creedom caps below. A cap is a ceiling, not a score: if the
evidence supports 7.8 but the promise is contradicted, the result is 5.0. Name
the cap in `Why` and in `Adjustment`.

### 4. Fresh web check (mandatory)

After scoring, search **twice** for what is working now in this reel's format and niche:

- `Instagram Reels hook trends <month year>`
- `<genre> reel hook ideas <year>` — genre from the footage (college meme, travel Japan, build/robotics, anime club, internship vlog, birthday edit)
- Optionally `Instagram reels retention first 3 seconds <year>`

Rules:

- Get the real date first: `date +%Y-%m-%d`. Sources must be **roughly the last 60 days**; when in doubt, open the page and read its `last updated` line.
- Cite 2-3 sources: title, site, date, full URL. Never invent a trend, stat or source.
- Prefer Instagram's own creator guidance and measured creator studies over SEO listicles.
- **Local evidence wins.** `channels/EDIT_PLAYBOOK.md` and the channel medians in `channels/CHANNELS.md` override generic advice. If a trend contradicts the channel's own winning reels, say so and keep the local rule.
- Fold only trends that fit this reel's format. No "add a trending audio" if the reel's dialogue is the point.

### 5. Judge the fixes

3 fixes max, ordered by impact on the first 3 seconds, each concrete enough to do in CapCut:

- Give the timestamp and the element: "move the 2.0 s face frame to 0.0 s", not "improve the hook".
- Name the line if the text is the problem: write the replacement line, 5 words or fewer.
- If the hook is already strong, say so and give only the tighten-up.

## Rubric anchors

| Score | What the first 3 s look like |
|---|---|
| 9-10 | Subject + readable promise in frame 0, change by 0.6 s, audio by 0.3 s, specific payoff |
| 7-8 | All three elements present, one arrives by ~1 s; promise clear but not surprising |
| 5-6 | Subject or text only; no promise; static for the first second |
| 3-4 | Black / logo / still / landscape open; text after 1 s; nothing at stake |
| 0-2 | Nothing happens for 3 s |

## Creedom-derived hook rubric

Creedom's public Reel Analyzer treats the hook as the first 3 seconds and
weights it 2x. The rubric below is derived from its public client and published
hook doctrine. Use it as labels and caps on top of the frame evidence, not as a
replacement for it. Evidence: `channels/hookrate/creedom-re/`.

### Hook type (pick one)

`solution`, `curiosity`, `relatability`, `immediate value`, `contrast`,
`question`, `specificity`, `problem-first`, `mistake`, `personal story`,
`controversy`.

Add a second type only when the hook is genuinely dual.

### Promise check

The hook must echo or expand the title/caption promise. Read `caption` and
`caption_first_line` from `report.json`. Mark `match`, `partial` or `mismatch`.
A mismatch caps the score at 5.0. If both caption fields are empty, mark
`Promise: unknown` and do not apply the mismatch cap.

### Payoff timing

The promise or result must be visible by ~1.5 s. Mark `0.0-1.5s`, `1.5-3s` or
`>3s`. Payoff after 3 s caps the score at 7.0.

### Caps

| Condition | Cap |
|---|---|
| Title/caption promise contradicted | 5.0 |
| Pure mystery box ("wait until...") | 5.0 |
| Overpromise the reel cannot deliver | 5.5 |
| Controversy with no relatability or early payoff | 7.5 |
| Payoff after 3 s | 7.0 |
| Vague/generic promise | 6.5 |

Caps are ceilings applied after the ±15 adjustment. If a cap applies, name it
in `Why` and show the capped result in `Adjustment`.

### Bands

| Final score | Band |
|---|---|
| >= 8.5 | Ready to post |
| >= 7.0 | Nearly there |
| >= 5.5 | Needs work |
| < 5.5 | Not ready |

Creedom's shipped client uses these bands. They describe the hook, not the
expected views.

**Scope:** do not score pacing, audio, ending, caption or hashtags here. Creedom
does; hookrate does not. The caption is read only to check the promise, never
judged as writing.

## Output format (exact)

```
HOOK 4.6/10 (46/100) — Scroll-past risk
Type: relatability | Promise: partial | Payoff: >3s | Band: Not ready
Why: <2 sentences tied to frames, text, audio>
Timeline: 0.0-0.5 <...> | 0.5-1.0 <...> | 1.0-2.0 <...> | 2.0-3.0 <...>
Adjustment: 46 → 40 (black open, face at 2.0 s)      # omit if no change
Fixes:
1. <timestamp + action>
2. ...
3. ...
Current trends (checked <date>):
- "<title>" — Site, <date> — <URL> — <one line, and whether it fits>
- ...
Verdict: <one line: ship / fix before posting / re-cut the open>
```

Keep it under 200 words. Keep `Why` to 2 sentences and each `Timeline` clause
to 6 words or fewer. English letters only, Tanglish spelling where the caption
is Tanglish. No Tamil script. No emoji in the report. No preamble.

## Calibration set

| Reel | Score | Why |
|---|---|---|
| `first day/FIRST_DAY_internship_edited.mp4` | 4.6 | 1.73 s of black, face at 2.0 s, text by 1 s — the promise is there but arrives too late |
| `vnr/VNR_VELOCITY_suuravuduvom.mp4` | 8.2 | face at 0.0 s, title by 0.5 s, motion, audio at 0 — strong |
| `netflix doc/STICKER_LEAK_EP2_suuravuduvom.mp4` | 8.2 | face + big title at 0.0 s; OCR is garbled, hold the score near 8 |
| `childhood/edit/work/childhood_v1.mp4` | 6.0 | dark back-view open, no face in 3 s, yellow title at 0.4 s, real climb at 1.2 s |

These are the pre-Creedom baseline scores. On the next run, keep the score
inside the old range unless a named cap applies, and derive the Type, Promise,
Payoff and Band labels from the sheet.

## Rules

- Score the hook, not the whole reel, and not the expected views.
- A strong hook on a 543-view reel is still a strong hook; distribution is a separate diagnosis.
- Never re-run the analyzer "to check" — one run, one sheet.
- Run one heavy job at a time on this machine.
