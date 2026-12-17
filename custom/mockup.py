"""Reveal-style mockup: two cards side by side on a playmat or a light wooden table,
the whole shot slightly out of focus, as if photographed with a phone.

    python custom/mockup.py mat|wood out/anakin.png out/vader.png out/anakin-vader-reveal.png
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import sys
HERE = Path(__file__).parent
SURFACE = sys.argv[1] if len(sys.argv) > 1 else "mat"          # "mat" or "wood"
LEFT_CARD = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "out" / "anakin.png"
RIGHT_CARD = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE / "out" / "vader.png"
OUT = Path(sys.argv[4]) if len(sys.argv) > 4 else HERE / "out" / f"reveal-{SURFACE}.png"
W, H = 1920, 1080
rng = np.random.default_rng(3)


def noise(w, h, cell):
    """Smooth value noise: random grid upscaled with bicubic."""
    g = rng.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w + cell * 2, h + cell * 2), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[:h, :w] / 255.0


# ---------------------------------------------------------------- wooden table
x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
warp = noise(W, H, 160) * 6 + noise(W, H, 40) * 1.2
grain = 0.5 + 0.5 * np.sin((y * 38 + warp) * math.pi)            # long planks along x
grain = grain * 0.6 + noise(W, H, 6) * 0.15 + noise(W, H, 90) * 0.25
plank = (np.floor(y * 6) % 2) * 0.05                               # alternating plank tone
dark = np.array([46, 26, 14], np.float32)
light = np.array([118, 72, 40], np.float32)
t = np.clip(grain + plank, 0, 1)[..., None]
wood = dark + (light - dark) * t
seams = (np.abs((y * 6) % 1 - 0.5) > 0.493)[..., None]              # plank seams
wood = np.where(seams, wood * 0.45, wood)
img = Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), "RGB")

# ---------------------------------------------------------------- playmat
mat = Image.new("RGB", (W, H))
mw, mh = W, H                     # the mat fills the whole frame: no table in shot
mx, my = (W - mw) // 2, (H - mh) // 2
felt = noise(mw, mh, 4) * 0.25 + noise(mw, mh, 120) * 0.75
weave = (np.sin(np.arange(mw)[None, :] * 1.9) * np.sin(np.arange(mh)[:, None] * 1.9)) * 0.06
felt = felt + weave + rng.normal(0, 0.035, (mh, mw)).astype(np.float32)
base = np.array([16, 22, 48], np.float32) + felt[..., None] * np.array([22, 18, 40], np.float32)
felt_img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
d = ImageDraw.Draw(felt_img)
cx, cy = mw // 2, mh // 2
for r, a in ((400, 70), (360, 50), (250, 60), (240, 40)):          # faint arcane circle print
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(70 + a, 60 + a // 2, 110 + a), width=3)
for k in range(12):
    ang = k * math.pi / 6
    d.line((cx + 250 * math.cos(ang), cy + 250 * math.sin(ang),
            cx + 360 * math.cos(ang), cy + 360 * math.sin(ang)), fill=(110, 90, 160), width=2)
for k in range(5):
    a1, a2 = k * 2 * math.pi / 5, (k + 2) * 2 * math.pi / 5
    d.line((cx + 240 * math.cos(a1), cy + 240 * math.sin(a1),
            cx + 240 * math.cos(a2), cy + 240 * math.sin(a2)), fill=(95, 80, 150), width=2)
mask = Image.new("L", (mw, mh))
ImageDraw.Draw(mask).rounded_rectangle((0, 0, mw - 1, mh - 1), radius=40, fill=255)
img = felt_img
if SURFACE == "wood":
    # light, varnished wood like a kitchen table: long soft streaks, fine fibres, low contrast
    def streaks(cx, cy):
        g = rng.random((H // cy + 3, W // cx + 3)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W + cx * 3, H + cy * 3), Image.BICUBIC)
        return np.asarray(im, np.float32)[:H, :W] / 255.0
    s = streaks(700, 26) * 0.45 + streaks(260, 9) * 0.3 + streaks(90, 3) * 0.15 + streaks(30, 2) * 0.10
    ring = 0.5 + 0.5 * np.sin((y * 55 + noise(W, H, 300) * 3.0 + x * 0.6) * math.pi)
    v = np.clip(s * 0.75 + ring * 0.25, 0, 1)[..., None]
    lo, hi = np.array([196, 148, 104], np.float32), np.array([236, 194, 150], np.float32)
    wood2 = lo + (hi - lo) * v
    wood2 = wood2 * (1 + rng.normal(0, 0.012, (H, W, 1)).astype(np.float32))
    img = Image.fromarray(np.clip(wood2, 0, 255).astype(np.uint8), "RGB")

# warm lamp from the top left + vignette
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
lamp = np.exp(-(((xx - W * 0.3) / (W * 0.55)) ** 2 + ((yy - H * 0.15) / (H * 0.7)) ** 2))
vig = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
arr = np.asarray(img, np.float32) * (0.55 + 0.6 * lamp[..., None]) * vig[..., None]
arr += lamp[..., None] * np.array([30, 18, 6], np.float32)
bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

# depth of field: the table is well out of focus
bg = bg.resize((W // 4, H // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.5)).resize((W, H), Image.BICUBIC)
canvas = bg.convert("RGBA")


# ---------------------------------------------------------------- cards
def real_card(path, height):
    card = Image.open(path).convert("RGBA")
    w = round(card.width * height / card.height)
    card = card.resize((w, height), Image.LANCZOS)
    m = Image.new("L", card.size)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, height - 1), radius=round(w * 0.045), fill=255)
    card.putalpha(m)

    # printed card under room light: no pure white or black, a little less saturation,
    # a faint purple cast from the mat, light falling off from the top-left lamp
    gx, gy = np.mgrid[0:height, 0:w].astype(np.float32)
    rgb = np.asarray(card, np.float32)[..., :3]
    lum = rgb.mean(axis=2, keepdims=True)
    rgb = lum + (rgb - lum) * 0.88
    rgb = 22 + rgb * (212 / 255)
    rgb = rgb * (np.array([1.03, 1.0, 0.94], np.float32) if SURFACE == 'wood' else np.array([0.97, 0.97, 1.03], np.float32))
    fall = 1.04 - 0.16 * ((gy / w) * 0.6 + (gx / height) * 0.4)
    sheen = np.exp(-(((gy - w * 0.1) / (w * 0.7)) ** 2 + ((gx - height * 0.05) / (height * 0.7)) ** 2)) * 0.05
    rgb = rgb * fall[..., None]
    rgb = rgb + (255 - rgb) * sheen[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(m)
    # thin light rim on the top/left edges
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(1))
    rim = Image.new("RGBA", card.size, (255, 255, 255, 0))
    rim.putalpha(edge.point(lambda v: int(v * 0.12)))
    out.alpha_composite(rim)
    return out


def place(card, angle, center):
    global canvas
    rot = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    shadow.putalpha(rot.getchannel("A").point(lambda v: int(v * 0.7)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    x0, y0 = center[0] - rot.width // 2, center[1] - rot.height // 2
    shadow = Image.new("RGBA", rot.size, (30, 18, 10, 0) if SURFACE == "wood" else (5, 5, 15, 0))
    shadow.putalpha(rot.getchannel("A").point(lambda v: int(v * 0.30)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    canvas.alpha_composite(shadow, (x0 + 7, y0 + 10))
    canvas.alpha_composite(rot, (x0, y0))


ch = 820
front = real_card(LEFT_CARD, ch)
back = real_card(RIGHT_CARD, ch)
# laid down side by side, almost but not quite square to each other
place(front, 0.9, (W // 2 - 332, H // 2 + 5))
place(back, -0.5, (W // 2 + 334, H // 2 - 3))

# the whole shot a little out of focus: cards still readable, table even softer
canvas = canvas.filter(ImageFilter.GaussianBlur(1.6))

# phone held slightly in front of the table: far edge a touch narrower than the near one
def coeffs(src, dst):
    A = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    b = np.array(src).reshape(8)
    return np.linalg.solve(np.array(A, float), b)

k = 0.035
src = [(0, 0), (W, 0), (W, H), (0, H)]
dst = [(W * k, H * 0.01), (W * (1 - k), H * 0.01), (W * 1.01, H), (-W * 0.01, H)]
canvas = canvas.transform((W, H), Image.PERSPECTIVE, tuple(coeffs(src, dst)), Image.BICUBIC)
canvas = canvas.crop((round(W * 0.04), round(H * 0.03), round(W * 0.96), round(H * 0.99))).resize((W, H), Image.LANCZOS)

arr = np.asarray(canvas.convert("RGB"), np.float32)
grain = rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
arr = arr + grain + rng.normal(0, 1.5, (H, W, 3)).astype(np.float32)
canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

out = OUT
canvas.convert("RGB").save(out)
print("saved", out)
