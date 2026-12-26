# Site mechanics

## Contents

- File and URL (and editing a published post)
- Front matter
- Cover image
- Photos
- Charts and diagrams (light and dark)
- Animations
- Shareable preview
- Local preview (macOS, Linux)
- Branch, PR, merge

## File and URL

- `_posts/YYYY-MM-DD-<slug>.md`. The URL is `/posts/<slug>/`, so the title can change after
  sharing, but never rename a shared post's file; if it is unavoidable, add `redirect_from`.
- Images go in `img/posts/YYYYMMDD/` with descriptive names.
- Editing a published post: `*Updated <Month Year>: ...*` at the top, and "Update:" on later
  changes.

## Front matter

```yaml
---
title: "The finding, the question or the claim"
subtitle: "The specifics: model, hardware, software"
description: "One sentence with the one or two concrete findings, for cards and link previews."
date: 2026-12-01 15:00:00 +0900
image: /img/posts/20261201/cover.png
thumb: /img/posts/20261201/thumb.jpg   # written by scripts/thumbs.py (see Cover image)
image_alt: "What the cover shows"
hide_cover: true      # optional: keep the cover for cards and previews but not above the post
tags: [TPU, JAX]
---
```

- **description:** about 160 characters or less so previews don't cut it, leading with the
  concrete finding (two early posts run longer; don't copy them).
- **tags:** three to five, reusing existing ones in the same spelling and case
  (`grep -h '^tags' _posts/*.md`: TPU, JAX, vLLM, MoE, TorchTPU, Keras ...). A new tag only for a
  topic the post is mainly about.
- **date:** with `+0900`. GitHub Pages skips future-dated posts (`future: false`), so the URL
  404s until the date, and local `jekyll serve` hides it unless you pass `--future`. To schedule a
  post, merge it with a later date: the Publish workflow (`.github/workflows/publish.yml`) checks
  every hour at :05 and rebuilds the site once the date has passed, so it goes live within about
  an hour of its date. The Markdown and images are public in the repository as soon as they merge.

Other supported keys: `image_caption`, `toc: true`, `math: true`, `comments: true`, `noindex`,
`redirect_from`.

## Cover image

1600x900 PNG (16:9), used for the post header, home-page cards and link previews. A post about an
event or a place may use a photo from it (processed as below); every other post gets a drawn cover.
Draw one for a new post, or for an existing post only when the user asks.

- **No words on the cover** (F10). The title already sits next to the cover everywhere (above the
  post, beside a card, under a LinkedIn or Slack preview), and the owner wants the picture alone to
  carry the idea. So the cover has no title, subtitle, blog name, message line, caption or labels.
  The only lettering allowed is lettering that belongs to a drawn object and that the object can't
  be recognized without (a word written on a prop, the face of a dial), at most a word or two, and
  none is better. If the picture needs words to be understood, draw a clearer picture.
- **Draw the post's one idea** (F6), a picture of the story's idea rather than a comparison of
  numbers, as a relation ("1 program against 438", "300 of 8,192 tokens do work"): the real object
  in real proportions where it fits, one accent element carrying the difference. Not the topic in
  general, not a chart screenshot, no third-party logos. When it looks bare, draw a fuller picture
  rather than adding words.
- **Follow plotkit's Covers section** (the `plotkit` skill, v0.4.0 or later): the layouts in
  `examples/covers.py`, picture ideas by kind of relation, the surfaces, composing without any
  text, and the checks (swap, title, picture, card, caption).
- **Three candidates** (F6). Write five or six one-line picture ideas that go beyond the user's
  first suggestion, draw the three that differ most in layout and surface, and don't reuse the
  latest post's layout or surface (check the home page). The background color and palette differ
  from the previous 2 posts' covers (look at them on the home page or in `img/posts/`). Show them
  on one `pk.contact_sheet(..., title="<the post's title>")`, which marks them A, B, C and shows
  each as a card with the title under it; give one line per candidate and recommend one. Also put
  the full-size candidates on a small page the user can open from their own machine. Keep the
  unchosen ones in the same folder as the chosen one.
- Draw it with code: `analysis/cover.py` in the companion repo, or `scripts/posts/<slug>/cover.py`
  in the blog repo when there is none. One PNG, no dark pair (`image:` takes a single file).
  Balanced margins; keep the key element at least 8 units (80 px) from the edges, where cards may crop.
- The same cover shows above the post and on cards. `hide_cover: true` only when the user asks.
  Older covers with titles on them stay unless the user asks for a new one.
- `image_alt` describes what is drawn.
- **Thumbnail.** Once the cover is set in `image:` (and again whenever it changes), run
  `uv run scripts/thumbs.py _posts/<file>.md`. It writes `thumb.jpg` (320x180, about 20 KB) next
  to the cover and adds `thumb:` to the front matter; the /posts and /tags lists show it. Commit
  both. A post without `thumb:` falls back to the full cover there, so a missing thumbnail only
  costs page weight. One cover folder per post, or the script stops (both would want the same
  `thumb.jpg`).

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

When change over time is the point (a schedule, a queue, two strategies racing), one short
looping animation can replace a before/after pair. Render it with plotkit's `pk.animate` (its
Animations section has the rules) in the companion repo's `analysis/animations.py`, and copy
`name.{png,mp4,webm}` and `name-dark.{png,mp4,webm}` to `img/posts/YYYYMMDD/`. Embed it on its own
line:

