#!/usr/bin/env python3
"""Draw the profile's graphical layer as self-contained SVG — no third-party render origins.

    python3 profile_assets.py --config assets/profile.json --out assets
    python3 profile_assets.py --config assets/profile.json --out assets --check

Writes `<out>/hero.svg` (name, role, chip motif) and `<out>/system.svg` (a stacked
sense -> decide -> prove diagram). Both carry their own dark surface, so one file renders the same
in GitHub's light and dark themes and no `<picture>` swap is needed. Deterministic: the only inputs
are the config file, so a regenerated asset is byte-identical and `--check` is a real staleness test.

Two rules the layout must keep:

* **Text-only SVG.** No `<foreignObject>`, no `<image>`, no `@font-face`. GitHub proxies the file
  through camo, which strips scripts and never loads an external font, so text has to resolve from
  the viewer's own stack.
* **Mobile-legible type.** A 1280 px canvas lands in a ~358 px phone column, a 0.28 scale, so a
  30 px line becomes an 8 px smear. Keep the widest canvas at 1024 (0.35 scale) and never set type
  below 30 px there; the diagram is narrower still so its smaller type survives.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "Inter, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', 'JetBrains Mono', Consolas, Menlo, monospace"

INK = "#e6edf3"
MUTED = "#94a3b8"
PANEL = "#0f172a"
STROKE = "#1e293b"

DEFAULT_PANELS = [
    {"title": "SENSE", "line": "ADXL345, HC-SR04, MPU6050 at 300 Hz"},
    {"title": "DECIDE", "line": "128-sample windows, inference on the ESP32"},
    {"title": "PROVE", "line": "dataset, confusion matrix, reproducible scripts"},
]


def hero(cfg: dict) -> str:
    """Name and role only. Every sentence belongs in README text, where it stays selectable and
    wraps at phone width; anything this image says at 8 px is noise."""
    name = escape(cfg["name"])
    role = escape(cfg["role"])
    accent = escape(cfg.get("accent", "#38bdf8"))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="220" viewBox="0 0 1024 220" role="img" aria-label="{name} — {role}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1220"/>
      <stop offset="1" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#16233a" stroke-width="1"/>
    </pattern>
  </defs>

  <rect width="1024" height="220" fill="url(#bg)"/>
  <rect width="1024" height="220" fill="url(#grid)" opacity="0.55"/>
  <rect x="0" y="216" width="1024" height="4" fill="url(#rule)"/>

  <text x="56" y="112" font-family="{SANS}" font-size="76" font-weight="700" fill="{INK}">{name}</text>
  <text x="56" y="166" font-family="{SANS}" font-size="34" fill="{MUTED}">{role}</text>

  <g transform="translate(804 42)">
    <rect x="0" y="0" width="164" height="128" rx="16" fill="#0b1220" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="14" y="14" width="136" height="100" rx="10" fill="none" stroke="{accent}" stroke-opacity="0.28"/>
    <path d="M26 86 L44 74 L62 90 L80 66 L98 82 L116 58 L134 72" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    <g stroke="{accent}" stroke-width="4" stroke-linecap="round" opacity="0.9">
      <path d="M-11 30h11M-11 64h11M-11 98h11"/>
      <path d="M164 30h11M164 64h11M164 98h11"/>
      <path d="M34 -11v11M82 -11v11M130 -11v11"/>
      <path d="M34 139v11M82 139v11M130 139v11"/>
    </g>
  </g>
</svg>
"""


def system(cfg: dict) -> str:
    """Stacked, not side by side: three 250 px columns of 17 px text is unreadable at phone width,
    while full-width rows at 640 px keep their labels legible at any size GitHub scales them to."""
    accent = escape(cfg.get("accent", "#38bdf8"))
    panels = (cfg.get("panels") or DEFAULT_PANELS)[:3]

    x, w, h = 24, 592, 104
    tops = [36, 170, 304]
    out = ["""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="420" viewBox="0 0 640 420" role="img" aria-label="How the work fits together: sense, decide, prove">
  <rect width="640" height="420" fill="#0b1220"/>
"""]
    for i, panel in enumerate(panels):
        top = tops[i]
        out.append(f"""  <g>
    <rect x="{x}" y="{top}" width="{w}" height="{h}" rx="16" fill="{PANEL}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="{x}" y="{top}" width="6" height="{h}" rx="3" fill="{accent}" opacity="{0.95 if i == 0 else 0.6 if i == 1 else 0.35}"/>
    <text x="{x + 34}" y="{top + 46}" font-family="{MONO}" font-size="28" font-weight="700" letter-spacing="3" fill="{INK}">{escape(panel["title"])}</text>
    <text x="{x + 34}" y="{top + 80}" font-family="{SANS}" font-size="21" fill="{MUTED}">{escape(panel["line"])}</text>
  </g>
""")
        if i < len(panels) - 1:
            mid = top + h + 15
            out.append(f"""  <g stroke="{accent}" stroke-width="2.5" fill="none" opacity="0.7">
    <path d="M320 {mid - 8}v16"/>
    <path d="M313 {mid + 4}l7 7 7-7" fill="{accent}" stroke="none"/>
  </g>
""")
    out.append("</svg>\n")
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="assets/profile.json")
    ap.add_argument("--out", default="assets")
    ap.add_argument("--check", action="store_true", help="exit 1 if any asset would change")
    args = ap.parse_args()

    try:
        cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not cfg.get("name") or not cfg.get("role"):
        print("error: config needs `name` and `role`", file=sys.stderr)
        return 2

    targets = {"hero.svg": hero(cfg), "system.svg": system(cfg)}
    out_dir = Path(args.out)
    stale = []
    for name, body in targets.items():
        path = out_dir / name
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == body:
            continue
        stale.append(name)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")

    if args.check:
        print(f"stale: {', '.join(stale)}" if stale else "assets current")
        return 1 if stale else 0
    print(f"wrote {', '.join(stale)}" if stale else "assets current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
