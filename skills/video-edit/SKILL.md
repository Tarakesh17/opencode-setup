---
name: video-edit
description: Single entry point for ANY video edit. Cut, trim, assemble, silence/filler removal, vertical reel/short, talking-head edit, captions, music mix, motion graphics, 3D camera moves, motion tracking, keyframe animation, explainer, a hook check, or a shot-by-shot breakdown of a reference video (filmed vs AI vs code, captions, cuts, audio, remake plan). Also routes the Instagram agent pack (write a reel from an idea, caption, swipe file, post-mortem) and C++ 3D code-rendered films (code-to-video-cpp). Use whenever the user asks to edit, cut, trim, fix, assemble or finish a video, make a reel/short from clips, asks which editor to use, asks for a 3D camera move, motion track, keyframes or to stabilise / attach text to a moving object, or shares a reference video/account and asks how it was made or how to remake it. Routes to the right specialist skill and runs the edit.
---

# Video edit — router + house rules

This is the default skill for any "edit this video" request. Do not improvise a pipeline from scratch:
pick one lane below, load that skill's `SKILL.md`, and follow it. This file carries only what is shared
by every lane (machine limits, QC gates, delivery), so it never duplicates a lane's instructions.

## 0. Non-negotiables

1. **Route before you render.** State the lane in one line ("lane: reel velocity"), then load that skill.
2. **Never ship an unverified file.** `ffprobe` the output and read frames before delivering.
3. **One heavy job at a time** (8 GB Intel i5, heavy swap): render, Remotion, Manim, whisper — one only.
4. **Terse replies.** Tanglish in English letters only. No Tamil script in any user-facing output.
5. **Originals are never modified.** Copy into `work/`, render to a unique name, `mv` into place after QC.
6. **Delete fetched Instagram media** after analysing it.

## 1. Intake — max 3 questions, infer the rest

Ask only what the files cannot tell you:

1. **Source** — file, folder, or code/web target? (If a folder, treat every clip as a source.)
2. **Target** — 9:16 reel / 16:9 long-form / 1:1 / 4:5, and rough length.
3. **Sound** — no music, a named track, or pick one. Reels ship as **one MP4 with the music mixed in**;
   never a separate no-music copy.

Everything else (fps, look, cut density, text) comes from the lane's defaults and the source footage.

## 2. Routing table

| Request looks like | Lane | Skill to load |
|---|---|---|
| Vertical reel / short / "velocity" montage, music-driven, beat cuts | **House reel lane** (§3) | none — use `~/editkit` directly |
| Talking head + speech, cuts mistakes/silence, motion graphics, 16:9, English/Hindi | `ai-video-editor` | `skill: ai-video-editor` |
| "Cut the silence / dead air / filler words", transcript-based, join takes | `whisper-cut` (word timings) or `ffmpeg-auto-edit` (silence-only, inspect first) | `skill: whisper-cut` / `skill: ffmpeg-auto-edit` |
| Any lane needs a generated narrator | **Voice-over rules** (§4) before the lane's own render | `scripts/vo_qc.py` |
| Product promo, shot cards, typography/motion-graphics inserts, beat sync, SFX search | `video-shotcraft` | `skill: video-shotcraft` |
| Remotion React code: create/modify a Remotion composition, markup, captions, maps, Elements, rendering, Studio, upgrade | `remotion-best-practices` (official Remotion skill) | `skill: remotion-best-practices` |
| Explainer, math/algorithm/data animation, 3Blue1Brown style | `manim-video` | `skill: manim-video` |
| No footage at all, prompt-to-video, cloud render + stylised captions | `open-edit` (needs VEED CLI/credits) | `skill: open-edit` |
| New stickman / faceless explainer / illustrated micro-doc from a topic or script (not an edit of existing footage) | `directing-stickman-videos` (B10 for the narrated illustrated format) | `skill: directing-stickman-videos` |
| Code-rendered 3D film in C++: "find a 3D style / recipe", "make this in code", Bauhaus / wet-streets look | `code-to-video-cpp` (§11) | `skill: code-to-video-cpp` |
| 3D camera move, motion tracking, keyframe animation; attach text/logo to a moving screen/floor/wall; stabilise a clip; 2.5D parallax from a still | **Camera / tracking / keyframes** (§12) — `scripts/camkit.py` | this skill §12 (real 3D code film → `code-to-video-cpp` §11; React Three → `remotion-best-practices`) |
| Write a Reel from an idea: hook options, spoken script, on-screen text, timed beat sheet | `ig-reel` (§10) | `skill: ig-reel` |
| Caption, first line, hashtags, packaging a finished reel | `ig-caption` (§10) | `skill: ig-caption` |
| "What's working in my niche", swipe file, "why did this flop", weekly plan, long video → reels | `ig-viral`, `ig-audit`, `ig-plan`, `ig-repurpose` (§10) | `skill: ig-viral` / `ig-audit` / `ig-plan` / `ig-repurpose` |
| "Rate / improve the hook", "will this stop the scroll" | `reel-hook-rate` | `skill: reel-hook-rate`, or the `@hookrate` agent |
| "How was this video made / is it AI / remake this", or a reference account to study | `rea-video` (§9) | `~/.venvs/rea/bin/rea-video` |
| Reel ends up finished and public-facing | QC gate (§6) | `@hookrate` agent last |

