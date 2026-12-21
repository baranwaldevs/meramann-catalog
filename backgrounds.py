"""Original poster backgrounds for the MeraMann catalogue.

Each (category, index) pair is its own picture: palette, light, and motif all move.
Nothing here is copied from another app or from a stock feed.
"""

from __future__ import annotations

import colorsys
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H = 720, 1280

# Hue families keep a category recognisable while each index still shifts.
SPECS = {
    "GoodMorning": (28, 42, "sun"),
    "GoodNight": (222, 255, "moon"),
    "Birthday": (330, 28, "confetti"),
    "Anniversary": (345, 18, "rings"),
    "Love": (350, 10, "bloom"),
    "Family": (18, 36, "hearth"),
    "Friendship": (168, 42, "overlap"),
    "Motivation": (16, 28, "climb"),
    "Success": (42, 140, "peak"),
    "Life": (145, 90, "mist"),
    "Shayari": (275, 320, "ink"),
    "Devotional": (24, 8, "diya"),
    "ThankYou": (80, 40, "sprig"),
    "Congratulations": (200, 45, "burst"),
    "Jokes": (48, 330, "dots"),
    "Festival": (12, 38, "lamps"),
}


def _rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hsv_to_rgb(h % 360 / 360, max(0, min(s, 1)), max(0, min(v, 1)))
    return int(r * 255), int(g * 255), int(b * 255)


def _gradient(rng: random.Random, h1: float, h2: float) -> Image.Image:
    top = _rgb(h1, 0.55 + rng.random() * 0.3, 0.62 + rng.random() * 0.28)
    mid = _rgb((h1 * 2 + h2) / 3, 0.5 + rng.random() * 0.35, 0.32 + rng.random() * 0.22)
    bot = _rgb(h2, 0.5 + rng.random() * 0.3, 0.07 + rng.random() * 0.1)
    img = Image.new("RGB", (W, H))
    px = img.load()
    split = 0.35 + rng.random() * 0.25
    for y in range(H):
        t = y / (H - 1)
        if t < split:
            u = t / split
            c = tuple(int(top[i] + (mid[i] - top[i]) * u) for i in range(3))
        else:
            u = (t - split) / (1 - split)
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * u) for i in range(3))
        for x in range(W):
            px[x, y] = c
    return img


