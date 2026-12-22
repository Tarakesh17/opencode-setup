---
name: whisper-cut
description: Free transcript-driven auto-edit - Whisper transcription with word timings plus ffmpeg silencedetect to build cut lists, remove filler, and render via ffmpeg or Remotion. Use when user asks for auto-cut silence, remove filler words, cut dead air, transcript-based edits, or caption-synced renders.
---

# Whisper-Cut (free, local-first)

Pipeline: Whisper transcribe (word timings) -> ffmpeg silencedetect ->
agent assembles cut list -> ffmpeg or Remotion renders. Originals untouched.

## Transcribers (pick one installed, all free local)

```bash
# Apple Silicon (recommended, fast, no torch hassle):
pipx install mlx-whisper
mlx-whisper INPUT.mp4 --word-timestamps True --write-srt --output-dir .

# Cross-platform OpenAI Whisper:
pip install openai-whisper
whisper INPUT.mp4 --model small --word_timestamps True --output_format srt --output_dir .

# Faster-Whisper (CPU int8):
pip install faster-whisper
```

If no transcriber is installed, fall back to silence-only cuts with
`ffmpeg-auto-edit` and say so explicitly.

## Cut-list script (works today, degrades gracefully)

```bash
python3 scripts/transcribe_cutlist.py INPUT.mp4 --out cutlist.json
```

- With `subs.srt` (word-timed) present: removes `um/uh/like/you know` filler
  hits + `silence > 0.6s`, keeps 0.15s padding, writes EDL + cleaned SRT.
- Without SRT: silence-only mode from `ffmpeg silencedetect`.

## Render

```bash
# Simple: ffmpeg concat of kept ranges (see cutlist.json -> segments)
ffmpeg -y -f concat -safe 0 -i kept.txt -c copy EDIT.mp4
# Captions: hand EDIT.mp4 + cleaned.srt to ffmpeg-auto-edit burn_captions.sh
# Motion graphics: hand cutlist.json + cleaned.srt to Remotion/OpenEdit render
```

## Rules
- Per-word timings required for caption-synced renders. Refuse to guess timings.
- Show transcript + cut ranges before rendering. Keep `cutlist.json`, `kept.txt`.
- Never delete raws. Output `*_edit.mp4`.
