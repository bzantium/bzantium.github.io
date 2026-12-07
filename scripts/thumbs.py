# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Make the small cover thumbnail a post shows in the /posts and /tags lists.

For each post, reads `image:` from the front matter, writes `thumb.jpg` next to the cover
(320x180, a 16:9 center crop, JPEG quality 80, about 20 KB) and sets `thumb:` in the front
matter right after `image:`. Posts without a cover, or with only the site's default social
card, are skipped. Running it again rewrites the same file, so rerun it whenever a cover
changes.

Usage:
  uv run scripts/thumbs.py                       # every post in _posts/
  uv run scripts/thumbs.py _posts/2026-12-09-*.md  # only these posts
"""

import pathlib
import re
import sys

from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZE = (320, 180)
QUALITY = 80
NAME = "thumb.jpg"
FRONT = re.compile(r"\A---\n(.*?\n)---\n", re.S)


def og_default() -> str:
    m = re.search(r"^og_default:\s*(\S+)", (ROOT / "_config.yml").read_text(), re.M)
    return m.group(1).strip("'\"") if m else ""


def field(front: str, key: str) -> str | None:
    m = re.search(rf"^{key}:\s*(.+?)\s*$", front, re.M)
    return m.group(1).strip("'\"") if m else None


def make_thumb(src: pathlib.Path, dst: pathlib.Path) -> None:
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    im = ImageOps.fit(im.convert("RGB"), SIZE, Image.LANCZOS, centering=(0.5, 0.5))
    im.save(dst, "JPEG", quality=QUALITY, optimize=True, progressive=True)  # no exif= drops EXIF


def set_thumb(text: str, front: str, url: str) -> str:
    if re.search(r"^thumb:.*$", front, re.M):
        new = re.sub(r"^thumb:.*$", f"thumb: {url}", front, count=1, flags=re.M)
    else:
        new = re.sub(r"^(image:.*)$", rf"\1\nthumb: {url}", front, count=1, flags=re.M)
    return text.replace(front, new, 1)


def main(paths: list[str]) -> int:
    posts = [pathlib.Path(p).resolve() for p in paths] or sorted((ROOT / "_posts").glob("*.md"))
    default = og_default()
    seen: dict[str, pathlib.Path] = {}
    failed = False
    for post in posts:
        text = post.read_text()
        m = FRONT.match(text)
        image = field(m.group(1), "image") if m else None
        if not image or image == default or "://" in image:
            print(f"skip  {post.name}: no cover of its own")
            continue
        src = ROOT / image.lstrip("/")
        if not src.is_file():
            print(f"error {post.name}: cover {image} not found", file=sys.stderr)
            failed = True
            continue
        url = f"{image.rsplit('/', 1)[0]}/{NAME}"
        if url in seen and seen[url] != post:
            print(f"error {post.name}: {url} is already {seen[url].name}'s thumbnail; "
                  "give the covers their own folders", file=sys.stderr)
            failed = True
            continue
        seen[url] = post
        dst = src.parent / NAME
        make_thumb(src, dst)
        new = set_thumb(text, m.group(1), url)
        if new != text:
            post.write_text(new)
        print(f"ok    {post.name}: {url} ({dst.stat().st_size / 1024:.1f} KB)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