Not video: `pptx`, `graphify`, `headroom`, `ponytail`, `anti-ai-poster-design` — skip them for video work.
Text-only Instagram lanes (`ig-carousel`, `ig-story`, `ig-profile`, `ig-comment`, `ig-reply`, `ig-dm`) are
not edit lanes; `ig-human` (§10) runs on any copy before it is shown.

Ties: a **vertical** talking-head clip goes `ai-video-editor` only if it is 16:9 and transcription-driven;
otherwise cut in `whisper-cut`, then finish in the house reel lane. A reel built from **new** generated
visuals is `open-edit` / `manim-video` / `code-to-video-cpp` (code render, §11); a reel from **your own
footage** is the house lane. A reference video you want to **understand** goes `rea-video`; the same
footage you want to **finish** goes the house lane. A reel that starts as an **idea** goes `ig-reel` →
shoot/cut in the house lane → `ig-caption` + `ig-human` → `@hookrate` on the file → `ig-audit` after posting.

## 3. House reel lane (the default for reels)

Vertical 1080×1920, 30 fps, energetic beat-synced cuts, 12–25 s.

```python
import sys; sys.path.insert(0, "/Users/tarakesh/editkit")
import ek, vel
vel.W, vel.H = 1080, 1920
from vel import Clip, FX, Reel, look_mass, look_fest, look_vlog
```

Build order (see `11 Diwali/edit/` for a complete worked example):

1. **Analyse once, cache it.** 10 Hz luma + motion, 20 Hz RMS per clip → `work/analysis.json`
   (`analyze.py`). Never re-scan sources per render.
2. **Allocate shots from unique windows** (`shots.py`). This is the bug that cost a day on Diwali v1:
   - no `(clip, source_second)` used twice, guard band between windows;
   - never the same clip twice in a row;
   - cap shots per clip (`MAX_SHOTS`) — one clip supplying 8 of 35 shots reads as repetition even
     when the frames differ;
   - put the single strongest window first (the hook), ramp energy, heaviest shots at the drop;
   - frames you have actually **seen** win: `BAN` the handrails, whip-pans, blown whites, near-blacks,
     and `QUALITY`-weight the ones that read (`1.5`+) or are duplicates (`<0.6`).
   - Verify before rendering: print the plan and assert zero overlapping spans.
3. **Cut grid on real onsets**: `vel.snap_hits(song, offset, grid, win=0.09)`; drop points closer than
   0.22 s; no 3-frame stubs at the tail; reserve the last 1.5 s for the end card.
4. **Render** with `Reel(segs, fx, total)`, `reel.write(out, wav)`; `FX` gives punches/shakes/flashes.
5. **Audio**: `vel.music_bed(...)` + `ek.Mix` SFX (`ek.whoosh`, `ek.boom`) +
   `vel.finish_mix(music, sfx, total, wav)` → −14 LUFS. One mix, no stems.
6. **Text**: `ek.text_block(text, fnt="anton", ...)` → `ek.rgba_np` → alpha-over in `Reel.render`.
   Hook text on the **lower third** (≈58/68/76 % height) so it does not cover the face; subtitle on a
   translucent plate; the hook must be legible at tile size.
7. **Metric/UI cards** (the @tharunkumar.co look, 20k likes): cut to full-frame black, big white number
   (60–70 % width), one mint accent (`#3EE8B5`), thin rounded stroke, dot + caps label above the number,
   0.4 s pop-in, ~1.2 s hold, hard cut back to the talking head. Built:
   `ek.metric_card("×2", "REWATCH", "every view counts twice", foot="0:12")` → full-frame RGBA,
   composite at (0,0). `chips=90` draws the viewer-dot test group. PIL only — no Remotion.

Sources: 4K/HLG iPhone clips are slow (~0.4 fps) — bake tone map + grade to a `.cube` and pass
`Clip(size=(1920,1080), lut=...)`, or `size=` to downscale before the grade.

### Reel rules (evidence-backed, apply to every reel)

1. Ship as a **collab** with ≥1 member account from the moment of posting — never solo.
2. Hook = text or a face in frame 1. Never a still, windshield, black frame, or logo alone.
3. One consistent title template per account, always in the same place.
4. Vertical, 12–25 s for meme reels; vlogs ~1 s per shot with subtitles, not voice-over.
5. Cover readable at tile size; ≤5 hashtags; short first caption line; follow-CTA in caption + end card.
6. **Design for the distribution gate.** Instagram tests a reel on ~10% of followers: pass = rewatch
   ≥2x, shares 1–5% of viewers, 3 s hold. Build the loop (last frame flows into frame 0), put the
   payoff at ~70–80% so a rewatch is cheap, and add one "send this to…" line (caption + end card).
