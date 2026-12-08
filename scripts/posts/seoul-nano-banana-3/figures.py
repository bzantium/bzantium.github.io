"""Figures for the Seoul handscroll post.

Reads the project's outputs read-only from ~/project/seoul-scroll (windows, sign fixes, the
stitched pyramidal TIFF) and writes light and dark PNGs to img/posts/20261210/.

    uv run --with "plotkit @ git+https://github.com/bzantium/plotkit@v0.4.0" \
        --with pillow --with numpy --with "pyvips[binary]" python scripts/posts/seoul-nano-banana-3/figures.py
"""

from __future__ import annotations

import functools
import pathlib

import numpy as np
import plotkit as pk
import pyvips
from matplotlib.patches import ConnectionPatch, Rectangle
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SRC = pathlib.Path.home() / "project/seoul-scroll"
WIN = SRC / "out/win"
TIF = SRC / ".cache/scroll8k.tif"
OUT = pathlib.Path(__file__).resolve().parents[3] / "img/posts/20261210"

W8, H8 = 87048, 10880  # final scroll, px
STRIDE8, OV2 = 4496, 406  # window stride at 8K, overlap at 2K


@functools.cache
def tif_crop(x, y, w, h, out_w):
    im = pyvips.Image.new_from_file(str(TIF)).crop(x, y, w, h).resize(out_w / w)
    return np.ndarray(buffer=im.write_to_memory(), dtype=np.uint8,
                      shape=(im.height, im.width, im.bands))[..., :3]


@functools.cache
def png(path, box=None, size=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    if size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im)


def board(w_in, h_in, title, subtitle):
    """A plotkit canvas plus a full-figure overlay in pixel units (200 dpi)."""
    fig, _ = pk.canvas((w_in, h_in), title=title, subtitle=subtitle)
    W, H = w_in * 200, h_in * 200
    ov = fig.add_axes((0, 0, 1, 1), zorder=10)
    ov.set_xlim(0, W)
    ov.set_ylim(H, 0)  # y grows downward, like an image
    ov.axis("off")
    ov.patch.set_alpha(0)
    return fig, ov, W, H


def place(fig, img, x, y, w, h, W, H):
    """Put an image at pixel box (x, y from the top-left)."""
    a = fig.add_axes((x / W, 1 - (y + h) / H, w / W, h / H), zorder=5)
    a.imshow(img, aspect="auto", interpolation="lanczos")
    a.axis("off")
    return a


def frame(ov, x, y, w, h, color, lw=2.0, z=12):
    ov.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor=color, lw=pk.fs(lw), zorder=z))


def text(ov, x, y, s, size=9.5, color=None, weight="normal", **kw):
    t = pk.current()
    kw.setdefault("va", "top")
    ov.text(x, y, s, fontsize=pk.fs(size), color=color or t.ink, weight=weight, zorder=13, **kw)


