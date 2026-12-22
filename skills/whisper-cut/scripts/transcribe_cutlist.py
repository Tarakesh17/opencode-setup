#!/usr/bin/env python3
"""transcribe_cutlist.py - free local cut-list builder.
Uses cleaned.srt/subs.srt if present (filler removal), else ffmpeg silencedetect only.
No hard dependency on whisper: if no SRT found, prints install hints and does silence-only.
Usage: python3 transcribe_cutlist.py INPUT.mp4 --out cutlist.json [--srt subs.srt]
"""
import argparse, json, os, re, subprocess, sys

FILLERS = {"um","uh","erm","like","you","know","basically","actually","literally"}

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def probe_duration(path):
    _, out = run(["ffprobe","-v","error","-show_entries","format=duration",
                  "-of","default=nw=1:nk=1",path])
    try: return float(out.strip().split()[0])
    except Exception: return 0.0

def silence_ranges(path, noise="-32dB", mind="0.5"):
    _, out = run(["ffmpeg","-hide_banner","-i",path,
                  "-af",f"silencedetect=noise={noise}:d={mind}",
                  "-vn","-sn","-dn","-f","null","-"])
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", out)]
    return list(zip(starts, ends))

def parse_srt(path):
    items = []
    if not path or not os.path.exists(path): return items
    chunks = open(path, encoding="utf-8", errors="ignore").read().strip().split("\n\n")
    for c in chunks:
        lines = c.splitlines()
        if len(lines) < 2: continue
        m = re.search(r"(\d+):(\d+):([\d.,]+)\s*-->\s*(\d+):(\d+):([\d.,]+)", lines[1])
        if not m: continue
        def ts(h,mi,s):
            return int(h)*3600+int(mi)+float(s.replace(",","."))
        a, b = ts(m.group(1),m.group(2),m.group(3)), ts(m.group(4),m.group(5),m.group(6))
        items.append((a, b, " ".join(lines[2:])))
    return items

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="cutlist.json")
    ap.add_argument("--srt", default=None)
    ap.add_argument("--noise", default="-32dB")
    ap.add_argument("--mind", default="0.5")
    a = ap.parse_args()
    dur = probe_duration(a.input)
    srt = a.srt
    if not srt:
        for cand in ["cleaned.srt","subs.srt","subtitles.srt",
                     os.path.splitext(a.input)[0]+".srt"]:
            if os.path.exists(cand):
                srt = cand; break
    sil = silence_ranges(a.input, a.noise, a.mind)
    words = parse_srt(srt)
    # kept = full duration minus long silences
    kept, prev = [], 0.0
    for s,e in sil:
        if e - s >= 0.6 and s - prev >= 0.25:
            kept.append([round(prev,3), round(s,3)])
        prev = max(prev, e)
    if dur - prev >= 0.25: kept.append([round(prev,3), round(dur,3)])
    filler_hits = []
    for s,e,t in words:
        toks = [w.strip(".,!?").lower() for w in t.split()]
        if any(w in FILLERS for w in toks):
            filler_hits.append({"start":s,"end":e,"text":t})
    out = {"input":a.input,"duration":dur,"mode":"srt+filler+silence" if words else "silence-only",
           "srt":srt,"silences":[{"start":s,"end":e} for s,e in sil],
           "filler_hits":filler_hits,"kept_segments":kept,
           "note":"Install a local transcriber for word timings: pipx install mlx-whisper (Apple Silicon) or pip install openai-whisper / faster-whisper." if not words else "ok"}
    open(a.out,"w").write(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2)[:2000])

if __name__ == "__main__":
    main()
