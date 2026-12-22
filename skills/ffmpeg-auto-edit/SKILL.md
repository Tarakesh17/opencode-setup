---
name: ffmpeg-auto-edit
description: Local free FFmpeg auto-editing for raw recordings - cut silence, pick best takes, concat, burn captions. Use when user asks to trim silence, remove dead air, join takes, extract audio, resize video, or burn SRT subtitles without paid tools.
---

# FFmpeg Auto-Edit (100% local, free)

Host already has ffmpeg 8.x. No API keys, no uploads.

## Quick recipes

### 1. Detect silence (inspect first, never destructive)
```bash
ffmpeg -hide_banner -i INPUT.mp4 -af silencedetect=noise=-30dB:d=0.5 -vn -sn -dn -f null - 2>&1 | grep silencedetect
```
Tune: speech `-30dB`, quiet room `-40dB`, `d=0.5` min 0.5s.

### 2. Cut silence (re-encode, safe working copy)
```bash
bash scripts/cut_silence.sh INPUT.mp4 OUTPUT.mp4 -30dB 0.5
```
Keeps a `*_cutlist.txt` with kept segments for review. Original untouched.

### 3. Concat best takes (same codec/resolution)
```bash
printf "file 'take1.mp4'\nfile 'take3.mp4'\n" > takes.txt
ffmpeg -y -f concat -safe 0 -i takes.txt -c copy EDIT.mp4
```

### 4. Burn SRT captions (libass)
```bash
bash scripts/burn_captions.sh EDIT.mp4 subs.srt FINAL.mp4
```

### 5. Extract audio / get info / resize
```bash
ffmpeg -y -i INPUT.mp4 -vn -c:a libmp3lame -q:a 2 audio.mp3
ffmpeg -y -i INPUT.mp4 -vf scale=1280:720 -c:a copy OUT_720p.mp4
ffprobe -v error -show_entries stream=width,height,codec_name,duration -of default=nw=1 INPUT.mp4
```

## Rules
- Never overwrite the raw file. Write `*_edit.mp4`, keep cutlists.
- Run silence-detect first and show ranges before cutting.
- Captions need a real `.srt` — never fake timings.
- Verify with `ffprobe` duration + one extracted frame before handoff.
