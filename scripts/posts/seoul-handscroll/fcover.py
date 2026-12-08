"""Layout F: the painting alone, full-bleed, with the title (owner option, see NOTES.md).
Writes img/posts/20261210/cover-title-F{1,2,3}.jpg and F?t (typeset alternative)."""
import sys
import numpy as np
import pyvips
from PIL import Image
import title as T

TIF = "/home/bzantium/project/seoul-scroll/.cache/scroll8k.tif"
# crop box in 8K scroll px (16:9), scrim edge, title position (x, y, width) on the 1600x900 cover
F = {
    "F1": dict(box=(60300, 0, 19342, 10880), scrim=("top", 0.78, 0.45), title=(560, 22, 760)),
    "F2": dict(box=(74300, 8700, 3700, 2081), scrim=("left", 0.80, 0.60), title=(30, 80, 640)),
    "F3": dict(box=(35600, 3300, 8800, 4950), scrim=("top", 0.80, 0.45), title=(420, 18, 760)),
}


def painting(box):
    x, y, w, h = box
    im = pyvips.Image.new_from_file(TIF).crop(x, y, w, h).resize(1600 / w)
    a = np.ndarray(buffer=im.write_to_memory(), dtype=np.uint8, shape=(im.height, im.width, im.bands))[..., :3]
    return Image.fromarray(a).resize((1600, 900), Image.LANCZOS).convert("RGBA")


def scrim(img, edge, alpha, reach):
    """Soft black gradient from one edge, fading out over `reach` of the frame."""
    w, h = img.size
    n = h if edge == "top" else w
    t = np.clip(1 - np.arange(n) / (reach * n), 0, 1) ** 1.6 * alpha * 255
    m = np.repeat(t[:, None], w, 1) if edge == "top" else np.repeat(t[None, :], h, 0)
    layer = Image.new("RGBA", img.size, (8, 8, 10, 0))
    layer.putalpha(Image.fromarray(m.astype(np.uint8)))
    return Image.alpha_composite(img, layer)


def make(name, typeset=False):
    c = F[name]
    img = scrim(painting(c["box"]), *c["scrim"])
    x, y, w = c["title"]
    if typeset:
        return T.var_a(img, x=x + 60, y=y + 30)
    return T.var_c(img, x=x, y=y, w=w, solid=True)


COVER_BOX = (58800, 0, 19342, 10880)  # the chosen cover: F1, no text, tower near the left third


def clean():
    """The published cover: F1 painting only, no title, no scrim (owner pick, see NOTES.md)."""
    return painting(COVER_BOX)


if __name__ == "__main__":
    if "--cover" in sys.argv:
        clean().convert("RGB").save(T.OUT / "cover.jpg", quality=90)
        print(T.OUT / "cover.jpg"); sys.exit()
    for n in sys.argv[1:] or ["F1", "F2", "F3"]:
        ts = n.endswith("t")
        make(n.rstrip("t"), ts).convert("RGB").save(T.OUT / f"cover-title-{n}.jpg", quality=90)
        print(n)
