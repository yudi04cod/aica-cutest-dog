#!/usr/bin/env python3
"""Cutest Dog Picture Showdown -- make.fun entry.

Draws one cute golden-retriever puppy portrait entirely with Python's
Pillow (PIL) vector shapes: no photo, no downloaded image, no copied
bytes. The output is fully deterministic (fixed seed, no timestamps),
so repeated runs produce byte-identical PNG files.

Run:  python3 main.py
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import random
from PIL import Image, ImageDraw, ImageFilter

# Canvas: drawn at 2x and downscaled for smooth anti-aliased edges.
SIZE = 1024
SCALE = 2
W = SIZE * SCALE

# Fixed seed: every pseudo-random speckle is reproducible.
rng = random.Random(20261130)

# ---- Palette: warm golden puppy on a soft peach morning background ----
CREAM_TOP = (255, 244, 224)
CREAM_BOT = (255, 214, 160)
GLOW = (255, 236, 190)
FUR = (232, 169, 79)          # golden coat
FUR_DARK = (199, 128, 46)     # ears / shading
FUR_LIGHT = (251, 227, 184)   # muzzle, chest, forehead blaze
FUR_DEEP = (176, 106, 32)     # outline-ish shading
NOSE = (74, 48, 32)
EYE = (58, 36, 22)
TONGUE = (244, 130, 148)
COLLAR = (214, 69, 65)
GOLD = (245, 196, 66)
BLUSH = (244, 170, 150)


def lerp(a, b, t):
    """Linear interpolation between two RGB colours."""
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_ellipse(draw, box, fill):
    draw.ellipse(box, fill=fill)


def draw_background(img):
    """Warm vertical gradient, soft sun glow, gentle bokeh dots."""
    # Build the gradient as a 1-pixel-wide column, then stretch it:
    # filling every pixel of a 2048x2048 image in a loop is slow, and a
    # sparse fill averaged down would darken the colours.
    column = Image.new("RGB", (1, W))
    cpx = column.load()
    for y in range(W):
        cpx[0, y] = lerp(CREAM_TOP, CREAM_BOT, y / (W - 1))
    bg = column.resize((W, W))
    draw = ImageDraw.Draw(bg, "RGBA")
    # Sun glow behind the puppy's head.
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W // 2 - 620, 60, W // 2 + 620, 1300], fill=GLOW + (170,))
    glow = glow.filter(ImageFilter.GaussianBlur(180))
    bg.paste(Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(bg, "RGBA")
    # Soft bokeh dots, deterministic positions.
    for _ in range(26):
        x = rng.randint(40, W - 40)
        y = rng.randint(40, W - 40)
        r = rng.randint(14, 46)
        alpha = rng.randint(18, 46)
        draw.ellipse([x - r, y - r, x + r, y + r],
                     fill=(255, 255, 255, alpha))
    # A few tiny floating hearts of light in the upper corners.
    for cx, cy, s in [(180, 210, 26), (1870, 260, 20), (150, 700, 16),
                      (1900, 760, 18)]:
        draw.ellipse([cx - s, cy - s, cx + s, cy + s],
                     fill=(255, 255, 255, 60))
    return bg


def draw_body(draw):
    """Chest and shoulders: a big warm mound the head sits on."""
    # Soft ground shadow first.
    draw.ellipse([W // 2 - 640, 1690, W // 2 + 640, 1900],
                 fill=(214, 150, 84, 255))
    # Chest.
    draw.ellipse([W // 2 - 560, 1180, W // 2 + 560, 2100], fill=FUR)
    # Lighter chest blaze.
    draw.ellipse([W // 2 - 330, 1330, W // 2 + 330, 2050], fill=FUR_LIGHT)
    # Subtle fur shading strokes on the chest.
    for i in range(7):
        x0 = W // 2 - 300 + i * 100
        draw.arc([x0, 1500, x0 + 120, 1750], start=200, end=340,
                 fill=FUR_DARK, width=7)


def draw_ears(draw):
    """Long floppy golden ears framing the face."""
    # Left ear.
    draw.ellipse([300, 620, 700, 1560], fill=FUR_DARK)
    draw.ellipse([330, 660, 640, 1480], fill=FUR)
    # Right ear (mirror).
    draw.ellipse([1348, 620, 1748, 1560], fill=FUR_DARK)
    draw.ellipse([1408, 660, 1718, 1480], fill=FUR)
    # Ear inner shading strokes.
    for i in range(5):
        y0 = 760 + i * 150
        draw.arc([380, y0, 620, y0 + 190], start=20, end=160,
                 fill=FUR_DEEP, width=8)
        draw.arc([1428, y0, 1668, y0 + 190], start=20, end=160,
                 fill=FUR_DEEP, width=8)


def draw_head(draw):
    """The big round puppy head with a forehead tuft."""
    # Head base.
    draw.ellipse([512, 330, 1536, 1420], fill=FUR)
    # Forehead tuft: three soft spikes.
    draw.polygon([(880, 380), (960, 210), (1040, 380)], fill=FUR)
    draw.polygon([(1010, 370), (1085, 230), (1160, 370)], fill=FUR)
    draw.polygon([(770, 400), (830, 260), (905, 400)], fill=FUR_LIGHT)
    # Cheek fluff on both sides.
    draw.ellipse([540, 1050, 830, 1330], fill=FUR_LIGHT)
    draw.ellipse([1218, 1050, 1508, 1330], fill=FUR_LIGHT)

def draw_face(draw):
    """Big sparkly eyes, button nose, smile and a peeking tongue."""
    # Muzzle: a soft cream patch.
    draw.ellipse([770, 1010, 1278, 1420], fill=FUR_LIGHT)
    # Eyes: large, glossy, with white catchlights.
    for cx in (830, 1218):
        draw.ellipse([cx - 105, 700, cx + 105, 910], fill=EYE)
        draw.ellipse([cx - 78, 726, cx + 78, 884], fill=(30, 18, 10))
        draw.ellipse([cx - 38, 716, cx + 18, 772], fill=(255, 255, 255))
        draw.ellipse([cx + 40, 800, cx + 68, 828], fill=(255, 255, 255, 220))
    # Eye shine arcs above each eye (happy eyebrows).
    draw.arc([745, 640, 915, 740], start=200, end=340, fill=FUR_DEEP, width=10)
    draw.arc([1133, 640, 1303, 740], start=200, end=340, fill=FUR_DEEP, width=10)
    # Nose: a soft rounded triangle.
    draw.polygon([(1024, 1030), (930, 1120), (1118, 1120)], fill=NOSE)
    draw.ellipse([930, 1030, 1118, 1150], fill=NOSE)
    draw.ellipse([960, 1050, 1005, 1085], fill=(255, 255, 255))
    # Philtrum + smile.
    draw.line([(1024, 1150), (1024, 1210)], fill=FUR_DEEP, width=8)
    draw.arc([900, 1150, 1024, 1290], start=10, end=110, fill=FUR_DEEP, width=9)
    draw.arc([1024, 1150, 1148, 1290], start=70, end=170, fill=FUR_DEEP, width=9)
    # Tongue peeking out, lolling to one side.
    draw.rounded_rectangle([1000, 1240, 1130, 1430], radius=60, fill=TONGUE)
    draw.line([(1065, 1280), (1065, 1390)], fill=(214, 96, 116), width=7)
    # Blush spots.
    draw.ellipse([640, 980, 760, 1060], fill=BLUSH)
    draw.ellipse([1288, 980, 1408, 1060], fill=BLUSH)
    # Whiskers: fine, light strokes.
    for side in (-1, 1):
        base_x = 1024 + side * 300
        for dy, spread in ((-60, 130), (0, 150), (60, 130)):
            draw.line([(base_x, 1130 + dy),
                       (base_x + side * spread, 1100 + dy)],
                      fill=(255, 255, 255, 200), width=5)


def draw_collar(draw):
    """Red collar with a golden bone tag, sitting on the chest."""
    draw.arc([W // 2 - 470, 1290, W // 2 + 470, 1620], start=15, end=165,
             fill=COLLAR, width=64)
    # Tag: a gold circle hanging at the centre.
    draw.ellipse([W // 2 - 78, 1500, W // 2 + 78, 1656], fill=GOLD)
    draw.ellipse([W // 2 - 58, 1520, W // 2 + 58, 1636],
                 fill=(250, 214, 110))
    # Tiny paw print stamped on the tag.
    draw.ellipse([W // 2 - 26, 1540, W // 2 + 26, 1588], fill=FUR_DEEP)
    for dx, dy in ((-34, -34), (0, -44), (34, -34)):
        draw.ellipse([W // 2 + dx - 11, 1520 + dy,
                      W // 2 + dx + 11, 1542 + dy], fill=FUR_DEEP)


def draw_paws(draw):
    """Two front paws resting at the bottom edge, with toe beans."""
    for cx in (760, 1288):
        draw.ellipse([cx - 210, 1660, cx + 210, 1990], fill=FUR)
        draw.ellipse([cx - 185, 1680, cx + 185, 1900], fill=FUR_LIGHT)
        for toe in (-90, 0, 90):
            draw.arc([cx + toe - 55, 1760, cx + toe + 55, 1900],
                     start=200, end=340, fill=FUR_DARK, width=7)


def build_image():
    """Compose the portrait and downscale to the final 1024x1024."""
    img = draw_background(None)
    draw = ImageDraw.Draw(img, "RGBA")
    draw_body(draw)
    draw_ears(draw)
    draw_head(draw)
    draw_face(draw)
    draw_collar(draw)
    draw_paws(draw)
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build_image()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path, img.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