# ---------------------------------------------------------------- 1. zoom (opening)
def zoom():
    t = pk.current()
    fig, ov, W, H = board(9, 6.3, "From the whole day down to one lost-cat poster",
                          "The same image at three zoom levels: the full scroll, the dawn bakery "
                          "street, and the poster on its wall")
    x0, y0 = 20, 150
    sw = W - 40
    sh = round(sw * H8 / W8)
    place(fig, tif_crop(0, 0, W8, H8, sw * 2)[:, :], x0, y0, sw, sh, W, H)
    # region 1: the dawn bakery street (lower part of window 1), region 2: the poster
    r1 = (4496, 5100, 6120, 5440)
    r2 = (8416, 8480, 2080, 1680)
    s = sw / W8
    frame(ov, x0 + r1[0] * s, y0 + r1[1] * s, r1[2] * s, r1[3] * s, t.orange)
    ph = 690
    py = y0 + sh + 120
    w1 = round(ph * r1[2] / r1[3])
    w2 = round(ph * r2[2] / r2[3])
    gap = (W - 40 - w1 - w2)
    ax1, ax2 = 20, 20 + w1 + gap
    place(fig, tif_crop(*r1, w1 * 2), ax1, py, w1, ph, W, H)
    place(fig, tif_crop(*r2, w2 * 2), ax2, py, w2, ph, W, H)
    frame(ov, ax1, py, w1, ph, t.orange)
    frame(ov, ax2, py, w2, ph, t.blue)
    k = w1 / r1[2]
    bx, by = ax1 + (r2[0] - r1[0]) * k, py + (r2[1] - r1[1]) * k
    frame(ov, bx, by, r2[2] * k, r2[3] * k, t.blue)
    for (xa, ya), (xb, yb), c in [
        ((x0 + r1[0] * s, y0 + (r1[1] + r1[3]) * s), (ax1, py), t.orange),
        ((x0 + (r1[0] + r1[2]) * s, y0 + (r1[1] + r1[3]) * s), (ax1 + w1, py), t.orange),
        ((bx + r2[2] * k, by), (ax2, py), t.blue),
        ((bx + r2[2] * k, by + r2[3] * k), (ax2, py + ph), t.blue),
    ]:
        ov.plot([xa, xb], [ya, yb], color=c, lw=pk.fs(1.0), zorder=11)
    text(ov, W - 20, y0 + sh + 20, "the whole scroll, dawn on the left, night on the right",
         size=8.5, color=t.ink2, ha="right")
    text(ov, ax1, py + ph + 18, "dawn: the bakery street", size=8.5, color=t.ink2)
    text(ov, ax2, py + ph + 18, "the poster for Cheese, and a saucer of milk", size=8.5,
         color=t.ink2)
    return fig


# ---------------------------------------------------------------- 2. pipeline
def pipeline():
    t = pk.current()
    fig, ov, W, H = board(9, 6.5, "Paint the layout once, then refine it window by window",
                          "How the scroll was built, from one 8:1 master to a deep-zoom viewer")
    # step 1: the master with its 19 windows
    text(ov, 20, 160, "1  One master painting fixes the whole layout", 10.5, weight="bold")
    mx, my, mw = 20, 215, W - 40
    mh = round(mw / 8)
    place(fig, png(SRC / "out/master/ink2_4K.png", None, (mw * 2, mh * 2)), mx, my, mw, mh, W, H)
    s = mw / W8
    for i in range(19):
        x = mx + i * STRIDE8 * s
        w = 6120 * s
        yb = my + mh + 14 + (i % 2) * 12
        c = t.orange if i == 5 else t.ink2
        ov.plot([x, x, x + w, x + w], [yb - 6, yb, yb, yb - 6], color=c,
                lw=pk.fs(1.6 if i == 5 else 0.9), zorder=12)
    frame(ov, mx + 5 * STRIDE8 * s, my, 6120 * s, mh, t.orange, lw=1.6)
    text(ov, mx, my + mh + 50, "19 overlapping windows, each cut from the master and repainted "
         "in detail", 8.5, color=t.ink2)

    # step 2: base, mask, refined for window 5
    y2 = 620
    text(ov, 20, y2 - 58, "2  Each window keeps its neighbour's pixels", 10.5, weight="bold")
    ph = 560
    pw = round(ph * 1530 / 2720)
    xs = [20, 20 + pw + 70, 20 + 2 * (pw + 70)]
    imgs = [WIN / "w05_base.png", WIN / "w05_mask.png", WIN / "w05.png"]
    labels = ["base: neighbour's edge\n+ master crop", "mask: black is kept,\nwhite is repainted",
              "refined window"]
    for x, p, lab in zip(xs, imgs, labels):
        place(fig, png(p, None, (pw * 2, ph * 2)), x, y2, pw, ph, W, H)
        frame(ov, x, y2, pw, ph, t.grid, lw=1.0)
        text(ov, x, y2 + ph + 14, lab, 8.5, color=t.ink2, linespacing=1.25)
    ovw = OV2 / 1530 * pw
    for x in (xs[0], xs[2]):
        frame(ov, x, y2, ovw, ph, t.blue, lw=1.6)
    for a, b in ((xs[0] + pw, xs[1]), (xs[1] + pw, xs[2])):
        ov.annotate("", xy=(b - 12, y2 + ph / 2), xytext=(a + 12, y2 + ph / 2), zorder=12,
                    arrowprops={"arrowstyle": "-|>", "color": t.ink2, "lw": pk.fs(1.2)})

    # steps 3 to 5
    cx = xs[2] + pw + 90
    cw = W - cx - 20
    steps = [
        ("3  Upscale 4x per side", "each 2K window becomes 8K;\nthe layout stays, brush and paper texture added"),
        ("4  Stitch with a feathered blend", "neighbours cross-fade inside the overlap,\nwhere both already agree"),
        ("5  Cut into deep-zoom tiles", "an image pyramid the phone\nloads a few tiles at a time"),
    ]
    yy = y2 - 10
    for i, (head, body) in enumerate(steps):
        y = yy + i * 205
        ov.add_patch(Rectangle((cx, y), cw, 175, facecolor=t.grid, edgecolor="none", alpha=0.45,
                               zorder=11))
        text(ov, cx + 24, y + 22, head, 10.5, weight="bold")
        text(ov, cx + 24, y + 72, body, 8.5, color=t.ink2, linespacing=1.3)
    return fig