7. Read stats at **24 h**: 3 s hold, shares, saves. Likes are not the score.
8. **Skip rate is the reach test, not likes.** Skip rate = the share of initial views that skipped in
   the first 3 s (Reels insights since Aug 2025, replacing view rate; creator tests in 2026 rank it
   above likes for reach). Content worth staying for lowers it; 2026 benchmarks: ≤45% healthy,
   >50–60% rework the opening. Likes are approval only.
9. **Reels only for video — no feed posts.** Every video ships as a Reel.
10. **Trial Reels are a test lane, not a posting lane.** A trial shows only to non-followers and gets
    a few hundred views; don't leave finished reels there. Test the hook/format, read stats after
    24 h, then share the winner with followers or post it as a normal Reel. Needs a public profile and
    either a professional account with ≥200 followers or a personal account with ≥1,000 — check the
    toggle in-app before promising it.
11. **Cadence: 7–12 reels a week** (the creator settles on 10–12) — volume feeds the test loop.

Rules 8–11: @by_suthan `DhhHy90tURJ` (29 Dec 2026), 27.8 s Tamil voice-over on one static card
(471 "DON'T DO THIS" vs 248K "DO THIS"), 507 likes / 26 comments. Evidence for 1–7 is in the channel
audit (`channels/CHANNELS.md`: the distribution gate, 28 Nov).

Write the first line with `ig-reel` (`hookscore.py` ranks candidates, `beats.py` times the script) and the
caption with `ig-caption` (`caption.py` lints it). Those are text heuristics; the hook score that counts
is `hookrate.py` on the rendered file (§6).

## 4. Voice-over (any lane that generates a narrator)

Generated speech is the one part you cannot judge from the timeline. Measure it first, then polish it:

```bash
~/.venvs/japedit/bin/python scripts/vo_qc.py voice.wav --voice   # or the finished MP4
```

PASS = no clipped samples, true peak ≤ −1.0 dBTP, energy above 11 kHz under 1 %. Exits 1 on FAIL.

**Never measure with `-ac 1`.** This ffmpeg remixes a duplicated-mono stereo track to mono with a +3 dB
power gain, so a clean −1.5 dBFS voice reads +1.5 dBFS with thousands of "clipped" samples and you go
chasing a gain bug that does not exist. The script decodes one channel at a time for that reason. Baseline:
`kotoba.daily/reels/18-chikara/narration.wav` measures peak 0.842, true peak −1.5 dBTP, 0 clipped,
0.02 % HF. The kotoba narrators are already clean — if one sounds crackly, it is the voice model or the
mix, not the level.

### Engines, by measured output

| Engine | Native | Use |
|---|---|---|
| edge-tts `en-US-AndrewNeural` | 24 kHz mono mp3 | clearest read per CPU second; best for long scripts |
| Kokoro-82M `am_michael` @ 0.95 | 24 kHz | house voice for one-liners; 82M model, some gravel on sibilance |
| Piper `en_US-ryan-high` | 22.05 kHz | fast offline fallback; **normalises output to peak 1.0** |
| macOS `say` | 22.05 kHz aiff | scratch/temp only; formant buzz, never for a public reel |

No engine here outputs 48 kHz. Resample once to 48 kHz at ingest, never twice, and never pass TTS
through an mp3 intermediate (edge already hands you one — decode it straight to wav).

### Chain that keeps it smooth (verified on a Kokoro line)

```bash
ffmpeg -v error -y -i raw.wav -af "highpass=f=80,deesser=i=0.35:m=0.5:f=0.5,\
loudnorm=I=-16:TP=-1.5:LRA=9,alimiter=limit=0.841:level=false:attack=3:release=60" \
  -ar 48000 -ac 2 voice.wav
```

- High-pass 80 Hz removes rumble that eats headroom; the de-esser only if 6–9 kHz is harsh.
- Loudness then limiting, in that order. A limiter before `loudnorm` re-clips the signal.
- Clamp model output to 0.89 before writing PCM — one Kokoro Japanese line peaked at 1.27, and 16-bit
  clipping is permanent.
- Join lines with 6 ms fades computed from the `ffprobe` duration; never `atrim` a clip at its exact
  duration (mid-sample cut = click).
- Voice over music: voice bus ≈ −16 LUFS, bed 12–14 LU below it, final mix −14 LUFS / TP −1.5.
  A file can pass the peak checks and still be unhearable — if the bed sits closer than ~10 LU under
  the voice, the words get masked on a phone speaker.

### If it still sounds crackly

1. Measure the delivered MP4, not the intermediate: `vo_qc.py OUT.mp4`. If it PASSes, the chain is clean
   and the roughness is the voice model. A/B the same line in another voice to confirm.
