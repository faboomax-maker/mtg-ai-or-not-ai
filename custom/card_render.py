"""Compose an M15 card from the Full Magic Pack assets, finished with the repo's own code.

Runs without Magic Set Editor (Linux, macOS, Windows): it reproduces the magic-m15-altered
style with Pillow: same frame, crown, node, transform symbols, P/T box, stamp, mana
symbols and fonts, at the style's positions. Font sizes are MSE points at 96 dpi (x4/3)
and line pitch 0.98 em, measured on the repo's own MSE renders. Rules text size is
chosen by render_mse.pick_size over render_mse.SIZE_STEPS; the set symbol and the
collector line come from render_mse.symbol_images / paste_symbol / draw_info.
"""
import os
import re
import sys

import numpy as np
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "pipeline"))
import render_mse as R  # noqa: E402

MSE = Path(os.environ.get("MSE_DIR", REPO / "mse"))       # Full Magic Pack, see custom/README.md
D = MSE / "data"
MOD = D / "magic-modules.mse-include"
FONTS = MSE / "Magic - Fonts"
LARGE = D / "magic-mana-large.mse-symbol-font"
SMALL = D / "magic-mana-small.mse-symbol-font"

K = 4
W, H = 375 * K, 523 * K
PT = 4 / 3
LH = {k: float(v) for k, v in R.LINE_HEIGHTS.items()}


def px(v: float) -> int:
    return round(v * K)


def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), round(size * PT * K))


def load(p: Path, size=None) -> Image.Image:
    im = Image.open(p).convert("RGBA")
    return im.resize(size, Image.LANCZOS) if size else im


# ---------------------------------------------------------------- mana symbols
HYBRID = {"U/B": "ub", "B/U": "ub", "B/R": "br", "R/B": "br", "R/W": "rw", "W/R": "rw"}


def mana_symbol(code: str, size: float, small: bool) -> Image.Image:
    """One symbol scaled like MSE: image px * size / image font size (x K)."""
    folder = SMALL if small else LARGE
    code = code.upper()
    if code in HYBRID:
        img, ifs = load(LARGE / f"mana_{HYBRID[code]}.png"), 145
    elif code.isdigit():
        img, ifs = load(folder / "mana_circle.png"), 135
        # digit in MPlantin at the symbol's own size (MSE: text font size 1, em ~1.12x the
        # circle), ink-centred on the grey disc, a hair right and low as on the repo renders
        light = img.convert("L").point(lambda v: 255 if v > 150 else 0)
        cx0, cy0, cx1, cy1 = light.getbbox()
        dia = cx1 - cx0
        f = ImageFont.truetype(str(FONTS / "mplantin.ttf"), round(dia * 1.12))
        l, t_, r, b = f.getbbox(code)
        # per-digit optical offsets (fractions of the circle): ink-centring alone leaves the 1
        # and the 4 looking right-heavy, the 3 sits a hair right on the repo renders
        dx = {"1": -0.03, "4": -0.025, "3": 0.04}.get(code, 0.0)
        cx, cy = (cx0 + cx1) / 2 + dia * dx, (cy0 + cy1) / 2 + dia * 0.02
        ImageDraw.Draw(img).text((cx - (l + r) / 2, cy - (t_ + b) / 2), code, font=f, fill="black")
    else:
        img, ifs = load(folder / f"mana_{code.lower()}.png"), 135
    if not small:   # a touch more drop shadow (down-left) than the pack's images carry
        sh = Image.new("RGBA", img.size)
        sh.putalpha(img.getchannel("A"))
        sh = sh.point(lambda v: v)  # keep alpha, black rgb
        base = Image.new("RGBA", (img.width, img.height + 6))
        base.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", img.size).split(), img.getchannel("A"))), (-4, 6))
        base.alpha_composite(img, (0, 0))
        img = base
    s = size / ifs * K * (0.84 if small else 1.0)   # in-text symbols sit a bit under the x-line size
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)


def cost_codes(cost: str) -> list[str]:
    return re.findall(r"\{([^}]+)\}", cost)


