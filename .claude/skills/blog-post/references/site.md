# Site mechanics

## File and URL

- `_posts/YYYY-MM-DD-<slug>.md`. The URL is `/posts/<slug>/`, so the title can change after
  sharing, but the file name cannot (add `redirect_from` if it must).
- Images go in `img/posts/YYYYMMDD/` with descriptive names.

## Front matter

```yaml
---
title: "The finding, the question or the claim"
subtitle: "The specifics: model, hardware, software"
description: "One sentence with the one or two concrete findings, for cards and link previews."
date: 2026-12-01 15:00:00 +0900
image: /img/posts/20261201/cover.png
image_alt: "What the cover shows"
hide_cover: true      # optional: keep the cover for cards and previews but not above the post
tags: [TPU, JAX]
---
```

- **title:** see `references/structure.md`.
- **description:** about 160 characters or less, so link previews and search results don't cut
  it. Lead with the concrete finding. The two earlier posts run longer (180 and 240 characters);
  new posts should not copy that.
- **tags:** reuse existing tags first (`grep -h '^tags' _posts/*.md`), in the same spelling and
  case (TPU, JAX, vLLM, MoE, TorchTPU, Keras ...). Three to five per post. Add a new tag only for a
  topic the post is mainly about.
- **date:** with `+0900`.

The `date` must not be later than the time the post is built. GitHub Pages skips future-dated
posts (`future: false`), so the URL returns 404 with no error, and local `jekyll serve` hides it
too unless you pass `--future`.

Other supported keys: `image_caption`, `toc: true`, `math: true`, `comments: true`, `noindex`,
`redirect_from`.

## Cover image

- 1600x900 PNG (16:9), used for the post header, cards on the home page and link previews.
- A post about an event or a place may use a photo from it (processed like any other photo
  below). Every other post uses a drawn cover.
- **Draw the post's one idea**, not the post's topic in general and not a chart screenshot. No
  third-party logos. Ask: what single picture would make a reader who only sees the card get the
  point?
- **Use plotkit's covers** (v0.3.0 or later; the `plotkit` skill's Covers section): eight layouts
  in `examples/covers.py` (`panel`, `hero_number`, `split`, `field`, `blueprint`, `isometric`,
  `macro`, `type_only`) and seven surfaces (`night`, `ink`, `paper`, `mint`, `blueprint`,
  `indigo`, `signal`). Pick the layout from the idea: a number the reader will repeat →
  `hero_number`; two ways of doing one thing → `split`; a part taken apart → `blueprint`; layers
  or memory → `isometric`; a single big measurement → `macro`; a failure or one word →
  `type_only`; a change across a whole system → `field`; one mechanism in a few cards → `panel`.
- **Vary it across posts.** Look at the latest covers on the home page first, and don't reuse
  the previous post's layout or surface. The look stays one blog through plotkit's fonts and
  colors, not through one layout.
- Draw it with code so it can be redrawn: `analysis/cover.py` in the companion repo, or
  `scripts/posts/<slug>/cover.py` in the blog repo when there is none.
- One PNG, no dark pair: the front matter `image:` takes a single file.
- Compose with balanced margins and keep text 8 units (80 px) from the edges, where cards and
  previews may crop.
- Keep it simple, but not empty: when a cover looks bare, draw a fuller picture, don't add words.
- Show the same cover above the post as on cards and previews, even when it repeats the title.
  `hide_cover: true` hides it above the post; use it only when the user asks.
- Show the user two or three candidates that differ in layout and surface, on one
  `pk.contact_sheet` (its thumbnail row shows how each reads as a card). `image_alt` describes
  what is drawn.

## Photos

Copy originals out of Downloads into their own folder first. Fix rotation, shrink the long side to
1600 px, and drop EXIF (GPS included):

```python
from PIL import Image, ImageOps
src_im = Image.open(src)
icc = src_im.info.get("icc_profile")          # keep the color profile (iPhone photos are Display P3)
im = ImageOps.exif_transpose(src_im).convert("RGB")
im.thumbnail((1600, 1600))
im.save(dst, "JPEG", quality=82, optimize=True, progressive=True, icc_profile=icc)  # no exif= drops EXIF
print(im.size)                                 # use these as width and height in the markup
```

HEIC files need `pillow-heif` (`from pillow_heif import register_heif_opener; register_heif_opener()`).

```html
<figure class="photo">
  <img src="/img/posts/YYYYMMDD/name.jpg" alt="..." width="<w>" height="<h>" loading="lazy">
  <figcaption>...</figcaption>
</figure>
```