2. A/B the same line in two engines before touching EQ (Kokoro → edge-tts is the usual fix).
3. Slow the read first (Kokoro 0.9, edge `rate=-8%`) before adding EQ.
4. Do not "fix" it with a second `loudnorm` or another limiter — that is how the overshoot starts.

## 5. Machine facts (all lanes)

- Interpreter: `~/.venvs/japedit/bin/python` (PIL, numpy, librosa, faster-whisper, playwright, cv2).
  **No pip in it** — install with `uv pip install --python ~/.venvs/japedit/bin/python <pkg>`.
- ffmpeg 8.1.2 here is built **without libass/libfreetype**: no `ass=`, no `subtitles=`, no `drawtext`.
  Draw text in Python/PIL (`ek.text_block`) or in Remotion — never with an ffmpeg text filter.
- Toolkit: `~/editkit/vel.py` (Clip/FX/Reel/music_bed/finish_mix/snap_hits), `ek.py`
  (probe/read/Writer/mux/grade/text_block/Mix/SFX/measure), `fx.py`, fonts, LUTs.
  After editing `vel.py`: `rm -f ~/editkit/__pycache__/vel.cpython-312.pyc`.
- Renders: `nohup nice -n 5 … > work/render.log 2>&1 &`, poll with `sleep 295; tail -1 work/render.log`.
  Render to `work/_render_<tag>.mp4`, then `mv` into place after QC. Log the exact command you ran.
- In shell loops that call the Python scripts, append `< /dev/null` (ffmpeg otherwise eats loop stdin).
- Rotation: top-down/rolling iPhone shots → `Clip(autorotate=False)` for sensor orientation; otherwise
  `crop=`/`cx,cy` to frame the subject before the 9:16 crop.
- **SFX sources** (installed 26 Nov):
  - `~/.venvs/japedit/bin/earshot` — `earshot make "soft whoosh for a logo reveal" -o sfx.wav`.
    922 designs (foley, interface, film hits, drums, ambience) rendered on CPU; base install only, no torch.
    Write `.wav`/`.flac`/`.mp3` — **not `.ogg`** (this ffmpeg has no libvorbis). It says plainly when a
    request is outside the catalogue; `earshot sounds` lists what exists. Do not install `earshot[listen]`
    (torch + models ≈ 2.2 GB).
  - **Openverse API**, no key, no install: `GET https://api.openverse.org/v1/audio/?q=whoosh&license=cc0`
    → 5.2M files, direct `audio` preview mp3 URLs (durations are **milliseconds**). Use `license=cc0`
    or `license_type=commercial`; other licences need attribution.
  - House synthesis stays `ek.whoosh / boom / riser / swell / glint / clang` for beat-locked spots.
- Do not kill the `mcp-video` / `mcp-cut` uv processes.

## 6. QC gate before delivery

1. `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of default=nw=1 OUT.mp4`
   — check dims, fps, frame count ≈ duration × fps, aspect, and that an audio stream exists.
2. **Read frames**: dump 5 stills (hook, 1 s, mid, climax, end card) into a contact sheet and actually
   look at it. Check: text inside frame, not over the face, readable; end card holds ≥1.5 s; no
   near-black or blur-only shot.
3. **Hear the sound**: `scripts/vo_qc.py OUT.mp4` must print PASS (no clipping, TP ≤ −1.0 dBTP).
   It does not tell you whether the voice is buried — for that compare the voice bus and the bed per
   §4, and play the 3 s hook window once on a phone speaker.
4. If the deliverable is a reel: run `~/.venvs/japedit/bin/python channels/hookrate.py VIDEO --whisper-model base`
   (or hand the file to the `@hookrate` agent), read `channels/hookrate/<slug>/report.md`, and apply the
   ordered fixes before calling it done. Report the score as a hook score, never as a views prediction.
5. Re-verify after **any** edit — never reuse an old probe for a re-rendered file.

## 7. Delivery

- One MP4 per reel, music mixed in, unique filename in the project folder (`<project>/<name>.mp4`).
- `<project>/README.md`: what changed, cut plan or command list, song + offset, caption options,
  hashtags, gotchas, and the QC numbers. This is the handoff — write it last, from the real values.
- Caption + packaging: `ig-caption` → `caption.py cap.txt --keywords "…"` (READY exits 0, anything else
  exits 1) → `ig-human/humanize.py` then `detect.py` before showing the copy (§10). House rules (§3) win
  over the generic pack: collab, ≤5 hashtags, short first caption line, one "send this to…" line.
- Archive when the external drive is mounted: copy MP4 + README (+ cover) to
  `/Volumes/loco drive/Instagram reels/NN <project>/` (next free number) with `cp -pX`, then
  `find "/Volumes/loco drive/Instagram reels" -name '._*' -delete`, verify with `shasum -a 1`,
  keep the originals. If it is not mounted, say so in the handoff instead of silently skipping.

