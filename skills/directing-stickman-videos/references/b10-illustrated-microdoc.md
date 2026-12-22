# B10 · 图解微纪录片风 / Illustrated Micro-Doc

Style module inside `directing-stickman-videos`, produced as an **external code project** like
[B7](b7-pixel-theater.md), [B8](b8-greek-mythology.md) and B9. It is not a `project.json` style in the
shared CLI: `autopilot.mjs init` does not create it, and `workflow --style B10` does not resolve it. Follow
[Autopilot](autopilot.md), the [common production gates](autopilot-production-qa.md), the
[story-led sound system](autopilot-sound-system.md) and the [B completeness gate](b-delivery-completeness.md).
Keep the other styles untouched.

## Authority and what was actually inspected

The reference is the public account **[@oddpocketyt](https://www.instagram.com/oddpocketyt/)** ("Odd Pocket"):
22 reels published 25 Nov – 13 Dec 2026, 42 followers, 720×1280, 24 fps, 32–68 s. Six reels spanning every
series were downloaded and measured on 14 Dec 2026 — three parts of a Doctor Doom origin, a Thanos/Doom
cross-over, a "WHAT IF…" episode and two place/fact one-offs. The media is **not bundled** (Instagram terms,
and the workspace deletes fetched reels); `assets/b10/reference-spec.json` carries the measurements, the
transcribed overlay text and the provenance.

Measured facts that define the style, not impressions:

| Observation | Measurement |
| --- | --- |
| Reach is cold | 1.3k median views on 42 followers, 5.2k best — Explore carries it, so every reel works with zero context |
| Same skeleton, different words | Every reel: series kicker + episode title on top, one caption line at the bottom, CTA end card |
| Text is composited, not generated | Temporal std inside the header glyphs 0.16–0.79 / 255 against 13.9–15.5 in the moving background |
| Slow illustrated animatic | 5–7 hard cuts per 40–57 s (6–10 s per shot), global camera shift under 6 px/frame, one reel's median frame difference 0.4 / 255 |
| Dark stage, one accent | 41–65 % of pixels near `#101010`, one saturated accent light, luma mean 30–45, film grain present even in the corners |
| Voice-led, no beat edits | Near-mono (L/R 0.97–0.99), −14.5 LUFS, LRA 2.1–2.6 LU, 48–57 % of energy in 100–300 Hz, onset periodicity 0.06–0.08 |

The reusable asset is the **format layer** — header tiers, caption engine, pacing, end card, audio balance.
The Doctor Doom/Thanos artwork, the Marvel IP, the exact titles and the reference's own recordings are not.
Draw the new story's own cast, and never reuse a reference character, logo or soundtrack.

## Fixed layout

One vertical frame, three bands. Measure against `reference-spec.json`; the percentages are of frame height
and must survive a 1080×1920 delivery.

| Band | Reference (1280 tall) | Use at 1920 tall |
| --- | --- | --- |
| Series kicker | top of band 10.1–15.3 %, cap 34–35 px (2.7 %) | cap 52 px, top 195–295 |
| Episode title | top of band 14.8–20.1 %, cap 50–51 px (3.9 %) | cap 76 px, top 285–385 |
| Caption line | top 75.6–80.6 %, cap 37–46 px (2.9–3.6 %), bottom edge ≤ 84.2 % | cap 56–69 px, bottom edge ≤ 1615 |
| Watermark (optional) | left inset 46 px, cap 20–31 px, top ≈ 3.6 % | left 70 px, cap 40–60 px, top ≈ 70 |

Rules:

- The header is **two tiers, not one**: a small series kicker above a larger episode title. Reuse the kicker
  word for word across the series; change only the episode line. One header colour per series.
- Header and caption must never collide with the subject's face. Compose the illustration with a reserved
  top 22 % and bottom 25 %; if the beat needs the full frame, move the caption down and shorten it.
- The caption is one line of **3–5 words** (two lines only when the phrase genuinely needs it), all caps,
  heavy grotesque, warm white or gold, **no background plate**, soft outer glow. Colour each word by who is
  speaking: villain purple `#c9a6ff`, neutral green `#8af0b0`, emphasis gold `#dfd466`.
- Caption chunks follow the narration phrase, not a timer: 1.5–3.0 s each, one chunk per breath group.
- Safe area: keep every glyph clear of the top 6 % and the bottom 18 % of a 1080×1920 frame — Instagram's own
  UI sits there.

## Drawing grammar

- **Illustrated 2D, flat-shaded.** A readable silhouette, one dominant shape per character, one identity prop
  (mask, crown, glove, hood). Flat fills, one rim/glow light, soft edges. Not stick figures, not pixel art,
  not 3D, not photographic.
- **Dark stage.** Near-black ground, one saturated accent light, a vignette that pulls the eye to the subject.
  Add grain at 3–6 / 255 — the reference carries grain everywhere, including the corners.
- **Inset panel** for a memory, a vision or a "meanwhile" beat: a rounded card inside the frame, brighter than
  the stage, with its own light. This is the reference's main way of changing location without a cut.
- **One cast per series.** The villain's palette and mask never change between parts; a new part may add a
  costume, not a face.
- **Camera, not cuts.** Per beat, one slow push or pull (under 6 px/frame equivalent). Hard cuts belong at
  story beats — 5–7 in a 40–60 s episode, no whip pans, no zoom punches, no flash frames.
- Where a free local pipeline cannot reach this drawing quality, say so and disclose the limit. Do not
  silently substitute B2 paper texture, B7 pixels or B8 cartoon limbs and call it B10.

## Story shape

1. **0–3 s** — kicker + title already on screen, the first caption names the promise, the picture is moving.
   No black open, no logo-only open, no slow fade-in.
2. **3 s → 70 %** — 4–8 beats, each one idea: one picture change, one caption line, one small motion.
   The episode's question is restated once at the first turn.
3. **70–90 %** — the payoff: the reversal, the number, the reveal. This is the rewatch hook.
4. **90–100 %** — end card for 2–4 s: `FOLLOW FOR PART N`, `NEXT PART N`, a dated promise, or a question to
   the comments. One CTA, not three. The last frame should read back into frame 0.

Series parts must be self-contained: a viewer arriving at part 4 must still get the premise inside 3 s.

## Production route (free, local)

1. **Script in beats.** 9–14 beats, 3–6 s each, one caption phrase per beat. Write the caption text first —
   if a beat has no 3–5 word line, it is not a beat.
2. **Art per beat.** Draw or generate the still with one light direction and flat fills (PIL/numpy drawing,
   or an approved image route). One file per beat, native 1080×1920, with the reserved top/bottom bands empty.
3. **Motion per beat.** Slow push/pull and small local movement inside the still; hard cuts between beats.
   `ffmpeg` `zoompan` or a numpy warp is enough; there is no 3D camera here.
4. **Overlay.** Render the text layer with [`scripts/b10-overlay.py`](../scripts/b10-overlay.py) from a plan
   JSON — header, per-word coloured captions and the end card, at the measured geometry. Composite the PNGs
   over the picture; never draw text with ffmpeg on this machine (no libass/drawtext).
5. **Voice.** One narrator, deep register, 150–165 wpm, checked with
   [`video-edit` §4](../../video-edit/SKILL.md) `vo_qc.py` — PASS is the gate.
6. **Bed.** Sparse low music/ambience, 12–14 LU under the voice, filling the gaps rather than driving them.
   Final −14 LUFS / TP −1.5, near-mono is acceptable and matches the reference.
7. **Encode.** 1080×1920, 24–30 fps, one MP4 with the mix. Then play the actual file once at normal speed.

## Acceptance for B10

- **Format**: header tiers and caption band land inside ±1.5 % of the measured fractions; nothing crosses the
  safe area; captions readable at 1× phone size; per-word colour matches the speaker.
- **Story**: the promise is named by 3 s, the payoff lands in the last third, the last frame reads into the
  first, the end card holds 2–4 s.
- **Picture**: illustrated flat-shaded grammar kept (no photographic texture, no mixed line weights), grain and
  vignette present, cast identity stable across beats, no beat with a still that never moves.
- **Sound**: `vo_qc.py` PASS on the delivered MP4, bed at least 10 LU under the voice, full listen at original
  speed.
- **Delivery**: the [B completeness gate](b-delivery-completeness.md) with `style: "B10"`, native review kind
  `illustrated`, plus the technical probe. Its review object carries
  `checks: [{id, verdict}]` for `format_layout`, `story_shape`, `drawing_grammar`, `caption_engine`,
  `sound_mix`, `technical`, a `continuous_review` with 1× coverage over the whole runtime, and no unresolved
  issues.

## Not this style

- 12–25 s meme reels, beat-synced velocity edits, talking-head cuts — those stay in
  [`video-edit` §3](../../video-edit/SKILL.md).
- Pixel art (B7), cartoon mythology (B8), whiteboard explanation (B9), painted meme puppets (B6).
- A reference account's IP, cast, titles or soundtrack. Study the format; author the story.