# ---------------------------------------------------------------- 3. seams
SEAM_CROPS = {"w01": 390, "w02": 2280, "w07": 1150, "w08": 650}  # top y of each crop, 2K


def seams():
    t = pk.current()
    fig, ov, W, H = board(9, 7.05, "Where a repaint ignored its neighbour, the seam showed",
                          "Four window boundaries (tick). Top: first try. "
                          "Bottom: redone with both neighbours' edges locked")
    cw, ch = 300, 360  # crop at 2K, boundary in the middle
    dw = 420
    dh = round(dw * ch / cw)
    gap = (W - 40 - 4 * dw) / 3
    rows = [("first try", "_v1"), ("redone", "")]
    for j, (w, y) in enumerate(SEAM_CROPS.items()):
        x = 20 + j * (dw + gap)
        for i, (lab, suf) in enumerate(rows):
            yy = 250 + i * (dh + 110)
            box = (OV2 - cw // 2, y, OV2 + cw // 2, y + ch)
            place(fig, png(WIN / f"{w}{suf}.png", box, (dw * 2, dh * 2)), x, yy, dw, dh, W, H)
            bx = x + dw / 2
            c = t.orange if i == 0 else t.ink2
            ov.plot([bx, bx], [yy - 22, yy - 4], color=c, lw=pk.fs(2.0), zorder=12)
            ov.plot([bx, bx], [yy + dh + 4, yy + dh + 22], color=c, lw=pk.fs(2.0), zorder=12)
            if j == 0:
                text(ov, x, yy - 64, lab, 9.5, weight="bold", color=t.orange if i == 0 else t.ink)
        text(ov, x + dw, 250 - 64, f"window {int(w[1:])}", 8.5, color=t.ink2, ha="right")
    return fig


# ---------------------------------------------------------------- 4. signs
SIGN_ORIGIN = {"c5": (9685, 1479)}  # cluster crop origin in 2K scroll px (data/signfix_log.jsonl)
SIGN_CROPS = [
    ("c5", (60, 200, 1000, 740), "the market: garbled boards get the name of their trade"),
    ("c16", (420, 470, 1024, 760), "the palace gate: the first fix wrote \"tea house\"; the second gave it the gate's own name"),
]


def signs():
    t = pk.current()
    fig, ov, W, H = board(9, 6.5, "Garbled boards, repainted with the right names",
                          "Before (left) and after (right) a masked repaint of only the sign boxes")
    y = 170
    for c, box, cap in SIGN_CROPS:
        bw, bh = box[2] - box[0], box[3] - box[1]
        dw = (W - 40 - 30) / 2
        dh = round(dw * bh / bw)
        for i, suf in enumerate(("_base", "_final2k")):
            x = 20 + i * (dw + 30)
            if suf == "_final2k" and c in SIGN_ORIGIN:  # after: the final stitched scroll, as it is now
                ox, oy = SIGN_ORIGIN[c]
                im = tif_crop(4 * (ox + box[0]), 4 * (oy + box[1]), 4 * bw, 4 * bh, int(dw * 2))
            else:
                im = png(SRC / f"out/fix/signs/{c}{suf}.png", box, (int(dw * 2), dh * 2))
            place(fig, im, x, y, dw, dh, W, H)
        text(ov, 20, y + dh + 14, cap, 8.5, color=t.ink2)
        y += dh + 90
    return fig


# ---------------------------------------------------------------- 5. style drift
def drift():
    t = pk.current()
    fig, ov, W, H = board(9, 4.2, "The detail pass drifted from aged silk toward clean illustration",
                          "The noon market in the master (left) and in the final scroll (right)")
    x0, x1 = 33000, 50000
    dw = (W - 40 - 30) / 2
    dh = round(dw * H8 / (x1 - x0))
    m = png(SRC / "out/master/ink2_4K.png",
            (int(x0 * 11264 / W8), 0, int(x1 * 11264 / W8), 1408), (int(dw * 2), dh * 2))
    place(fig, m, 20, 170, dw, dh, W, H)
    place(fig, tif_crop(x0, 0, x1 - x0, H8, int(dw * 2)), 20 + dw + 30, 170, dw, dh, W, H)
    text(ov, 20, 170 + dh + 14, "master: ink and light colour on yellowed silk", 8.5, color=t.ink2)
    text(ov, 20 + dw + 30, 170 + dh + 14, "final: cooler paper, crisper lines, more people",
         8.5, color=t.ink2)
    return fig


# ---------------------------------------------------------------- 6. the two threads
THREADS = [
    ("lost", (8200, 8300, 2400, 2000), "dawn: the poster for Cheese at the bakery"),
    ("found", (75200, 8550, 2400, 2000), "night: Cheese found, under a poster on a pole"),
    ("balloon", (12600, 7800, 2400, 2000), "morning: the balloon slips away at the bus stop"),
    ("tower", (60968, 300, 2400, 2000), "sunset: caught on N Seoul Tower's antenna"),
]


def threads():
    t = pk.current()
    fig, ov, W, H = board(9, 10.0, "Two stories that cross the day",
                          "Where each thread starts and ends on the scroll (top), and the four scenes")
    sw = W - 40
    sh = round(sw * H8 / W8)
    y0 = 150
    place(fig, tif_crop(0, 0, W8, H8, sw * 2), 20, y0, sw, sh, W, H)
    s = sw / W8
    cols = (t.orange, t.orange, t.blue, t.blue)
    for (_, (x, y, w, h), _), c in zip(THREADS, cols):
        frame(ov, 20 + x * s, y0 + y * s, w * s, h * s, c, lw=1.6)
    dw = (W - 40 - 30) / 2
    dh = round(dw * 2000 / 2400)
    yy = y0 + sh + 40
    for k, ((_, box, cap), c) in enumerate(zip(THREADS, cols)):
        x = 20 + (k % 2) * (dw + 30)
        y = yy + (k // 2) * (dh + 70)
        place(fig, tif_crop(*box, int(dw * 2)), x, y, dw, dh, W, H)
        frame(ov, x, y, dw, dh, c, lw=2.0)
        text(ov, x, y + dh + 12, cap, 8.5, color=t.ink2)
    return fig


# ---------------------------------------------------------------- 7. the day in two rows
def day():
    t = pk.current()
    fig, ov, W, H = board(9, 5.85, "One continuous day, from dawn to night",
                          "The whole scroll in two rows: dawn to the noon shower, then the afternoon river to night")
    half = W8 // 2
    sw = W - 40
    sh = round(sw * H8 / half)
    for r in range(2):
        y = 150 + r * (sh + 60)
        place(fig, tif_crop(r * half, 0, half, H8, sw * 2), 20, y, sw, sh, W, H)
    labels = [(0.02, 0, "dawn"), (0.70, 0, "noon shower"), (0.02, 1, "afternoon on the Han"),
              (0.55, 1, "sunset at Namsan"), (0.86, 1, "night")]
    for fx, r, lab in labels:
        text(ov, 20 + fx * sw, 150 + r * (sh + 60) + sh + 10, lab, 8.5, color=t.ink2)
    return fig


# ---------------------------------------------------------------- 8. signs as they read now
def signs8k():
    t = pk.current()
    fig, ov, W, H = board(9, 4.0, "Close up, the signs read",
                          "Gwanghwamun's name board and the noon market, from the final 8K scroll")
    dw = (W - 40 - 30) / 2
    dh = round(dw * 2000 / 3200)
    for k, (box, cap) in enumerate([((17000, 4500, 3200, 2000), "the palace gate's board, 光化門 in the original"),
                                    ((39400, 7100, 3200, 2000), "the market in the rain: a snack bar and a fruit shop")]):
        x = 20 + k * (dw + 30)
        place(fig, tif_crop(*box, int(dw * 2)), x, 160, dw, dh, W, H)
        text(ov, x, 160 + dh + 12, cap.replace(", 光化門 in the original", ""), 8.5, color=t.ink2)
    return fig


# ---------------------------------------------------------------- 9. rain, 10. night
def rain():
    t = pk.current()
    fig, ov, W, H = board(9, 6.6, "A shower at noon, painted into the market",
                          "Rain streaks, wet awnings, steam and umbrellas, from the final 8K scroll")
    dw = W - 40
    box = (34000, 3000, 10000, 6000)
    dh = round(dw * box[3] / box[2])
    place(fig, tif_crop(*box, int(dw * 2)), 20, 160, dw, dh, W, H)
    return fig


def night():
    t = pk.current()
    fig, ov, W, H = board(9, 5.4, "Night: neon on the street, lights on the river",
                          "Two scenes from the night end, from the final 8K scroll")
    dw = (W - 40 - 30) / 2
    for k, (box, cap) in enumerate([((64000, 4500, 6380, 6380), "the karaoke street under its signs"),
                                    ((80300, 3600, 6380, 6380), "the river at night, lights reflected in the water")]):
        x = 20 + k * (dw + 30)
        place(fig, tif_crop(*box, int(dw * 2)), x, 160, dw, dw, W, H)
        text(ov, x, 160 + dw + 12, cap, 8.5, color=t.ink2)
    return fig


ALT = {
    "rain": "The noon market in the rain: grey streaks over the rooftops, steam rising from food "
            "stalls, wet striped awnings, scooters and umbrellas, and boards such as 시장분식, "
            "과일가게 and 대박분식.",
    "night": "Two night scenes: a karaoke street lit by vertical neon signs and orange food tents, "
             "and the river with apartment lights and street lamps reflected in the water, a "
             "train crossing the bridge.",
    "signs8k": "Two close-ups from the final scroll: Gwanghwamun's dark name board with 光化門 in "
               "gold, and two market boards that read 시장분식 (market snack bar) and 과일가게 "
               "(fruit shop) over awnings wet with rain.",
    "threads": "The full scroll with four boxes, and the four scenes: at dawn a lost-cat poster "
               "for Cheese outside the bakery, at night a girl crouching with Cheese under another "
               "poster on a pole; in the morning a yellow balloon slipping away at a bus stop, at sunset the "
               "balloon caught on N Seoul Tower's antenna.",
    "day": "The whole scroll in two rows: blue dawn over the palace, morning towers along the "
           "Cheonggyecheon, a grey rain shower over the noon market, the golden Han River, a red "
           "sunset behind Namsan Tower and a moonlit river at night.",
    "zoom": "The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a "
            "close-up of that street's where a lost-cat poster for Cheese leans on a crate beside a "
            "saucer of milk.",
    "pipeline": "Five steps: an 8:1 master painting split into 19 overlapping windows; each "
                "window's base carries its finished neighbour's edge, a mask keeps that edge "
                "and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles.",
    "seams": "Four window boundaries before and after the redo: on the first try a mountain "
             "ridge and a building break along a vertical line, and a cloud and a rainy sky "
             "change tone there; redone with both edges kept, the line is gone.",
    "signs": "Two before and after pairs: market boards that read as nonsense become the names of "
             "their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's "
             "own name board in Chinese characters.",
    "drift": "The noon market in the master is warm and yellowed like old silk; in the final "
             "scroll the same scene is cooler, crisper and busier.",
}


if __name__ == "__main__":
    import sys

    names = sys.argv[1:] or list(ALT)
    for n in names:
        r = pk.render_both(globals()[n], n, OUT, alt=ALT[n])
        for path in r.paths:  # photographic figures: JPEG is a tenth of the PNG's size
            path = pathlib.Path(path)
            Image.open(path).convert("RGB").save(path.with_suffix(".jpg"), quality=84,
                                                 optimize=True, progressive=True)
            path.unlink()
            print(path.with_suffix(".jpg"))
