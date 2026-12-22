#!/usr/bin/env python3
"""Measure a voice track or finished mix for the delivery gate.

    ~/.venvs/japedit/bin/python scripts/vo_qc.py VOICE.wav [--voice] [--json]

Why this exists: the obvious check is a lie. `ffmpeg -i in.wav -ac 1 -f f32le -`
sums a duplicated-mono stereo file back into mono, so a clean track at -1.5 dBFS
measures +1.5 dBFS with thousands of "clipped" samples. Channel sums also change
the true peak. So every measurement here is per channel, never a downmix.

Passes on a voice bus: no clipped samples, true peak <= -1.0 dBTP.
Voice level is reported, not enforced; --voice checks the -16 LUFS house target.
"""

import argparse
import json
import re
import subprocess
import sys

import numpy as np

FF = "ffmpeg"
FP = "ffprobe"


def stream_info(path):
    out = subprocess.run(
        [FP, "-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=channels,sample_rate,codec_name", "-of", "json", path],
        capture_output=True, text=True)
    if out.returncode != 0 or not out.stdout.strip():
        sys.exit(f"vo_qc: no audio stream in {path}")
    s = json.loads(out.stdout)["streams"][0]
    return int(s.get("channels", 1)), int(s.get("sample_rate", 48000)), s.get("codec_name", "?")


def decode_channel(path, ch):
    """Decode one channel as float32 at its native rate. Never -ac 1."""
    raw = subprocess.run(
        [FF, "-v", "error", "-i", path, "-af", f"pan=mono|c0=c{ch}",
         "-f", "f32le", "-"],
        capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def loudness(path):
    r = subprocess.run(
        [FF, "-hide_banner", "-nostats", "-i", path, "-af",
         "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    lra = re.search(r"LRA:\s+(-?[\d.]+) LU", tail)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+) dBFS", tail)
    sp = re.search(r"Sample peak:\s+Peak:\s+(-?[\d.]+) dBFS", tail)
    return {
        "I": float(i.group(1)) if i else None,
        "LRA": float(lra.group(1)) if lra else None,
        "TP": float(tp.group(1)) if tp else None,
        "sample_peak_db": float(sp.group(1)) if sp else None,
    }


def band_share(x, sr, lo=11000.0):
    if x.size < sr // 2:
        return 0.0
    sp = np.abs(np.fft.rfft(x * np.hanning(x.size))) ** 2
    f = np.fft.rfftfreq(x.size, 1.0 / sr)
    tot = float(sp.sum()) + 1e-30
    return float(sp[f > lo].sum()) / tot * 100.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--voice", action="store_true",
                    help="enforce the -16 LUFS voice-bus target (-17.5..-14.5)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    ch_n, sr, codec = stream_info(a.path)
    chans = []
    for c in range(ch_n):
        x = decode_channel(a.path, c)
        clipped = int((np.abs(x) >= 0.999).sum())
        chans.append({
            "channel": c,
            "peak": round(float(np.abs(x).max()), 4),
            "peak_dbfs": round(float(20 * np.log10(max(np.abs(x).max(), 1e-9))), 2),
            "clipped_samples": clipped,
            "hf_share_pct": round(band_share(x, sr), 3),
        })

    l = loudness(a.path)
    fails, warns = [], []
    for c in chans:
        if c["clipped_samples"]:
            fails.append(f"channel {c['channel']}: {c['clipped_samples']} clipped samples "
                         f"(peak {c['peak']:.3f}) -> lower the gain before encoding")
        if c["hf_share_pct"] > 1.0:
            warns.append(f"channel {c['channel']}: {c['hf_share_pct']:.2f}% energy above 11 kHz -> "
                         f"resample or clipping damage")
    if l["TP"] is not None and l["TP"] > -1.0:
        fails.append(f"true peak {l['TP']:.1f} dBTP (target <= -1.0)")
    if a.voice and l["I"] is not None and not (-17.5 <= l["I"] <= -14.5):
        warns.append(f"voice bus at {l['I']:.1f} LUFS (house target -16)")

    out = {
        "file": a.path, "codec": codec, "sample_rate": sr, "channels": ch_n,
        "loudness": l, "per_channel": chans,
        "status": "FAIL" if fails else ("WARN" if warns else "PASS"),
        "problems": fails + warns,
    }
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{a.path}\n  {codec} {sr} Hz {ch_n} ch  "
              f"I={l['I']} LUFS  LRA={l['LRA']}  true peak={l['TP']} dBTP")
        for c in chans:
            print(f"  ch{c['channel']}: peak={c['peak']:.3f} ({c['peak_dbfs']:+.1f} dBFS) "
                  f"clipped={c['clipped_samples']} hf>11k={c['hf_share_pct']:.2f}%")
        print(f"  {out['status']}" + ("" if not out["problems"] else " - " + "; ".join(out["problems"])))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
