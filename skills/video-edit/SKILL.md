---
name: video-edit
description: Single entry point for ANY video edit. Cut, trim, assemble, silence/filler removal, vertical reel/short, talking-head edit, captions, music mix, motion graphics, explainer, a hook check, or a shot-by-shot breakdown of a reference video (filmed vs AI vs code, captions, cuts, audio, remake plan). Use whenever the user asks to edit, cut, trim, fix, assemble or finish a video, make a reel/short from clips, asks which editor to use, or shares a reference video/account and asks how it was made or how to remake it. Routes to the right specialist skill and runs the edit.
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
| Explainer, math/algorithm/data animation, 3Blue1Brown style | `manim-video` | `skill: manim-video` |
| No footage at all, prompt-to-video, cloud render + stylised captions | `open-edit` (needs VEED CLI/credits) | `skill: open-edit` |
| New stickman / faceless explainer / illustrated micro-doc from a topic or script (not an edit of existing footage) | `directing-stickman-videos` (B10 for the narrated illustrated format) | `skill: directing-stickman-videos` |
| "Rate / improve the hook", "will this stop the scroll" | `reel-hook-rate` | `skill: reel-hook-rate`, or the `@hookrate` agent |
| "How was this video made / is it AI / remake this", or a reference account to study | `rea-video` (§9) | `~/.venvs/rea/bin/rea-video` |
| Reel ends up finished and public-facing | QC gate (§6) | `@hookrate` agent last |

Not video: `pptx`, `graphify`, `headroom`, `ponytail` — skip them for video work.

Ties: a **vertical** talking-head clip goes `ai-video-editor` only if it is 16:9 and transcription-driven;
otherwise cut in `whisper-cut`, then finish in the house reel lane. A reel built from **new** generated
visuals is `open-edit`/`manim-video`; a reel from **your own footage** is the house lane. A reference video
you want to **understand** goes `rea-video`; the same footage you want to **finish** goes the house lane.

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

### Reel hook rules (evidence-backed, apply to every reel)

1. Ship as a **collab** with ≥1 member account from the moment of posting — never solo.
2. Hook = text or a face in frame 1. Never a still, windshield, black frame, or logo alone.
3. One consistent title template per account, always in the same place.
4. Vertical, 12–25 s for meme reels; vlogs ~1 s per shot with subtitles, not voice-over.
5. Cover readable at tile size; ≤5 hashtags; short first caption line; follow-CTA in caption + end card.
6. **Design for the distribution gate.** Instagram tests a reel on ~10% of followers: pass = rewatch
   ≥2x, shares 1–5% of viewers, 3 s hold. Build the loop (last frame flows into frame 0), put the
   payoff at ~70–80% so a rewatch is cheap, and add one "send this to…" line (caption + end card).
7. Read stats at **24 h**: 3 s hold, shares, saves. Likes are not the score.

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
- Archive when the external drive is mounted: copy MP4 + README (+ cover) to
  `/Volumes/loco drive/Instagram reels/NN <project>/` (next free number) with `cp -pX`, then
  `find "/Volumes/loco drive/Instagram reels" -name '._*' -delete`, verify with `shasum -a 1`,
  keep the originals. If it is not mounted, say so in the handoff instead of silently skipping.

## 8. Sub-skill quirks that bite

- `ai-video-editor`: 16:9 only, transcription-driven, and its caption burn needs `"captions": false`
  (boolean) on this ffmpeg — otherwise it fails on the missing `ass=`.
- `video-shotcraft`: npm/Remotion packages are not installed globally; install inside the project only,
  and never render it in parallel with another heavy job.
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

