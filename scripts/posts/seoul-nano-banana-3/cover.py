"""Cover candidates for the Seoul handscroll post, built from the painting itself.

Reads the stitched scroll (read-only) from ~/project/seoul-scroll/.cache/scroll8k.tif.
Writes img/posts/20261210/cover-{loupe,pieces,reunion}.jpg; cover.jpg is a copy of the pick.
"""

from __future__ import annotations

import pathlib

import numpy as np
import plotkit as pk
import pyvips
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

TIF = pathlib.Path.home() / "project/seoul-scroll/.cache/scroll8k.tif"
OUT = pathlib.Path(__file__).resolve().parents[3] / "img/posts/20261210"
W8, H8, STRIDE8 = 87048, 10880, 4496


def crop(x, y, w, h, out_w):
    im = pyvips.Image.new_from_file(str(TIF)).crop(x, y, w, h).resize(out_w / w)
    return np.ndarray(buffer=im.write_to_memory(), dtype=np.uint8,
                      shape=(im.height, im.width, im.bands))[..., :3]


def put(ax, img, x, y, w, h, z=3, clip=None):
    a = ax.imshow(img, extent=(x, x + w, y, y + h), zorder=z, interpolation="lanczos",
                  aspect="auto")
    if clip is not None:
        a.set_clip_path(clip)
    return a


def loupe(message=True):
    """A: the whole scroll on its rollers, one loupe on the night reunion."""
    fig, ax, s = pk.cover_canvas("ink")
    x0, w = 9, 142
    h = w * H8 / W8
    y0 = 60
    put(ax, crop(0, 0, W8, H8, 2720), x0, y0, w, h)
    for xr in (x0 - 2.2, x0 + w):  # wooden rollers
        ax.add_patch(FancyBboxPatch((xr, y0 - 2.5), 2.2, h + 5, boxstyle="round,pad=0,rounding_size=0.8",
                                    facecolor="#6b4a2b", edgecolor="none", zorder=4))
    # the spot on the strip and the loupe
    bx, bw = 74900, 2600
    by, bh = 8700, 2000
    sx = x0 + bx / W8 * w
    sy = y0 + (H8 - by - bh) / H8 * h
    ax.add_patch(Rectangle((sx, sy), bw / W8 * w, bh / H8 * h, fill=False, edgecolor=s.accent,
                           lw=1.6, zorder=6))
    cx, cy, r = 112, 31, 22
    circ = Circle((cx, cy), r, transform=ax.transData)
    side = 2 * r
    put(ax, crop(bx, by, bw, bh, 1000), cx - side * bw / bh / 2, cy - r, side * bw / bh, side,
        z=5, clip=circ)
    ax.add_patch(Circle((cx, cy), r, fill=False, edgecolor=s.accent, lw=3, zorder=7))
    for ex, ey in ((sx, sy), (sx + bw / W8 * w, sy)):
        ax.plot([ex, cx + (-0.75 if ex == sx else 0.75) * r], [ey, cy + 0.66 * r], color=s.accent,
                lw=1.0, zorder=6)
    if message:
        pk.cover_message(ax, s, 12, 33, "zoom in anywhere,\nit still holds up", size=24)
        pk.cover_label(ax, s, 12, 54, "dawn", color=s.ink2)
        pk.cover_label(ax, s, 148, 54, "night", color=s.ink2, ha="right")
    return fig


# E: the evening half of the scroll full-bleed on top, an inset of the reunion below.
E_SPAN = (55000, W8)      # scroll x range shown across the top half (sunset to night)
E_TOP = 1867              # scroll rows cut from the top so the street stays in frame
E_SRC = (75900, 9050, 1800, 1200)   # the inset's source region: girl, Cheese, the poster
E_INSET = (92, 4, 60, 40)           # inset box on the cover, units (x, y, w, h)