- `width` and `height` are the real size after resizing (4:3 is 1600x1200, 16:9 is 1600x900), so
  the page doesn't shift as the photo loads.
- Portrait: `class="photo portrait"` (e.g. `width="1200" height="1600"`).
- Two side by side: wrap the two `img` in `<div class="pair">` (stacks on phones).
- Photos inside `figure.photo` zoom on click.

## Charts and diagrams (light and dark)

```html
<span class="only-light"><img src="/img/posts/YYYYMMDD/name.png" alt="<finding>" loading="lazy"></span><span class="only-dark"><img src="/img/posts/YYYYMMDD/name-dark.png" alt="<finding>" loading="lazy"></span>
```

Keep it on one line so Markdown doesn't wrap it in a paragraph break.

## Animations

When change over time is the point (a schedule, a queue, data making round trips, two strategies
racing), a short looping animation can replace a before/after pair. Render it with plotkit's
`pk.animate` (the `plotkit` skill's Animations section has the rules: the last frame is the figure,
one clock, 4 to 10 seconds, schematic says so) and its design rules: the diagram's own parts
fill, draw on or light up in eased beats, with no dots or sprites flying over it, in the companion repo's `analysis/animations.py`,
and copy `name.{png,mp4,webm}` and `name-dark.{png,mp4,webm}` to `img/posts/YYYYMMDD/`. Embed it
with the include, on its own line:

```liquid
{% include anim.html src="/img/posts/YYYYMMDD/name" alt="<what the last frame shows>" %}
```

The include writes a muted, looping `<video>` per theme with the last frame as the poster. The
site's script plays only the visible one while it is on screen; readers who ask for reduced motion
get the poster with controls. Use at most one or two per post, where the motion explains something
a still can't. Don't use GIF: it is several times larger and loses colors. Covers stay still PNGs.

## Local preview

Port 4000. On this Mac, Homebrew Ruby 4 can't install the `github-pages` gem, so use a separate
Gemfile in the scratchpad:

```ruby
source "https://rubygems.org"
gem "jekyll", "3.10.0"
gem "liquid", "4.0.4"
gem "kramdown-parser-gfm"
gem "rouge"
gem "webrick"; gem "csv"; gem "base64"; gem "bigdecimal"; gem "logger"
group :jekyll_plugins do
  gem "jekyll-feed"; gem "jekyll-sitemap"; gem "jekyll-seo-tag"; gem "jekyll-redirect-from"
end
```

```bash
export PATH=/opt/homebrew/opt/ruby/bin:$PATH BUNDLE_GEMFILE=<scratch>/gem/Gemfile BUNDLE_PATH=<scratch>/bundle
bundle install
cd <repo>   # the blog checkout; -s . must be the repo root, not the scratchpad
bundle exec jekyll serve -s . -d <scratch>/site --port 4000 --livereload
```

On Linux without sudo (e.g. WSL Ubuntu), take Ruby from conda-forge into a scratch environment;
the same Gemfile then works with the bundler that ships with that Ruby. No conda yet: install
[Miniforge](https://github.com/conda-forge/miniforge) into `$HOME` (no sudo needed).
`--override-channels` keeps a Miniconda install from asking to accept its default channel's terms.

```bash
conda create -y -p <scratch>/rubyenv --override-channels -c conda-forge ruby=3.3 compilers make
export PATH=<scratch>/rubyenv/bin:$PATH BUNDLE_GEMFILE=<scratch>/gem/Gemfile BUNDLE_PATH=<scratch>/bundle
bundle install
cd <repo>   # the blog checkout; -s . must be the repo root, not the scratchpad
bundle exec jekyll serve -s . -d <scratch>/site --port 4000 --livereload
```

Restart after changing `_config.yml`. Stop the server when the user is done ("서버 내려줘").

## Branch, PR, merge

```bash
git checkout -b post-<slug>
git push -u origin post-<slug>
gh pr create --base main
gh pr checks <n> --watch
gh pr merge <n> --merge --delete-branch   # only after the user says to merge
```

- Commits are signed through the 1Password SSH agent. If signing fails, ask the user to unlock or
  approve in 1Password, then retry.
- Run `/code-review` on the PR and fix every finding, small ones included.
- GitHub Pages deploys main within 1-2 minutes. CSS and JS have cache-busting query strings; if the
  live page looks stale, a hard reload (⌘⇧R) fixes it.