def _orbs(base: Image.Image, rng: random.Random, hues: list[float]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _ in range(rng.randint(5, 9)):
        rad = rng.randint(80, 280)
        x = rng.randint(-80, W + 80)
        y = rng.randint(-40, int(H * 0.75))
        color = _rgb(rng.choice(hues) + rng.uniform(-8, 8), 0.35 + rng.random() * 0.3, 0.85 + rng.random() * 0.15)
        draw.ellipse((x - rad, y - rad, x + rad, y + rad), fill=color + (rng.randint(40, 90),))
    layer = layer.filter(ImageFilter.GaussianBlur(rng.randint(28, 48)))
    base.paste(Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB"))


def _vignette(img: Image.Image) -> Image.Image:
    veil = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(veil)
    draw.rectangle((0, 0, W, int(H * 0.22)), fill=150)
    draw.rectangle((0, int(H * 0.72), W, H), fill=170)
    veil = veil.filter(ImageFilter.GaussianBlur(48))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(black, img, veil)


def _grain(img: Image.Image, rng: random.Random) -> Image.Image:
    noise = Image.new("RGB", (W, H))
    pix = noise.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            v = rng.randint(0, 40)
            pix[x, y] = pix[x + 1, y] = pix[x, y + 1] = pix[x + 1, y + 1] = (v, v, v)
    return Image.blend(img, noise, 0.08)


def _motif(img: Image.Image, kind: str, rng: random.Random, hues: list[float]) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    gold = (230, 196, 120, 180)
    light = _rgb(hues[0], 0.25, 0.95) + (210,)
    if kind == "sun":
        cx, cy, r = rng.randint(140, 560), rng.randint(160, 460), rng.randint(90, 160)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        gdraw.ellipse((cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3), fill=light)
        glow = glow.filter(ImageFilter.GaussianBlur(50))
        img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"))
        draw = ImageDraw.Draw(img, "RGBA")
        draw.ellipse((cx - r // 3, cy - r // 3, cx + r // 3, cy + r // 3), fill=(255, 236, 200, 230))
        _hills(draw, rng, 0.7)
    elif kind == "moon":
        cx, cy, r = rng.randint(380, 600), rng.randint(160, 340), rng.randint(56, 90)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 230, 210, 230))
        draw.ellipse((cx - r + 28, cy - r - 10, cx + r + 28, cy + r - 10), fill=_rgb(hues[1], 0.45, 0.18) + (255,))
        for _ in range(rng.randint(40, 70)):
            x, y = rng.randint(20, W - 20), rng.randint(20, int(H * 0.7))
            s = rng.choice((2, 2, 3))
            draw.ellipse((x, y, x + s, y + s), fill=(255, 255, 255, rng.randint(140, 230)))
        _hills(draw, rng, 0.78)
    elif kind == "confetti":
        for _ in range(rng.randint(28, 48)):
            x, y = rng.randint(0, W), rng.randint(0, int(H * 0.78))
            rw, rh = rng.randint(10, 28), rng.randint(4, 10)
            color = _rgb(rng.choice(hues) + rng.uniform(-18, 18), 0.6, 0.98) + (rng.randint(150, 220),)
            draw.rounded_rectangle((x, y, x + rw, y + rh), radius=3, fill=color)
    elif kind == "rings":
        for n, shift in enumerate((0, 70)):
            r = rng.randint(70, 110)
            cx, cy = W // 2 - 40 + shift, int(H * 0.38)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=gold, width=6)
        _hills(draw, rng, 0.8)
    elif kind == "bloom":
        for _ in range(rng.randint(4, 7)):
            r = rng.randint(70, 160)
            x, y = rng.randint(40, W - 40), rng.randint(120, int(H * 0.7))
            draw.ellipse((x - r, y - r, x + r, y + r), fill=light[:3] + (70,))
    elif kind == "hearth":
        _window(draw, rng)
        _hills(draw, rng, 0.8)
    elif kind == "overlap":
        for _ in range(3):
            r = rng.randint(90, 150)
            x, y = rng.randint(80, W - 80), rng.randint(240, 700)
            draw.ellipse((x - r, y - r, x + r, y + r), outline=light, width=5)
    elif kind == "climb":
        _ridge(draw, rng, steps=True)
    elif kind == "peak":
        _ridge(draw, rng, steps=False)
        draw.polygon([(W // 2, int(H * 0.42)), (W // 2 - 16, int(H * 0.48)), (W // 2 + 16, int(H * 0.48))], fill=gold)
    elif kind == "mist":
        for i in range(4):
            y = int(H * (0.35 + i * 0.1))
            draw.arc(( -40, y, W + 40, y + 180), 200, 340, fill=light, width=3)
        _hills(draw, rng, 0.75)
    elif kind == "ink":
        y = int(H * 0.4)
        for i in range(6):
            draw.arc((-100, y + i * 36, W + 100, y + 160 + i * 36), 200, 340, fill=gold, width=2)
    elif kind == "diya":
        _diyas(draw, rng, gold, light)
    elif kind == "sprig":
        x, y = rng.randint(180, 540), rng.randint(300, 560)
        draw.line((x, y + 160, x, y), fill=light, width=4)
        for i in range(7):
            yy = y + i * 22
            draw.ellipse((x - 36, yy, x - 6, yy + 16), fill=light)
            draw.ellipse((x + 6, yy + 8, x + 36, yy + 24), fill=light)
    elif kind == "burst":
        cx, cy = W // 2, int(H * 0.4)
        for i in range(18):
            ang = math.radians(i * 20 + rng.random() * 6)
            length = rng.randint(80, 200)
            draw.line((cx, cy, cx + math.cos(ang) * length, cy + math.sin(ang) * length), fill=gold, width=3)
        draw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=light)
    elif kind == "dots":
        for _ in range(rng.randint(24, 40)):
            r = rng.randint(10, 36)
            x, y = rng.randint(0, W), rng.randint(40, int(H * 0.8))
            color = _rgb(rng.choice(hues), 0.5, 0.95) + (190,)
            draw.ellipse((x, y, x + r, y + r), fill=color)
    elif kind == "lamps":
        _diyas(draw, rng, gold, light)
        _hills(draw, rng, 0.84)


def _hills(draw: ImageDraw.ImageDraw, rng: random.Random, base: float) -> None:
    y0 = int(H * base)
    color = (0, 0, 0, 90)
    pts = [(0, H), (0, y0 + rng.randint(-20, 30))]
    x = 0
    while x < W:
        x += rng.randint(80, 160)
        pts.append((min(x, W), y0 + rng.randint(-50, 40)))
    pts += [(W, H)]
    draw.polygon(pts, fill=color)


def _ridge(draw: ImageDraw.ImageDraw, rng: random.Random, steps: bool) -> None:
    peak_x = rng.randint(220, 500)
    peak_y = rng.randint(int(H * 0.34), int(H * 0.48))
    draw.polygon([(0, H), (0, int(H * 0.72)), (peak_x, peak_y), (W, int(H * 0.66)), (W, H)], fill=(0, 0, 0, 80))
    if steps:
        x = 80
        y = int(H * 0.78)
        while x < W - 40:
            draw.line((x, y, x + 50, y - 28), fill=(255, 220, 160, 160), width=4)
            x += 50
            y -= 28


def _window(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
    x, y = rng.randint(220, 400), rng.randint(260, 420)
    draw.rounded_rectangle((x, y, x + 180, y + 240), radius=8, outline=(255, 214, 150, 200), width=6)
    draw.line((x + 90, y, x + 90, y + 240), fill=(255, 214, 150, 160), width=4)
    draw.line((x, y + 120, x + 180, y + 120), fill=(255, 214, 150, 160), width=4)


def _diyas(draw: ImageDraw.ImageDraw, rng: random.Random, gold, light) -> None:
    for i in range(rng.randint(3, 5)):
        x = 120 + i * rng.randint(90, 120)
        y = int(H * 0.62) + rng.randint(-10, 24)
        draw.ellipse((x, y, x + 70, y + 28), fill=gold)
        draw.polygon([(x + 35, y - 36), (x + 24, y), (x + 46, y)], fill=light)


def render(category: str, index: int, path: Path) -> None:
    h1, h2, kind = SPECS[category]
    rng = random.Random(f"meramann:{category}:{index}")
    shift = (index * 17) % 28 - 14
    img = _gradient(rng, h1 + shift, h2 + shift / 2)
    _orbs(img, rng, [h1 + shift, h2, (h1 + h2) / 2])
    _motif(img, kind, rng, [h1 + shift, h2])
    img = _vignette(img)
    img = _grain(img, rng)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "JPEG", quality=72, optimize=True)
