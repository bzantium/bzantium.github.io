"""Stills for the combined post: the walk sheet on a checkerboard, and a before/after strip of two fixes.
usage: uv run --with pillow python stills.py <seoul-scroll dir> <seoul-scroll-alive dir>"""
import sys
from PIL import Image, ImageDraw
S, A = sys.argv[1], sys.argv[2]
O = "img/posts/20261210/"

# 1. the 8-frame walk sheet as shipped (restyled variant d), on a checkerboard so the alpha shows
sh = Image.open(A + "/out/m3/gen/walk_d.png").convert("RGBA")
bg = Image.new("RGBA", sh.size, (226, 226, 226, 255)); d = ImageDraw.Draw(bg); s = 34
for y in range(0, sh.size[1], s):
    for x in range(0, sh.size[0], s):
        if (x // s + y // s) % 2: d.rectangle([x, y, x + s - 1, y + s - 1], fill=(246, 246, 246, 255))
bg.alpha_composite(sh); im = bg.convert("RGB"); im.thumbnail((1600, 1600), Image.LANCZOS)
im.save(O + "sheet.jpg", quality=84, optimize=True, progressive=True); print("sheet", im.size)

# 2. fixes: a market figure refined (people pass), and a fake signature removed
ppl = Image.open(S + "/out/pilot/sheets/w08_people_before_after.jpg").convert("RGB")
W, H = ppl.size
row = ppl.crop((0, int(H * 0.79), int(W * 0.665), H))          # bottom row: three before/after pairs, keep two
pairs = [row.crop((0, 0, row.size[0] // 2 - 4, row.size[1])), row.crop((row.size[0] // 2 + 4, 0, row.size[0], row.size[1]))]
sig = Image.open(S + "/out/signatures/removed_v1/sigS13_before_after.jpg").convert("RGB")
pairs.append(sig)
w = 1200
def fit(im): return im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
parts = [fit(p) for p in pairs]
gap = 14; out = Image.new("RGB", (w, sum(p.size[1] for p in parts) + gap * (len(parts) - 1)), (255, 255, 255))
y = 0
for p in parts: out.paste(p, (0, y)); y += p.size[1] + gap
out.save(O + "fixes.jpg", quality=84, optimize=True, progressive=True); print("fixes", out.size)

# 3. hunt (provisional until the curated clip): four secrets that passed the blind check, cut from the QA strip
st = Image.open(A + "/out/secret_qa/strip_final_v2.jpg").convert("RGB")
cw = st.size[0] // 5; ch = round(st.size[1] * 280 / 670)        # image part of each top-row cell
tiles = [st.crop((i * cw, 0, (i + 1) * cw, ch)) for i in (0, 1, 2, 3)]
t = 600; g = 12; hu = Image.new("RGB", (2 * t + g, 2 * t + g), (255, 255, 255))
for k, im in enumerate(tiles):
    hu.paste(im.resize((t, t), Image.LANCZOS), ((k % 2) * (t + g), (k // 2) * (t + g)))
hu.save(O + "hunt.jpg", quality=84, optimize=True, progressive=True); print("hunt", hu.size)