```liquid
{% include anim.html src="/img/posts/YYYYMMDD/name" alt="<what the last frame shows>" %}
```

The include writes a muted, looping `<video>` per theme with the last frame as the poster (reduced
motion gets the poster with controls). At most one or two per post, only where motion explains
what a still can't. No GIF (larger, loses colors). Covers stay still PNGs.

## Shareable preview

To look at a draft away from localhost, or at a merged post whose date hasn't come yet, run
`scripts/preview.sh <branch>` (or `scripts/preview.sh` on `main`). It builds the ref with
`--future` and puts it on a Cloudflare Worker through the local `wrangler login`:

- `main`: https://bzantium-preview.bzantium-lab.workers.dev (every post, scheduled ones included)
- a branch: https://<branch>-bzantium-preview.bzantium-lab.workers.dev

The `Preview` workflow (`.github/workflows/preview.yml`) does the same on GitHub: every push to
`main` redeploys the main preview, and every pull request from a branch of this repository gets its
branch URL (shown in the run summary). It needs the repository secrets `CLOUDFLARE_API_TOKEN`
(Workers Scripts: Edit) and `CLOUDFLARE_ACCOUNT_ID`; run the script by hand for a branch without a PR.

Pages there carry `X-Robots-Tag: noindex`, and canonical links point at bzantium.github.io. The
URL is unlisted, not private: anyone who has it can open it, so don't put anything there that
must not be read before launch.

## Local preview

Port 4000. On macOS, Homebrew Ruby 4 can't install the `github-pages` gem, so use a separate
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

On Linux without sudo (e.g. WSL Ubuntu), take Ruby from conda-forge into a scratch environment
(no conda yet: install [Miniforge](https://github.com/conda-forge/miniforge) into `$HOME`);
`--override-channels` keeps Miniconda from asking to accept its default channel's terms.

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
gh pr create --base main --body-file <scratch>/pr_body.md
gh pr checks <n> --watch
gh pr merge <n> --merge --delete-branch   # only after the user says to merge
```

- The PR body is `.github/pull_request_template.md` for a post, or
  `.github/PULL_REQUEST_TEMPLATE/change.md` for a skill, site or workflow change, with every line
  filled in. Write it to `<scratch>/pr_body.md`; `--body-file` skips GitHub's template, so copy it
  yourself. Write "not yet" rather than leave a line out, and drop the HTML comments.
- Commits are signed through the 1Password SSH agent; if signing fails, ask the user to unlock or
  approve in 1Password, then retry.
- GitHub Pages deploys main within 1-2 minutes. CSS and JS have cache-busting query strings; if the
  live page looks stale, a hard reload (⌘⇧R) fixes it.