def fit_text(card: Image.Image, text: str, f: ImageFont.FreeTypeFont, x: int, baseline: int, width: int) -> None:
    """Draw at full height; if too wide, squeeze horizontally (as printed cards do), down to
    80 %, and only then reduce the size."""
    while f.getlength(text) * 0.80 > width:
        f = ImageFont.truetype(f.path, f.size - 1)
    w = f.getlength(text)
    if w <= width:
        ImageDraw.Draw(card).text((x, baseline), text, font=f, fill="black", anchor="ls")
        return
    asc, desc = f.getmetrics()
    layer = Image.new("RGBA", (int(w) + 4, asc + desc + 4))
    ImageDraw.Draw(layer).text((0, asc + 2), text, font=f, fill="black", anchor="ls")
    layer = layer.resize((width, layer.height), Image.LANCZOS)
    card.alpha_composite(layer, (x, baseline - asc - 2))


# ---------------------------------------------------------------- two-colour gold frames
def horizontal(left: Image.Image, right: Image.Image) -> Image.Image:
    """MSE horizontal hybrid: left colour, right colour, smooth change across the middle."""
    x = np.linspace(0, 1, left.width, dtype=np.float32)
    t_ = np.clip((x - 0.3) / 0.4, 0, 1)
    t_ = t_ * t_ * (3 - 2 * t_)
    m = Image.fromarray((np.repeat(t_[None, :], left.height, axis=0) * 255).astype(np.uint8), "L")
    return Image.composite(right, left, m)


def blended_frame(colors: list[str]) -> Image.Image:
    """Gold card whose light parts (pinlines, art border, text box) are the two-colour gradient:
    MSE color_background in 'multicolor' mode with multicolor_blend_card.png as the mask."""
    folder = MOD / "cards/375 m15 simple"
    gold = load(folder / "mcard.jpg", (W, H))
    grad = horizontal(load(folder / f"{colors[0]}card.jpg", (W, H)), load(folder / f"{colors[1]}card.jpg", (W, H)))
    mask = Image.open(folder / "multicolor_blend_card.png").convert("L").resize((W, H), Image.LANCZOS)
    return Image.composite(grad, gold, mask)


def blended_crown(colors: list[str]) -> Image.Image:
    folder = MOD / "crowns/375"
    return horizontal(load(folder / f"{colors[0]}crown.png", (W, H)), load(folder / f"{colors[1]}crown.png", (W, H)))


# ---------------------------------------------------------------- DFC pieces
def transform_symbol(face: str, color: str, kind: str = "modal") -> Image.Image:
    """Background + rim + icon of the DFC symbol: 'modal' (MDFC) or 'normal' (transform, triangles)."""
    base = MOD / "symbols"
    if kind == "modal":
        folder, rim_shape, icon_shape = f"modal {face}", f"modal {face}", f"modal {face}"
    else:
        folder, rim_shape, icon_shape = "normal", "normal", f"{face} triangle"
    bg = load(base / "background/colored" / folder / f"{color}.png")
    rim_tex = load(base / "rim/texture" / folder / f"{color}.png")
    rim_mask = load(base / "rim/shape" / f"{rim_shape}.png").getchannel("A")
    icon_tex = load(base / "icon/texture" / folder / f"{color}.png")
    icon_mask = load(base / "icon/shape" / f"{icon_shape}.png").getchannel("A")
    out = bg.copy()
    rim = rim_tex.copy()
    rim.putalpha(rim_mask)
    out.alpha_composite(rim)
    icon = icon_tex.copy()
    icon.putalpha(icon_mask)
    out.alpha_composite(icon)
    return out.resize((px(43), px(43)), Image.LANCZOS)