def evening(ticks=True):
    fig, ax, s = pk.cover_canvas("ink")
    x0, x1 = E_SPAN
    k = 160 / (x1 - x0)                       # units per scroll pixel on the strip
    hpx = min(round(45 / k), H8 - E_TOP)
    put(ax, crop(x0, E_TOP, x1 - x0, hpx, 1600), 0, 45, 160, 45, z=2)
    if ticks:                                 # window boundaries along the strip's foot
        for i in range(19):
            xb = i * STRIDE8
            if x0 < xb < x1:
                ax.plot([(xb - x0) * k] * 2, [45, 47.2], color="#f5f5f7", lw=1.2, alpha=0.75,
                        zorder=4, solid_capstyle="butt")
    bx, by, bw, bh = E_SRC
    mx, mw = (bx - x0) * k, bw * k
    my_top = 90 - (by - E_TOP) * k
    my, mh = my_top - bh * k, bh * k
    ix, iy, iw, ih = E_INSET
    line = "#f2efe6"
    # soft wedge from the marker to the inset, then the two edges
    from matplotlib.patches import Polygon
    ax.add_patch(Polygon([(mx, my), (mx + mw, my), (ix + iw, iy + ih), (ix, iy + ih)],
                         closed=True, facecolor=line, alpha=0.07, edgecolor="none", zorder=3))
    for (ax0, ay0), (ax1, ay1) in (((mx, my), (ix, iy + ih)), ((mx + mw, my), (ix + iw, iy + ih))):
        ax.plot([ax0, ax1], [ay0, ay1], color="#000000", lw=2.6, alpha=0.35, zorder=4)
        ax.plot([ax0, ax1], [ay0, ay1], color=line, lw=1.0, alpha=0.9, zorder=5)
    ax.add_patch(Rectangle((mx, my), mw, mh, fill=False, edgecolor=line, lw=1.6, zorder=6))
    put(ax, crop(bx, by, bw, bh, 1000), ix, iy, iw, ih, z=5)
    ax.add_patch(Rectangle((ix, iy), iw, ih, fill=False, edgecolor=line, lw=2.0, zorder=6))
    return fig


def pieces():
    """B: the scroll as window slices, apart on the left and joined on the right."""
    fig, ax, s = pk.cover_canvas("blueprint")
    pk.cover_grid(ax, s)
    th = 82  # tile height in units
    tw = th * STRIDE8 / H8
    first = 1  # start at window 1 so the left of the frame is the dawn city
    n = int(170 // tw) + 2
    y_base = -10
    x = -4
    for k in range(n):
        i = first + k
        if i >= 19:
            break
        apart = k < 4
        dy = (4.5, -3.5, 2.5, -1.5)[k] if apart else 0
        gap = (3.2 - 0.7 * k) if apart else 0
        img = crop(i * STRIDE8, 0, STRIDE8, H8, 300)
        put(ax, img, x, y_base + dy, tw, th, z=3)
        if apart:
            ax.add_patch(Rectangle((x, y_base + dy), tw, th, fill=False, edgecolor=s.ink, lw=1.0,
                                   zorder=4))
        x += tw + gap
    pk.cover_message(ax, s, 150, 81, "painted in pieces, seen as one", ha="right")
    return fig


def reunion():
    """C: a full-bleed crop of the night street where the lost cat is found."""
    fig, ax, s = pk.cover_canvas("night")
    put(ax, crop(74200, 8517, 4200, 2363, 1600), 0, 0, 160, 90, z=2)
    pk.cover_message(ax, s, 11, 80, "lost at dawn, found at night", box=True)
    return fig


if __name__ == "__main__":
    from PIL import Image

    import sys

    if "--bases" in sys.argv:  # text-free bases for the title variants (title.py)
        from PIL import Image
        for name, fn in (("A", lambda: loupe(message=False)), ("E", lambda: evening(True)),
                         ("E0", lambda: evening(False))):
            pk.save_cover(fn(), OUT.parent.parent.parent / "scripts/posts/seoul-nano-banana-3/base" / f"{name}.png")
        sys.exit()
    paths = []
    for name, fn in (("loupe", loupe), ("pieces", pieces), ("reunion", reunion)):
        png = pathlib.Path(pk.save_cover(fn(), OUT / f"cover-{name}.png"))
        jpg = png.with_suffix(".jpg")  # a painting, so JPEG: a tenth of the PNG's size
        Image.open(png).convert("RGB").save(jpg, quality=88, optimize=True, progressive=True)
        png.unlink()
        paths.append(str(jpg))
    sheet = pathlib.Path(__file__).resolve().parents[3].parent / "covers_sheet.png"
    pk.contact_sheet(paths, sheet, cols=3,
                     title="Painting a Gigapixel Seoul Handscroll with Nano Banana 3")
    print(paths, sheet)