## 8. Sub-skill quirks that bite

- `ai-video-editor`: 16:9 only, transcription-driven, and its caption burn needs `"captions": false`
  (boolean) on this ffmpeg — otherwise it fails on the missing `ass=`.
- `video-shotcraft`: npm/Remotion packages are not installed globally; install inside the project only,
  and never render it in parallel with another heavy job.
- `remotion-best-practices` (official Remotion router, v4.0.551, `remotion-dev/skills` @ `2d81424`, 27 Dec 2026):
  one skill dir with nested docs (create, markup, captions, maps, elements, render, studio, license, upgrade).
  Load it before writing or changing Remotion React code. Same npm rule as `video-shotcraft` — packages live
  inside the project, one heavy job at a time. Remotion is free for individuals / teams up to 3.
- `open-edit`: needs the VEED CLI plus credits; it is the only cloud lane — confirm before spending.
- `manim-video`: Docker/Manim install is heavy; check it is present before promising a render.
- `whisper-cut` / `ffmpeg-auto-edit`: inspect-first, cut lists before touching the source.
- `directing-stickman-videos` B10 (illustrated micro-doc, from @oddpocketyt): borrow the **format** only —
  two-tier header, word-coloured caption line, 40–60 s, 5–7 cuts — never the reference's cast, IP or
  soundtrack. Its text layer is `scripts/b10-overlay.py` + PNG composite, not ffmpeg filters.
- Genjustsu-style AI subject replacement is **not installed** (needs Enhancor + Replicate keys) — flag
  it as unavailable rather than faking a local equivalent.
- `rea-video`: ~5.5 min and ~20 MB of output for a 24 s 720p clip, plus 216 MB of models on first run.
  Start it as the one heavy job and read only `VIDEO.md`/`video/`, never `breakdown.json` (§9).
- `ig-*` pack (§10): state is `~/.config/opencode/instagram/` (localized from `~/.claude/instagram/`);
  tools run from the skill folder or by full path. `hookscore.py` exits 1 below 70; `caption.py` exits 1
  unless READY; `detect.py` exits 1 when flagged.
- `code-to-video-cpp` (§11): run `scripts/styles.py` from the skill folder; only `113.mp4` and `503.mp4`
  exist in `library/previews/` (other samples are not packed — `extract` builds them). One preview frame
  at study 503 took ~19 s; a full clip is a heavy job.
- camera / tracking lane (§12): no Blender, DaVinci, After Effects, C4D or Nuke; this ffmpeg has **no
  `vidstabdetect`/`vidstabtransform`** (only `deshake`, `perspective`, `zoompan`, `rotate`, `remap`);
  cv2 5.0.0 has LK/Farneback/SIFT/ORB/`estimateAffinePartial2D`/`findHomography`/`solvePnP` but **no
  CSRT/KCF** (`cv2.legacy` absent); no torch → no Depth Anything / learned depth, so 2.5D layers come
  from masks. `scripts/camkit.py` is the offline kit; `@remotion/three` is npm-per-project like the
  rest of Remotion.

## 9. rea-video — break down a reference video

Use when the user sends a reference video/account and asks how it was made, whether it is AI, what gear or
cuts were used, or how to remake it. It measures and reports **per shot**: live footage / AI video / 3D /
2D animation / stop motion / code render / screen capture / still-with-motion, plus camera, lighting, grade,
captions with timings (SRT + ASS), cut and beat timing, and stem-separated audio with BPM and SFX.

- CLI: `~/.venvs/rea/bin/rea-video`. Python **3.12** venv (3.14 here has no `onnxruntime` wheel), installed
  with the `[ocr]` extra. Source copy: `~/src/rea-video-main` (tarball — `git clone` fails on this network).
  Update by re-downloading the tarball and `pip install ".[ocr]"` again.
- Working commands:
  ```bash
  ~/.venvs/rea/bin/rea-video decompose REF.mp4 -o work/rea/ref --lang en
  ~/.venvs/rea/bin/rea-video summary work/rea/ref/breakdown.json
  ```
  Add `--ocr-lang en` (or `ja`/`ko`) when the burned captions are one clean language; the default is
  Chinese+English. Reports default to English already (`prefs lang en`).
- Read the output in layers: `VIDEO.md` (card + map) → `video/timeline.md` (one line per shot) →
  `video/shots/NN.md` and its `shots/shot_NNN.jpg` for one shot. Skip `breakdown.json` (hundreds of k
  tokens) and `report.md` (written for the user; `report.html` is the pretty one). `videomd check out/ref`
  validates the package.
