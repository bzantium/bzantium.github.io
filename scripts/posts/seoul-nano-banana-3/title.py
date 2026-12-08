"""Title variants on the cover bases (owner override: this post's cover carries the title
"Gemini Nano Banana 3"; see NOTES.md). Run cover.py --bases first.
  A  Playfair Display Black, gold foil gradient + soft glow
  B  hierarchy: GEMINI small tracked caps, "Nano Banana 3" huge in Instrument Serif
  C  Nano Banana 3's own gold brush lettering (lettering/gold-brush.jpg), screen-blended
  D  Nano Banana 3's title slip on paper (lettering/title-slip.jpg)
  E / E0  layout E with / without window ticks, title in the best treatment
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
BASE, FONTS, LET = HERE / "base", HERE / "fonts", HERE / "lettering"
OUT = HERE.parents[2] / "img/posts/20261210"
GOLD = ((247, 222, 150), (214, 170, 84), (150, 108, 46))


def font(name, size, var=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def gold_fill(mask):
    """Vertical three-stop gold gradient through the mask, plus faint grain like foil."""
    w, h = mask.size
    t = np.linspace(0, 1, h)[:, None]
    a, b, c = (np.array(g, float) for g in GOLD)
    top = a + (b - a) * np.clip(t * 2, 0, 1)
    col = np.where(t < 0.5, top, b + (c - b) * np.clip(t * 2 - 1, 0, 1))
    col = np.repeat(col[:, None, :], w, axis=1).reshape(h, w, 3)
    col += np.random.default_rng(3).normal(0, 6, (h, w, 1))
    rgb = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    return Image.merge("RGBA", (*rgb.split(), mask))


def glow(img, mask, color=(214, 170, 84), radius=18, strength=0.35):
    g = mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength))
    layer = Image.new("RGBA", img.size, color + (0,))
    layer.putalpha(g)
    return Image.alpha_composite(img, layer)


def text_mask(size, lines):
    """lines: (text, font, x, y, tracking)."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for txt, f, x, y, tr in lines:
        if not tr:
            d.text((x, y), txt, font=f, fill=255)
            continue
        for ch in txt:
            d.text((x, y), ch, font=f, fill=255)
            x += d.textlength(ch, font=f) + tr
    return m


def base(name):
    return Image.open(BASE / f"{name}.png").convert("RGBA")


def var_a(img, x=96, y=450):
    m = text_mask(img.size, [("Gemini", font("PlayfairDisplay.ttf", 80, "Black"), x, y, 0),
                             ("Nano Banana 3", font("PlayfairDisplay.ttf", 104, "Black"), x - 4, y + 92, 0)])
    img = glow(img, m)
    return Image.alpha_composite(img, gold_fill(m))


def var_b(img, x=100, y=420, big=150):
    small = font("PlayfairDisplay.ttf", 34, "Bold")
    m_small = text_mask(img.size, [("GEMINI", small, x + 6, y, 14)])
    m_big = text_mask(img.size, [("Nano", font("InstrumentSerif.ttf", big), x, y + 40, 0),
                                 ("Banana 3", font("InstrumentSerif.ttf", big), x, y + 40 + int(big * 0.92), 0)])
    img = glow(img, m_big, color=(245, 236, 214), radius=22, strength=0.18)
    cream = Image.new("RGBA", img.size, (246, 239, 222, 0)); cream.putalpha(m_big)
    img = Image.alpha_composite(img, cream)
    return Image.alpha_composite(img, gold_fill(m_small))


def lettering(path, box_w, crop_pad=40, thr=40):
    """Cut the lettering out of its black ground: bbox on brightness, alpha = brightness."""
    im = Image.open(path).convert("RGB")
    g = np.asarray(im.convert("L"))
    ys, xs = np.where(g > thr)
    im = im.crop((max(xs.min() - crop_pad, 0), max(ys.min() - crop_pad, 0),
                  min(xs.max() + crop_pad, im.width), min(ys.max() + crop_pad, im.height)))
    im = im.resize((box_w, round(im.height * box_w / im.width)), Image.LANCZOS)
    return im


def var_c(img, x=70, y=430, w=800, solid=False):
    let = lettering(LET / "gold-brush.jpg", w)
    a = np.asarray(let.convert("L"), float)
    alpha = Image.fromarray(np.clip((a - 18) * (4.0 if solid else 1.6), 0, 255).astype(np.uint8))
    if solid:  # over a painting: opaque strokes and a soft dark halo under them
        halo = _place_mask(img.size, alpha, x + 3, y + 5).filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 1.1)))
        dark = Image.new("RGBA", img.size, (6, 6, 8, 0)); dark.putalpha(halo)
        img = Image.alpha_composite(img, dark)
    rgba = let.convert("RGBA"); rgba.putalpha(alpha)
    img = glow(img, Image.new("L", img.size, 0) if False else _place_mask(img.size, alpha, x, y),
               radius=20, strength=0.25)
    img.alpha_composite(rgba, (x, y))
    return img


def _place_mask(size, alpha, x, y):
    m = Image.new("L", size, 0); m.paste(alpha, (x, y)); return m


def var_d(img, x=70, y=520, w=810):
    let = lettering(LET / "title-slip.jpg", w, crop_pad=4, thr=70)
    g = np.asarray(let.convert("L"), float)
    alpha = Image.fromarray(np.clip((g - 30) * 4, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    rgba = let.convert("RGBA"); rgba.putalpha(alpha)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sm = _place_mask(img.size, alpha, x + 10, y + 14).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))
    shadow.putalpha(sm)
    img = Image.alpha_composite(img, shadow)
    img.alpha_composite(rgba, (x, y))
    return img


VARIANTS = {
    "A": lambda: var_a(base("A")),
    "B": lambda: var_b(base("A")),
    "C": lambda: var_c(base("A")),
    "D": lambda: var_d(base("A")),
    "E": lambda: var_c(base("E"), x=40, y=520, w=820),
    "E0": lambda: var_c(base("E0"), x=40, y=520, w=820),
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(VARIANTS)
    for n in names:
        VARIANTS[n]().convert("RGB").save(OUT / f"cover-title-{n}.jpg", quality=90)
        print(n)
