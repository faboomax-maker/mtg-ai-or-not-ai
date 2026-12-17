"""Darth Vader (cut out with rembg) in front of Ryan Church's Mustafar saber-duel concept.

    python custom/compose_vader.py      # reads assets/vader_still.jpg + assets/mustafar.jpg,
                                        # writes assets/vader_mustafar.png (the Vader art)
"""
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ASSETS = Path(__file__).parent / "assets"
BG = ASSETS / "mustafar.jpg"
STILL = ASSETS / "vader_still.jpg"
CUT = ASSETS / "vader_cut.png"
OUT = ASSETS / "vader_mustafar.png"

if not CUT.exists():   # cut-out made once with rembg (pip install "rembg[cpu]")
    from rembg import new_session, remove
    remove(Image.open(STILL).convert("RGB"), session=new_session("isnet-general-use")).save(CUT)

W, H = 1444, 1055                      # 316:231, the M15 art window

# background: drop the top border and the label (bottom right), fill the window
bg = Image.open(BG).convert("RGB")
src = bg.crop((0, 40, 1080, 40 + round(1080 * H / W)))
bg = src.resize((W, H), Image.LANCZOS)

# Vader, bottom-anchored, slightly right of centre, with headroom
cut = Image.open(CUT).convert("RGBA")
# the source crops the helmet dome flat: add a rounded cap above it
a0 = np.asarray(cut.getchannel("A"))
xs = np.where(a0[0] > 128)[0]
xl, xr = int(xs.min()), int(xs.max())
cap_h = round((xr - xl) * 0.16)
ext = Image.new("RGBA", (cut.width, cut.height + cap_h))
ext.paste(cut, (0, cap_h))
cap_mask = Image.new("L", ext.size)
ImageDraw.Draw(cap_mask).ellipse((xl, 0, xr, cap_h * 2 + 4), fill=255)
cap_mask = cap_mask.crop((0, 0, ext.width, cap_h + 2)).filter(ImageFilter.GaussianBlur(1.5))
row = np.asarray(cut.crop((0, 0, cut.width, 6)).convert("RGB")).mean(axis=0)   # dome colour
cap_rgb = np.repeat(row[None, :, :], cap_h + 2, axis=0)
shade = np.linspace(0.75, 1.0, cap_h + 2)[:, None, None]                        # darker at the crown
cap = Image.fromarray(np.clip(cap_rgb * shade, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
cap.putalpha(cap_mask)
ext.alpha_composite(cap, (0, 0))
cut = ext
s = 1.12
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
ox = round(W * 0.60 - 858 * s)          # 858: centre of the helmet in the source
oy = H - cut.height + 10

# colour match: pull the teal shadows toward the warm background
arr = np.asarray(cut).astype(np.float32)
rgb, a = arr[..., :3], arr[..., 3:]
lum = rgb.mean(axis=2, keepdims=True)
warm = np.array([1.18, 0.86, 0.78], dtype=np.float32)
rgb = rgb * 0.55 + (lum * warm) * 0.45
rgb = rgb * np.array([1.05, 0.95, 0.90])
cut = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), "RGBA")

# rim light from the lava (left): the outer edge of the silhouette, stronger on the left
alpha = cut.getchannel("A")
inner = alpha.filter(ImageFilter.MinFilter(7))
edge = ImageChops.subtract(alpha, inner).filter(ImageFilter.GaussianBlur(3))
xr_ = np.linspace(1.0, 0.0, cut.width)                    # lava is on the left
xr_ = np.clip((xr_ - 0.35) / 0.65, 0, 1) ** 1.5
ramp = Image.fromarray((np.repeat(xr_[None, :], cut.height, axis=0) * 255).astype(np.uint8), "L")
edge = ImageChops.multiply(edge, ramp)
rim = Image.new("RGBA", cut.size, (255, 120, 50, 0))
rim.putalpha(edge.point(lambda v: min(255, int(v * 1.2))))
# broad warm spill on the left half of the figure
spill_a = ImageChops.multiply(alpha, ramp.point(lambda v: int(v * 0.22)))
spill = Image.new("RGBA", cut.size, (200, 60, 25, 0))
spill.putalpha(spill_a)

layer = Image.new("RGBA", (W, H))
layer.alpha_composite(cut, (ox, oy))
rim_layer = Image.new("RGBA", (W, H))
rim_layer.alpha_composite(spill, (ox, oy))
rim_layer.alpha_composite(rim, (ox, oy))

# a soft contact glow so he sits in the haze, not on top of it
glow = Image.new("L", (W, H))
glow.paste(alpha.filter(ImageFilter.GaussianBlur(40)), (ox, oy))
haze = Image.new("RGBA", (W, H), (120, 30, 15, 0))
haze.putalpha(glow.point(lambda v: int(v * 0.35)))

comp = bg.convert("RGBA")
comp.alpha_composite(haze)
comp.alpha_composite(layer)
comp = Image.alpha_composite(comp, rim_layer)

# embers drifting in front
random.seed(7)
emb = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(emb)
fig = layer.getchannel("A")
placed, on_fig = 0, 0
while placed < 11:                     # a handful around him, and just a few on him
    x, y = random.uniform(0, W), random.uniform(0, H)
    if fig.getpixel((int(x), int(y))) > 10:
        if on_fig >= 5:
            continue
        on_fig += 1
    placed += 1
    r = random.choice([1.2, 1.6, 2.2, 3])
    c = random.choice([(255, 140, 50), (255, 90, 30), (255, 190, 90)])
    d.ellipse((x - r, y - r, x + r, y + r), fill=c + (random.randint(150, 255),))
emb = Image.alpha_composite(emb.filter(ImageFilter.GaussianBlur(2)), emb)
comp.alpha_composite(emb)

# bottom haze to blend the cut-off bust into the scene
fade = Image.linear_gradient("L").resize((W, 220))
bottom = Image.new("RGBA", (W, 220), (60, 12, 8, 0))
bottom.putalpha(fade.point(lambda v: int(v * 0.55)))
comp.alpha_composite(bottom, (0, H - 220))

comp.convert("RGB").save(OUT)
print("saved", OUT)