- **This machine has no VLM configured and the session model is text-only.** Do the visual pass yourself:
  `rea-video review out/ref` writes `review_tasks.json` (images + tool labels) and an answer template.
  Look at the frames first — directly or via `opencode run -m opencode/nemotron-3.5-super-vl-free -f frame.jpg`
  cross-checked against pixel measurements — then fill `label_probs`/`evidence` and run
  `rea-video apply-review out/ref --by <name>`. Leave `{}` for shots you did not see and call them "to
  confirm"; never relabel a shot you did not look at.
- Platform downloads (any Instagram reel) are recompressed: tools-only confidence drops (their re-encoded
  set scores 88.6 %), so the frame review is mandatory there, not optional.
- Captions land in `packaging/subtitles.srt` (+ `overlays.ass`). **This ffmpeg has no libass** — feed the SRT
  to the PIL burn in the house lane, never `subtitles=`/`ass=`. Stems are `stems/vocals.wav`,
  `stems/music.wav` — reuse them for a mix or a hook re-cut, not as shipped audio.
- The report is a **plan, not a licence**: never reuse the reference's footage, music, cast or likeness.
  For a new story, hand the format findings to `directing-stickman-videos` (B10 for the illustrated
  micro-doc shape) or the house lane.

## 10. Instagram agent pack — writing, packaging, post-mortem

Thirteen `ig-*` skills (`~/.agents/skills/ig-*`, from `Jakeschincariol/instagram-agent-skill`, MIT). They
write, plan and audit the post; they do not edit or render video. The measured hook check on a finished
file is still `hookrate.py` / `@hookrate` (§6).

- State lives in `~/.config/opencode/instagram/` (paths localized from upstream `~/.claude/instagram/`):
  `voice.md` (the user's voice profile, seeded blank from `opencode-setup/templates/voice.md` — ask for
  three of their own reels and fill it in before writing), `swipe.md` (written by `ig-viral`), `plan.md`
  (written by `ig-plan`), `log.md` (appended by `ig-reel` / `ig-comment`).
- The pack is generic; house rules in §3 still apply on top: collab from posting, frame-0 text or face,
  12–25 s memes, ≤5 hashtags, gate-loop design, 24 h stats.

| Skill | Use it for | Tool |
|---|---|---|
| `ig-reel` | idea → 26 hook formulas, spoken script, on-screen text, timed beat sheet | `hookscore.py`, `beats.py` |
| `ig-viral` | what's working in the niche, ranked by multiple over the account's own median → swipe file | `swipe.py` |
| `ig-caption` | first line under the 125-char cut, body, hashtags, single ask, search terms | `caption.py` |
| `ig-carousel` | cover + slide-by-slide copy + 1080×1350 files | — |
| `ig-story` | daily story sequence, sticker jobs, DM funnel | — |
| `ig-profile` | profile scored /100 on a 12-part rubric, rewritten fix-first | `rubric.json` |
| `ig-plan` | the week: what to post, which format, when, who to engage | writes `plan.md` |
| `ig-human` | strip em dashes / slop / invisible chars, score the AI fingerprint | `humanize.py`, `detect.py`, `slop.json` |
| `ig-comment`, `ig-reply`, `ig-dm` | comments on others' posts; replies under your own; outreach DMs | — |
| `ig-repurpose` | one long asset → a week of reels and carousels | — |
| `ig-audit` | post-mortem on pasted insights/posts, ranked by outlier multiple | — |

Tools (stdlib only; run from the skill folder or by full path):

```bash
python3 ~/.config/opencode/skills/ig-reel/hookscore.py hooks.txt     # or --hook "one line"
python3 ~/.config/opencode/skills/ig-reel/beats.py script.txt --target 30
python3 ~/.config/opencode/skills/ig-caption/caption.py cap.txt --keywords "a,b"
python3 ~/.config/opencode/skills/ig-human/humanize.py draft.txt --report
python3 ~/.config/opencode/skills/ig-human/detect.py draft.txt
python3 ~/.config/opencode/skills/ig-viral/swipe.py captured.tsv --out ~/.config/opencode/instagram/swipe.md
```

- `hookscore.py` exits 0 only when the best hook scores ≥70 (STRONG; also needs min property ≥55 and no
  dealbreaker flag). It is a **heuristic, not a view predictor**: upstream measured AUC 0.83 separating
  written-to-be-bad hooks from real ones but only 0.56 for one creator's hits vs misses. Use it to catch
  greetings, preambles, vague lines and slow lines; never report its score as expected views.
- `caption.py` verdicts: READY (exit 0), REVIEW (WARNs: first line over ~125 chars, link in caption, no
  or several asks, filler tags, a tag inside the visible window, emoji density, a missing search term),
  FIX (exit 1 — over 2200 chars, blank first line or one opening on #/@, >5 hashtags, none of the
  `--keywords` present). `detect.py` exits 1 when flagged.
- `humanize.py` then `detect.py` before showing any caption, script, comment, reply or DM — our own copy
  included.
- `ig-viral` is read-only browsing by the user: it says do not scrape and never log in. Captured TSV
  header: `account  followers  median  views  hook` (`median` is the better baseline; leave it out and
  `followers` is used). `swipe.py --out` was fixed locally to accept a bare filename.
