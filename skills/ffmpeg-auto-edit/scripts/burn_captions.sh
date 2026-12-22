#!/usr/bin/env bash
# burn_captions.sh - burn SRT into video with a readable default style.
# Usage: burn_captions.sh INPUT.mp4 subs.srt OUTPUT.mp4
set -euo pipefail
IN="$1"; SRT="$2"; OUT="$3"
STYLE="FontName=Helvetica,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=36,Alignment=2"
ffmpeg -y -hide_banner -i "$IN" -vf "subtitles=${SRT}:force_style='${STYLE}'" -c:v libx264 -preset medium -crf 19 -c:a copy "$OUT"
echo "wrote $OUT"
