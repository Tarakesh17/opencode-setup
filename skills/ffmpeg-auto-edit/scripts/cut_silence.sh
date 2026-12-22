#!/usr/bin/env bash
# cut_silence.sh - silence-based trim using ffmpeg silencedetect + segment select.
# Usage: cut_silence.sh INPUT OUTPUT [NOISE=-30dB] [MIN_D=0.5]
set -euo pipefail
IN="$1"; OUT="${2:?missing output}"
NOISE="${3:--30dB}"; MIND="${4:-0.5}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
ffmpeg -hide_banner -i "$IN" -af "silencedetect=noise=${NOISE}:d=${MIND}" -vn -sn -dn -f null - 2> "$TMP/detect.log" || true
python3 - "$TMP/detect.log" "$TMP/cuts.txt" <<'PY'
import re,sys
log, out = sys.argv[1], sys.argv[2]
starts, ends = [], []
for line in open(log, errors="ignore"):
    m1 = re.search(r"silence_start:\s*([\d.]+)", line)
    m2 = re.search(r"silence_end:\s*([\d.]+)", line)
    if m1: starts.append(float(m1.group(1)))
    if m2: ends.append(float(m2.group(1)))
dur = ends[-1] if ends else None
# keep ranges = inverse of silence; write ffmpeg select expressions via segment list
segs, prev = [], 0.0
for s,e in zip(starts, ends):
    if s - prev >= 0.2: segs.append((prev, s))
    prev = e
cut = open(out,"w")
for a,b in segs:
    cut.write(f"{a:.3f} {b:.3f}\n")
print(f"silences={len(starts)} kept={len(segs)}")
PY
# Build select filter from kept segments
FILTER="$(python3 - "$TMP/cuts.txt" <<'PY'
import sys
segs=[tuple(map(float,l.split())) for l in open(sys.argv[1]) if l.strip()]
expr="+".join(f"between(t,{a},{b})" for a,b in segs) or "between(t,0,999999)"
print(f"select='{expr}',setpts=N/FRAME_RATE/TB")
PY
)"
# Also cut audio the same way
AFILTER="$(python3 - "$TMP/cuts.txt" <<'PY'
import sys
segs=[tuple(map(float,l.split())) for l in open(sys.argv[1]) if l.strip()]
expr="+".join(f"between(t,{a},{b})" for a,b in segs) or "between(t,0,999999)"
print(f"aselect='{expr}',asetpts=N/SR/TB")
PY
)"
cp "$TMP/cuts.txt" "${OUT%.*}_cutlist.txt"
ffmpeg -y -hide_banner -i "$IN" -vf "$FILTER" -af "$AFILTER" -c:v libx264 -preset medium -crf 19 -c:a aac "$OUT"
echo "wrote $OUT + ${OUT%.*}_cutlist.txt"