def color_indicator(colors: list[str]) -> Image.Image:
    """Colour indicator dot (indicators/<c>identity.png); two colours split left/right."""
    size = px(17)
    imgs = [load(MOD / "indicators" / f"{c}identity.png", (size, size)) for c in colors]
    out = imgs[0].copy()
    if len(imgs) == 2:
        out.paste(imgs[1].crop((size // 2, 0, size, size)), (size // 2, 0))
        mask = Image.new("L", (size, size))
        ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
        alpha = ImageChops.multiply(out.getchannel("A"), mask)
        out.putalpha(alpha)
    return out


# ---------------------------------------------------------------- rules text
LEFT, RIGHT = 29 + 6, 29 + 314 - 4
TOP, BOTTOM = 330, 481          # 327 + 3 px of air under the type line
FLAVOR_BAR = Image.open(MOD / "separators/flavor bar.png").convert("RGBA")


def tokens(para: str, italic: bool):
    """Words and {symbols}; text between *stars* is italic (ability words)."""
    out = []
    for i, chunk in enumerate(re.split(r"\*", para)):
        it = italic or (i % 2 == 1)
        for word in chunk.split(" "):
            if not word:
                continue
            parts = re.split(r"(\{[^}]+\})", word)
            out.append([(p, it) for p in parts if p])
    return out


def word_width(word, size, fonts) -> float:
    w = 0.0
    for piece, it in word:
        if piece.startswith("{"):
            w += mana_symbol(piece[1:-1], size, True).width + px(0.5)
        else:
            w += fonts[it].getlength(piece)
    return w


def layout(paras, flavor, size):
    fonts = {False: font("mplantin.ttf", size), True: font("mplantinit.ttf", size)}
    em = size * PT
    soft = em * 0.98
    hard, line = soft * LH["hard"] / LH["soft"], soft * LH["line"] / LH["soft"]
    space = fonts[False].getlength(" ")
    rows, y, bar = [], em * 0.72, None
    blocks = [(p, False, hard) for p in paras] + \
             [(p, True, line if i == 0 else soft) for i, p in enumerate(flavor)]
    for i, (para, it, gap) in enumerate(blocks):
        if i:
            if it and bar is None:
                bar = y + em * 0.25 + (gap - soft) / 2
            y += gap
        cur, cur_w = [], 0.0
        for word in tokens(para, it):
            ww = word_width(word, size, fonts)
            if cur and cur_w + space + ww > px(RIGHT - LEFT):
                rows.append((cur, y))
                y += soft
                cur, cur_w = [], 0.0
            cur.append(word)
            cur_w += (space if len(cur) > 1 else 0) + ww
        rows.append((cur, y))
    return fonts, rows, bar, y + em * 0.28


def draw_rows(card, fonts, rows, bar, top, size):
    d = ImageDraw.Draw(card)
    space = fonts[False].getlength(" ")
    for words, y in rows:
        x = px(LEFT)
        base = px(top + y)
        for j, word in enumerate(words):
            if j:
                x += space
            for piece, it in word:
                if piece.startswith("{"):
                    sym = mana_symbol(piece[1:-1], size, True)
                    card.alpha_composite(sym, (round(x), round(base - sym.height * 0.86)))
                    x += sym.width + px(0.5)
                else:
                    d.text((x, base), piece, font=fonts[it], fill="black", anchor="ls")
                    x += fonts[it].getlength(piece)
    if bar is not None:
        b = FLAVOR_BAR.resize((W, round(24 * H / 1039)), Image.LANCZOS)
        card.alpha_composite(b, (0, round(px(top + bar) - b.height / 2)))


# ---------------------------------------------------------------- the card
def render(c: dict, out: Path, work: Path, symbol_mask: Image.Image) -> None:
    work.mkdir(parents=True, exist_ok=True)
    card = Image.new("RGBA", (W, H))

    # frame and art (image box 29,59 316x231)
    if c.get("blend"):
        card.alpha_composite(blended_frame(c["blend"]))
    else:
        card.alpha_composite(load(MOD / f"cards/375 m15 simple/{c['frame']}card.jpg", (W, H)))
    art = Image.open(c["art"]).convert("RGB")
    pad = c.get("pad_top", 0)
    if pad:   # extend a dark, even top edge upward: mirrored strip, heavily blurred
        from PIL import ImageFilter
        strip = art.crop((0, 0, art.width, pad)).transpose(Image.FLIP_TOP_BOTTOM)
        strip = strip.filter(ImageFilter.GaussianBlur(25))
        ext = Image.new("RGB", (art.width, art.height + pad))
        ext.paste(strip, (0, 0))
        ext.paste(art, (0, pad))
        seam = Image.linear_gradient("L").resize((art.width, 40))
        ext.paste(art.crop((0, 0, art.width, 40)), (0, pad), seam)
        art = ext
    bw, bh = px(316), px(231)
    x0, y0, cw = c["crop"]                       # left, top, width in source pixels
    ch = round(cw * bh / bw)
    art = art.crop((x0, y0, x0 + cw, y0 + ch)).resize((bw, bh), Image.LANCZOS)
    if c.get("grade"):   # pull the art toward the frame colour: tinted luminance blend
        tint, amount = c["grade"]
        a = np.asarray(art, np.float32)
        lum = a.mean(axis=2, keepdims=True) / 255.0
        toned = lum * np.array(tint, np.float32) * 2.0
        toned = np.where(lum > 0.5, 255 - (1 - lum) * (255 - np.array(tint, np.float32)) * 2.0, toned)
        art = Image.fromarray(np.clip(a * (1 - amount) + toned * amount, 0, 255).astype(np.uint8), "RGB")
    card.paste(art, (px(29), px(59)))
    if c.get("legendary"):
        crown = blended_crown(c["blend"]) if c.get("blend") else load(MOD / f"crowns/375/{c['frame']}crown.png", (W, H))
        card.alpha_composite(crown)

    # DFC node + transformation symbol at 13,19 (43x43); name starts at 58
    name_left = 32
    if c.get("face"):
        kind = c.get("dfc", "modal")
        node_path = MOD / ("dfc/nodes/modal" if kind == "modal" else "dfc/nodes") / f"{c['frame']}.png"
        card.alpha_composite(load(node_path, (W, H)))
        card.alpha_composite(transform_symbol(c["face"], c["frame"], kind), (px(13), px(19)))
        name_left = 58
    d = ImageDraw.Draw(card)

    # casting cost: size 15, right edge 346, 2 px apart
    x = px(346)
    for code in reversed(cost_codes(c["cost"])):
        sym = mana_symbol(code, 15, False)
        x -= sym.width
        card.alpha_composite(sym, (x, round(px(29 + 23 / 2) - sym.height / 2)))
        x -= px(2)
    fit_text(card, c["name"], font("beleren-bold_P1.01.ttf", 16), px(name_left), px(47.5), x - px(name_left + 4))
    type_left = 32
    if c.get("indicator"):
        card.alpha_composite(color_indicator(c["indicator"]), (px(31), px(300)))
        type_left = 52
    fit_text(card, c["type"], font("beleren-bold_P1.01.ttf", 13), px(type_left), px(312.5), px(341 - type_left - 26))

    # P/T box, stamp, back face hint
    card.alpha_composite(load(MOD / f"pts/375 m15/{c['frame']}pt.png", (px(70), px(39))), (px(285), px(464)))
    # ink-centred on the plate's light face (x 292-355, y 469.5-493.3)
    ptf = font("beleren-bold_P1.01.ttf", 15)
    l, t_, r, b = ptf.getbbox(c["pt"], anchor="ls")
    cx, cy = px(323.3), px(480.0)
    d.text((cx - (l + r) / 2, cy - (t_ + b) / 2), c["pt"], font=ptf, fill="black", anchor="ls")
    card.alpha_composite(load(MOD / "stamps/backs/375 round/mstamp.png", (px(56), px(26))), (px(159), px(471)))
    oval = Image.new("L", (px(28), px(16)))
    ImageDraw.Draw(oval).ellipse((0, 0, oval.width - 1, oval.height - 1), fill=255)
    foil = R.gradient(oval.size, ("#8d8f94", "#f2f3f5", "#8d8f94")).convert("RGBA")
    foil.putalpha(oval)
    rim = Image.new("RGBA", (oval.width + px(2), oval.height + px(2)))
    ImageDraw.Draw(rim).ellipse((0, 0, rim.width - 1, rim.height - 1), fill=(40, 40, 40, 255))
    card.alpha_composite(rim, (px(187.5) - rim.width // 2, px(488.5) - rim.height // 2))
    card.alpha_composite(foil, (px(187.5) - foil.width // 2, px(488.5) - foil.height // 2))
    if c.get("hint"):
        hint_font = ImageFont.truetype(str(FONTS / "ModMatrix.ttf"), round(12 * PT * K))
        d.text((px(338), px(461)), c["hint"], font=hint_font, fill=(45, 45, 45),
               anchor="rs", stroke_width=px(0.6), stroke_fill="white")

    # rules text: candidates over SIZE_STEPS (with MSE's own shrink), then pick_size
    bottom = 464.5 if c.get("flag") else BOTTOM   # text may run down to the top of the modal flag (y 464)

    def collides(size):
        """Too tall for the box, or (DFC front) a line running into the back face hint."""
        fonts, rows, bar, height = layout(c["text"], c.get("flavor", []), size)
        if height > bottom - TOP - (1 if c.get("flag") else 4):
            return True
        if c.get("hint"):
            top = TOP + (bottom - TOP - height) / 2
            sp = fonts[False].getlength(" ")
            for words, y in rows:
                base = top + y
                w = sum(word_width(wd, size, fonts) for wd in words) + sp * (len(words) - 1)
                if base + size * PT * 0.28 > 449 and px(LEFT) + w > px(338 - 34):
                    return True
        return False

    def mse_fit(size):
        while collides(size) and size > 6:
            size -= 0.1
        return size

    for old in work.glob("*.png"):
        old.unlink()
    for k, size in enumerate(R.SIZE_STEPS):
        size = mse_fit(size)
        fonts, rows, bar, height = layout(c["text"], c.get("flavor", []), size)
        cand = card.copy()
        draw_rows(cand, fonts, rows, bar, TOP + (bottom - TOP - height) / 2, size)
        cand.save(work / f"{c['id']}__{k}.png")
    R.pick_size(work, {"id": c["id"], "name": c["name"], "type_line": c["type"],
                       "power": c["pt"].split("/")[0], "toughness": c["pt"].split("/")[1]})
    tmp = work / f"{c['id']}.png"

    # set symbol and collector line: the repo's code
    R.official_symbol_mask = lambda code, height=900: symbol_mask
    R.gaps_open = lambda *a, **k: False
    R.common_inverted = lambda *a, **k: False
    (work / "symbols").mkdir(exist_ok=True)
    symbols = R.symbol_images(c["set"].lower(), Path("unused"), None, work / "symbols")
    R.paste_symbol(tmp, symbols[c["rarity"]], dict(R.FRAMES["current"]))
    R.draw_info(tmp, MSE, c["number"], f"{c['set']} • EN", c.get("artist", ""))
    final = Image.open(tmp).convert("RGBA")
    if c.get("flag"):
        draw_flag(final, c["flag"])
    final.convert("RGB").save(out)


def draw_flag(card: Image.Image, f: dict) -> None:
    """Modal DFC flag (magic-modules reminders): other face's type and cost, bottom left."""
    variant = f["variant"]                                   # "dark" on the front, "light" on the back
    box = load(MOD / "reminders" / variant / f"{f['color']}.png", (px(170), px(24)))
    card.alpha_composite(box, (px(8), px(464)))
    color = "white" if variant == "dark" else "black"
    mid = px(464 + 12)
    x = px(160)
    for code in reversed(cost_codes(f["cost"])):
        sym = mana_symbol(code, 10, False)          # casting-cost symbols, with their shadow
        x -= sym.width
        card.alpha_composite(sym, (x, round(mid - sym.height / 2)))
        x -= px(1.5)
    tf = font("beleren-bold_P1.01.ttf", 10)
    ImageDraw.Draw(card).text((px(26), mid), f["type"], font=tf, fill=color, anchor="lm")


def death_star_mask(path: Path, tan: bool = False) -> Image.Image:
    """The coloured body of the symbol; its black lines become holes (filled black by the repo)."""
    src = Image.open(path).convert("RGB")
    src = src.resize((src.width * 4, src.height * 4), Image.LANCZOS)
    mask = Image.new("L", src.size)
    if tan:   # beige body and brown dish on a white, lightly hatched background
        keep = lambda r, g, b: r - b > 45 and r > 110
    else:     # orange body
        keep = lambda r, g, b: r > 170 and 60 < g < 190 and b < 120 and r - b > 120
    mask.putdata([255 if keep(r, g, b) else 0 for r, g, b in src.getdata()])
    mask = mask.crop(mask.getbbox())
    return mask.resize((round(900 * mask.width / mask.height), 900), Image.LANCZOS)
