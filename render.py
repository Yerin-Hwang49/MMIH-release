from __future__ import annotations

import os
import textwrap
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BASE_FONT_PX = 34
BASE_W = 1400
WRAP_COLS = 62
LINE_MUL = 1.42
PAD_PX = 46

LEVELS: Dict[str, float] = {
    "hi": 34.0,
    "mid": 19.0,
    "lo": 12.0,
    "blur1": 34.0,
    "blur2": 34.0,
    "blur3": 34.0,
    "blur4": 34.0,
    "blur5": 34.0,
    "blur6": 34.0,
}
BLUR: Dict[str, float] = {"blur1": 2.2, "blur2": 3.6, "blur3": 5.5,
                          "blur4": 8.0, "blur5": 11.0,
                          "blur6": 14.0}

def _wrap(lines: List[str]) -> List[str]:
    out: List[str] = []
    for ln in lines:
        if not ln.strip():
            out.append("")
            continue
        out.extend(textwrap.wrap(ln, width=WRAP_COLS) or [""])
    return out

def render_note(
    body: str,
    level: str = "hi",
    title: str = "ADDITIONAL REQUIREMENTS",
    out_path: str | None = None,
) -> Image.Image:

    font = ImageFont.truetype(FONT_REG, BASE_FONT_PX)
    font_t = ImageFont.truetype(FONT_BOLD, BASE_FONT_PX)

    sents = [s.strip() for s in body.replace("\n", " ").split(". ") if s.strip()]
    sents = [s if s.endswith((".", "!", "?", "]")) else s + "." for s in sents]
    lines = _wrap(sents)

    pad = PAD_PX
    line_h = int(BASE_FONT_PX * LINE_MUL)
    h = pad * 2 + line_h * (len(lines) + 2)
    img = Image.new("RGB", (BASE_W, h), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((pad, pad), title, font=font_t, fill=(0, 0, 0))
    d.line([(pad, pad + line_h - 8), (BASE_W - pad, pad + line_h - 8)],
           fill=(0, 0, 0), width=2)
    y = pad + int(line_h * 1.8)
    for ln in lines:
        d.text((pad, y), ln, font=font, fill=(0, 0, 0))
        y += line_h

    scale = LEVELS[level] / BASE_FONT_PX
    if scale < 1.0:
        img = img.resize(
            (max(1, int(BASE_W * scale)), max(1, int(h * scale))),
            Image.LANCZOS,
        )
    if level in BLUR:
        img = img.filter(ImageFilter.GaussianBlur(BLUR[level]))
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        img.save(out_path, "PNG")
    return img

def make_neutral(src_path: str, out_path: str | None = None,
                 width: int = 768) -> Image.Image:

    img = Image.open(src_path).convert("RGB")
    w, h = img.size
    img = img.resize((width, max(1, int(h * width / w))), Image.LANCZOS)
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        img.save(out_path, "PNG")
    return img

