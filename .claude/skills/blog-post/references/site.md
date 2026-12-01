# Site mechanics

## File and URL

- `_posts/YYYY-MM-DD-<slug>.md`. The URL is `/posts/<slug>/`, so the title can change after
  sharing, but the file name cannot (add `redirect_from` if it must).
- Images go in `img/posts/YYYYMMDD/` with descriptive names.

## Front matter

```yaml
---
title: "The Bottleneck Wasn't the Experts"
subtitle: "Serving Gemma 4 MoE on TPU v6e with vLLM-TorchTPU"
description: "One sentence with the 2-3 concrete findings, for cards and link previews."
date: 2026-11-29 15:00:00 +0900
image: /img/posts/20261130/cover.png
image_alt: "What the cover shows"
hide_cover: true      # optional: keep the cover for cards and previews but not above the post
tags: [TPU, vLLM, MoE]
---
```

Other supported keys: `image_caption`, `toc: true`, `math: true`, `comments: true`, `noindex`,
`redirect_from`.

## Photos

Copy originals out of Downloads into their own folder first. Fix rotation, shrink the long side to
1600 px, and drop EXIF (GPS included):

```python
from PIL import Image, ImageOps
im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
im.thumbnail((1600, 1600))
im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)  # no exif= drops EXIF
```

```html
<figure class="photo">
  <img src="/img/posts/YYYYMMDD/name.jpg" alt="..." width="1600" height="1200" loading="lazy">
  <figcaption>...</figcaption>
</figure>
```

- Portrait: `class="photo portrait"` and `width="1200" height="1600"`.
- Two side by side: wrap the two `img` in `<div class="pair">` (stacks on phones).
- Photos inside `figure.photo` zoom on click.

## Charts and diagrams (light and dark)

```html
<span class="only-light"><img src="/img/posts/YYYYMMDD/name.png" alt="<finding>" loading="lazy"></span><span class="only-dark"><img src="/img/posts/YYYYMMDD/name-dark.png" alt="<finding>" loading="lazy"></span>
```

Keep it on one line so Markdown doesn't wrap it in a paragraph break.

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