- Every `ig-*` output ends at a gate: nothing in the pack publishes anything — ask the user.

## 11. code-to-video-cpp — C++ 3D style films

`code-to-video-cpp` (`~/.agents/skills/code-to-video-cpp`, from `petergpt/cpp-3d-styles` @ `21d98c1`, MIT)
ships the full 52 MB `library/`: `index.sqlite` (630 recipes), `recipes/`, `source/` (255 C++ builds),
`second/` (16 second-subject builds), stills for all 630, preview MP4s only for 113 and 503, plus
`references/` (atlas, filmmaking, rendering, motion, sound, direction, performance, photography,
printing, screening). Run everything **from the skill folder** so `scripts/styles.py` finds `library/`:

```bash
cd ~/.config/opencode/skills/code-to-video-cpp
python3 scripts/styles.py find "wet streets at night"   # or --simple / --classics / --school / facets
python3 scripts/styles.py show 503                      # --full for example + transfer + control
python3 scripts/styles.py code 503                      # entry points to keep or change
python3 scripts/styles.py extract 503 ./study           # + --new-subject for the 16 second scenes
python3 scripts/styles.py sample 503 ./ref.mp4          # only 113.mp4 and 503.mp4 exist locally
cd ./study && bash run.sh --preview 52                  # one PNG frame (study 503: ~19 s)
bash run.sh                                             # full clip
```

- Toolchain: `clang++` (C++20) + `ffmpeg` / `ffprobe` — both present here. A full clip is a heavy job:
  one at a time, `nohup nice -n 5 … > work/render.log 2>&1 &`, then §6 QC.
- Studies 1–500 share source in groups of four (study codes like `67a`) and support `bash run.sh
  --control`, `--frames 120 --output first.mp4`, `--solo shot.cpp`; later studies are self-contained.
  `run.sh --preview N` writes into the study's `src/.../scratch/` (503 frame 52 → `src/126/scratch/c-052.png`).
- Follow `references/atlas.md` (adapt a style: pick two visible properties, keep the behaviour, change
  subject, blocking and camera) and `references/filmmaking.md` (direction → prove the hardest beat in
  motion → edit, sound, print). Its final step wants an independent reviewer (GPT-6.3-Astra + Video
  Tool) — not available on this machine: do the §6 visual QC yourself and state the review was not run.
- `rea-video` (§9) reports "code render" shots; this is the skill that produces one. Keep the technique,
  never the reference's cast or IP.

## 12. 3D camera moves, motion tracking, keyframes

No Blender / DaVinci / After Effects / C4D / Nuke here, and this ffmpeg has **no
`vidstabdetect`/`vidstabtransform`** (only `deshake`, `perspective`, `zoompan`, `rotate`, `remap`).
Offline kit: `scripts/camkit.py` (numpy + cv2 5.0.0 + scipy, japedit venv) for keyframes, 2.5D camera
warps and planar tracking; `code-to-video-cpp` §11 for real 3D geometry; Remotion/Three for React 3D.

| Need | Do this |
|---|---|
| Keyframe a scalar or tuple (scale, x, y, rot, fov) | `ck.kf(t, [(t0, v0), (t1, v1), …], ease)` — sorted keys, holds at both ends, same ease per segment. Easings match `ek.ease_*` (`ease_io`, `ease_out`, `ease_in`, `ease_out_back`) plus `ease_linear`; `t = frame / fps`. |
| 2.5D camera move on a still / page / distant background | `ck.rot_h(yaw, pitch, roll, zoom, w, h, f)` → 3×3 pure-rotation homography, or `ck.cam_warp(img, yaw=…, pitch=…, roll=…, zoom=…)`. Verified signs: `+yaw` pans camera left (content slides right), `+pitch` tilts down (content up), `+roll` turns content clockwise, `zoom>1` pushes in about centre; `f` defaults to width (≈53° HFOV). |
| Attach text / logo / UI to a moving plane (screen, floor, wall, page) | `tr = ck.RefTracker(gray_ref, kind="sift")` built once on the reference frame; `H = tr.track(gray_cur)` → `ck.overlay_warp(frame, overlay_rgba, H)`. `kind="lk"` when only translation/rotation/scale move (faster, sub-pixel). |
| Stabilise a shaky clip | same `RefTracker(kind="lk")` per frame → smooth the trajectory with `scipy.signal.savgol_filter(traj, 9, 2)` → warp each frame by the inverse of the smoothed path. |
| Parallax from a single photo (no depth model here) | cut 2–3 layers with masks (or from a page layout), drive each by `drive × factor`: far 0.35× + blur 5 px + desat 0.7 + haze, mid 0.7× sharp (the reading layer), near 1.4× + blur 7 px, plus a 0× type layer; ≤4 layers, ≥2× between layers, give the drive an end point (shotcraft `depth-layer-moves`). |
| Real 3D scene / code-rendered film | `code-to-video-cpp` §11: `struct Camera { look(p, aim, fov, roll); focal = 0.5·w/tan(fov/2) }` in `library/source/*/studio.h`; 630 recipes. |
| 3D React / Three.js in Remotion | `remotion-best-practices` → `remotion-markup/3d.md` + `timing.md`: `@remotion/three` `<ThreeCanvas width height>`, R3F `useThree(s => s.camera)` + `camera.position.set(…)` + `camera.lookAt(…)`; drive with `interpolate(frame, [0, 1.5*fps], [0, 1], {easing: Easing.bezier(0.62, 0, 0.16, 1), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})`. npm packages per project — one heavy job. |
| Ready-made 3D / camera shot cards | `video-shotcraft/references/shots/camera/` (10 cards: `crash-zoom-punch`, `depth-layer-moves`, `basic-3d-scene` = camera at pose⁻¹, `space-camera-moves`, `overhead-camera-moves`, `terminal-3d`, …); needs its npm packages per project. |

