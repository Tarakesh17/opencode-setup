#!/usr/bin/env python3
"""B10 · illustrated micro-doc overlay renderer.

Draws the three text layers of the style - two-tier series header, word-coloured
caption lines and the end card - as transparent PNGs at the measured geometry
(assets/b10/reference-spec.json). The picture is authored separately; compositing
is a plain alpha-over.

    ~/.venvs/japedit/bin/python scripts/b10-overlay.py plan.json --out out/

Plan (all times in seconds):

    {
      "width": 1080, "height": 1920,
      "header": {"kicker": "DOCTOR DOOM", "title": "ORIGIN - PART 2",
                 "color": "#b2eac5", "kicker_color": null},
      "captions": [
        {"start": 0.8, "end": 2.9,
         "words": [["THANOS", "#c9a6ff"], ["WITH", "#8af0b0"], ["ONE", "#faf0f0"]]}
      ],
      "endcard": {"start": 52.0, "end": 56.0, "lines": ["FOLLOW FOR PART 3"],
                  "sub": "NEXT: THE MASK", "color": "#f8d89c"},
      "watermark": {"text": "ODDPOCKET", "color": "#8af0b0"}
    }

Writes header.png, endcard.png, watermark.png when present,
captions/cap_0001.png ... and overlay.json (placements for the compositor).

This is an overlay tool, not a story renderer: it does not draw the picture, does
not encode and does not certify the result.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

DEFAULT_FONTS = Path.home() / "editkit" / "fonts"
TITLE_CANDIDATES = ["Anton-Regular.ttf", "FiraSansExtraCondensed-Medium.ttf", "Poppins-ExtraBold.ttf"]
CAPTION_CANDIDATES = ["Poppins-ExtraBold.ttf", "Montserrat-ExtraBold.ttf", "FiraSansExtraCondensed-Medium.ttf"]

# Measured on the reference at 1280 px tall (assets/b10/reference-spec.json).
FRACTIONS = {
    "kicker_top": 0.101,
    "kicker_cap": 0.0272,
    "title_top": 0.148,
    "title_cap": 0.0395,
    "caption_bottom_max": 0.842,
    "caption_cap": 0.0325,
    "watermark_top": 0.036,
    "watermark_cap": 0.020,
    "watermark_inset": 0.0643,   # 46 / 720
}
SAFE_TOP = 0.06
SAFE_BOTTOM = 0.82


def find_font(directory: Path, candidates: list[str]) -> Path:
    for name in candidates:
        path = directory / name
        if path.is_file():
            return path
    raise SystemExit(f"no usable font in {directory}: tried {', '.join(candidates)}; pass --font-dir")


def sized(path: Path, cap_px: float) -> ImageFont.FreeTypeFont:
    """Font whose capital height matches cap_px."""
    guess = max(8, int(round(cap_px / 0.72)))
    font = ImageFont.truetype(str(path), guess)
    box = font.getbbox("H")
    actual = box[3] - box[1]
    if actual:
        font = ImageFont.truetype(str(path), max(8, int(round(guess * cap_px / actual))))
    return font


def measure(text: str, font: ImageFont.FreeTypeFont, tracking: float) -> float:
    if not text:
        return 0.0
    return sum(font.getlength(ch) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw: ImageDraw.ImageDraw, xy, text, font, fill, tracking):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking


def glow_layer(size, painter, colour, radius):
    """Text mask -> blurred coloured halo, drawn under the crisp text."""
    mask = Image.new("L", size, 0)
    painter(ImageDraw.Draw(mask), 255)
    halo = mask.filter(ImageFilter.GaussianBlur(radius))
    tinted = Image.new("RGBA", size, (0, 0, 0, 0))
    tinted.putalpha(halo.point(lambda v: int(v * 0.55)))
    rgb = Image.new("RGBA", size, colour + (255,))
    rgb.putalpha(tinted.getchannel("A"))
    return rgb


def hex_rgba(value: str, alpha: int = 255):
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def cap_offset(font: ImageFont.FreeTypeFont) -> float:
    """Distance from the draw anchor down to the top of a capital letter."""
    return font.getbbox("H")[1]


def text_block(plan, *, width, height, font, colour, anchor_top, cap_px, tracking_ratio=0.08, glow=0.35):
    """Centred, tracked, glowing single line whose cap top sits on anchor_top."""
    track = cap_px * tracking_ratio
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    total = measure(plan, font, track)
    x = (width - total) / 2
    y = anchor_top - cap_offset(font)

    def paint(draw, fill):
        draw_tracked(draw, (x, y), plan, font, fill, track)

    canvas.alpha_composite(glow_layer((width, height), paint, hex_rgba(colour)[:3], max(2, cap_px * glow)))
    paint(ImageDraw.Draw(canvas), hex_rgba(colour))
    return canvas


def caption_block(words, *, width, font, colour_default, cap_px):
    track = cap_px * 0.06
    space = font.getlength(" ") + track
    pieces = [(text, hex_rgba(colour or colour_default)) for text, colour in words]
    total = sum(measure(text, font, track) for text, _ in pieces) + space * (len(pieces) - 1)
    height = int(cap_px * 2.4)
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    x = (width - total) / 2
    baseline = int(cap_px * 0.55)

    def paint(draw, fill):
        cx = x
        for text, _ in pieces:
            draw_tracked(draw, (cx, baseline), text, font, fill, track)
            cx += measure(text, font, track) + space

    canvas.alpha_composite(glow_layer(canvas.size, paint, (255, 255, 255), max(2, cap_px * 0.28)))
    draw = ImageDraw.Draw(canvas)
    cx = x
    for text, colour in pieces:
        draw_tracked(draw, (cx, baseline), text, font, colour, track)
        cx += measure(text, font, track) + space
    return canvas


def alpha_bbox(image, threshold=8):
    mask = image.getchannel("A").point(lambda v: 255 if v > threshold else 0)
    return mask.getbbox()


def main() -> int:
    parser = argparse.ArgumentParser(description="B10 overlay layers (header, captions, end card)")
    parser.add_argument("plan")
    parser.add_argument("--out", required=True)
    parser.add_argument("--font-dir", default=str(DEFAULT_FONTS))
    parser.add_argument("--title-font")
    parser.add_argument("--caption-font")
    args = parser.parse_args()

    plan = json.loads(Path(args.plan).read_text())
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    out = Path(args.out)
    (out / "captions").mkdir(parents=True, exist_ok=True)

    fonts = Path(args.font_dir)
    title_font_path = Path(args.title_font) if args.title_font else find_font(fonts, TITLE_CANDIDATES)
    caption_font_path = Path(args.caption_font) if args.caption_font else find_font(fonts, CAPTION_CANDIDATES)

    kicker_cap = FRACTIONS["kicker_cap"] * height
    title_cap = FRACTIONS["title_cap"] * height
    caption_cap = FRACTIONS["caption_cap"] * height
    placements = {"canvas": [width, height], "layers": []}

    def place(name, image, top, start=None, end=None):
        x = (width - image.width) // 2
        image.save(out / name)
        entry = {"file": name, "x": x, "y": int(round(top)), "width": image.width, "height": image.height}
        if start is not None:
            entry["start"], entry["end"] = float(start), float(end)
        placements["layers"].append(entry)

    header = plan.get("header")
    if header:
        colour = header.get("color", "#faf0f0")
        kicker_top = FRACTIONS["kicker_top"] * height
        title_top = FRACTIONS["title_top"] * height
        if kicker_top < SAFE_TOP * height:
            kicker_top = SAFE_TOP * height
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        if header.get("kicker"):
            img = text_block(header["kicker"], width=width, height=height,
                             font=sized(title_font_path, kicker_cap),
                             colour=header.get("kicker_color") or colour,
                             anchor_top=kicker_top, cap_px=kicker_cap)
            canvas.alpha_composite(img)
        if header.get("title"):
            img = text_block(header["title"], width=width, height=height,
                             font=sized(title_font_path, title_cap), colour=colour,
                             anchor_top=title_top, cap_px=title_cap)
            canvas.alpha_composite(img)
        # one layer for the whole header: it never changes inside an episode
        cropped = canvas.crop((0, 0, width, int((title_top + title_cap * 1.6))))
        place("header.png", cropped, 0)

    caption_font = sized(caption_font_path, caption_cap)
    for index, cue in enumerate(plan.get("captions", []), start=1):
        words = cue.get("words") or []
        if not words:
            continue
        image = caption_block(words, width=width, font=caption_font,
                              colour_default=cue.get("color", "#faf0f0"), cap_px=caption_cap)
        box = alpha_bbox(image)
        if not box:
            continue
        image = image.crop(box)
        # Anchor by ink: the caption's bottom edge is the hard safe-area rule.
        top = FRACTIONS["caption_bottom_max"] * height - image.height
        place(f"captions/cap_{index:04d}.png", image, top, cue.get("start"), cue.get("end"))

    endcard = plan.get("endcard")
    if endcard:
        colour = endcard.get("color", "#faf0f0")
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        top = 0.40 * height
        for line in endcard.get("lines", []):
            img = text_block(line, width=width, height=height,
                             font=sized(title_font_path, title_cap), colour=colour,
                             anchor_top=top, cap_px=title_cap)
            canvas.alpha_composite(img)
            top += title_cap * 1.45
        if endcard.get("sub"):
            img = text_block(endcard["sub"], width=width, height=height,
                             font=sized(caption_font_path, caption_cap), colour=colour,
                             anchor_top=top + caption_cap * 0.35, cap_px=caption_cap)
            canvas.alpha_composite(img)
        box = alpha_bbox(canvas)
        if box:
            place("endcard.png", canvas.crop(box), box[1],
                  endcard.get("start"), endcard.get("end"))

    watermark = plan.get("watermark")
    if watermark and watermark.get("text"):
        cap = FRACTIONS["watermark_cap"] * height
        font = sized(caption_font_path, cap)
        track = cap * 0.10
        text = watermark["text"]
        box_h = int(cap * 2.0)
        image = Image.new("RGBA", (width, box_h), (0, 0, 0, 0))
        draw_tracked(ImageDraw.Draw(image), (FRACTIONS["watermark_inset"] * width, int(cap * 0.5)),
                     text, font, hex_rgba(watermark.get("color", "#faf0f0")), track)
        box = alpha_bbox(image)
        if box:
            left = int(FRACTIONS["watermark_inset"] * width)
            cropped = image.crop((box[0], box[1], image.width, box[3]))
            cropped.save(out / "watermark.png")
            placements["layers"].append({
                "file": "watermark.png", "x": left, "y": int(round(FRACTIONS["watermark_top"] * height)),
                "width": cropped.width, "height": cropped.height,
            })

    (out / "overlay.json").write_text(json.dumps(placements, indent=1))
    print(f"{len(placements['layers'])} layers -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