### Keyframe timing (30 fps starting values)

| Move | Frames | Ease |
|---|---|---|
| Title / headline in | 12–18 | steep ease-out |
| Lower third / label in | 9–12 | ease-out |
| Exit | 6–9 | ease-in (leave faster than you arrive) |
| Emphasis pop | 10–14 | `ease_out_back` (~110 %, settle) |
| Camera-style move on text | 20–40 | steep ease-in-out, same curve every move |
| Anticipation before a big move | 3–6 back | ease-in-out |
| Stagger between elements | 2–4 offset | same ease for all (lockstep reads mechanical) |
| Hold before exit | ≥1 s (read time × 2) | — |
| Word-by-word type | 6–10 per word | ease-out, lands on the spoken word |

One ease per move (arrive ease-out, leave ease-in, camera travel ease-in-out), overshoot one hero element
only, hold on the last key. Remotion `Easing.spring` for organic pops; clamp both ends of `interpolate`.

### Tracking — measured on synthetic clips (cv2 5.0.0, 960×720 / 1280×720)

- Track against the **reference frame**, not frame-to-frame. LK similarity (`kind="lk"`,
  Good-Features + forward-backward < 0.5 px + RANSAC): 30-frame pan+zoom → 0.01–0.02 px error, scale
  exact. SIFT homography (`kind="sift"`): handheld page (14° yaw, 7° pitch, 1° roll, +5 % zoom over 30 f)
  → ≤0.4 px corner error, 200–420 inliers. Detailed text/edges track far better than soft blobs.
- Accuracy falls with inliers (≈100 → ~2 px at 24°; ≈70 → ~6 px at 32°). Re-anchor every ~8 frames on
  big moves (new `RefTracker` on the current frame, `H = H_step @ H_acc`). `track()` returns `None`
  below 12 inliers (and, for SIFT, when inliers < 0.35 of ratio-test matches) — treat as lost:
  re-anchor, and still eyeball 2–3 composited frames.
- `overlay_warp` alpha-composites an RGBA layer authored in reference pixels; tested glue error 0.14 px.
- Not available: CSRT/KCF trackers (`cv2.legacy` absent); torch → no learned depth/segmentation
  (Depth Anything 3 needs torch + GPU — skipped); `planar-track` (Dec 2026, MIT, numpy+cv2) not
  installed — camkit covers the same ground (FB check, RANSAC homography, guards).

```python
import sys; sys.path.insert(0, "/Users/tarakesh/.agents/skills/video-edit/scripts")
import camkit as ck
# 2.5D push + pan on a still, 30 fps
u = f / 30
frame = ck.cam_warp(still, yaw=ck.kf(u, [(0, -4), (1.5, 0)]),
                    zoom=ck.kf(u, [(0, 1.0), (0.6, 1.10), (1.5, 1.18)], ck.ease_out))
# track a screen/floor and glue a label onto it
tr = ck.RefTracker(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), kind="sift")
H = tr.track(cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY))
if H is not None:
    cur = ck.overlay_warp(cur, label_rgba, H)   # label_rgba authored in ref pixels
```

Camera vocabulary (reels): push-in / pull-out, orbit/arc, truck, crane, tilt reveal, crash zoom
(6–11 f ease-in, then rebound or hit-shake — shotcraft `crash-zoom-punch`). Beat-locked accents stay
`vel.FX` punches/shakes/flashes; handheld wobble `ek.shake(t, amp, freq, seed)`.

Researched 29 Dec 2026: planar-track (github.com/Cray5TP/planar-track), Depth Anything 3 (ByteDance,
Nov 2025), ShortsBlink Three.js-in-Remotion camera rig (Dec 2026), claude-cuts easing-and-timing
recipes (30 fps table), plus local shotcraft / remotion / code-to-video-cpp docs.

