# bzantium.github.io

Personal blog of Minho Ryu, built with Jekyll and hosted on GitHub Pages.

The theme is custom and has no Bootstrap or jQuery dependency. It includes:

- Light and dark mode that follows the system setting, with a manual toggle
- Pretendard and JetBrains Mono typography
- Post pages with a sticky table of contents, reading progress bar, code copy buttons, heading anchors, share links, and an author card
- SEO and Open Graph tags (`jekyll-seo-tag`), RSS (`jekyll-feed`), sitemap, and redirects for old URLs
- Optional Giscus comments and Google Analytics (see `_config.yml`)

## Writing a post

Create `_posts/YYYY-MM-DD-slug.md`:

```yaml
---
title: "Post title"
subtitle: "Optional subtitle"
description: "One or two sentences for cards and search results."
image: /img/posts/YYYYMMDD/cover.jpg   # optional cover / OG image
tags: [JAX, TPU]
math: true                              # optional, enables KaTeX
---
```

## Local development

```bash
bundle install
bundle exec jekyll serve
```

If you are on Ruby 3.4 or newer and `github-pages` fails to resolve, use Ruby 3.3 (for example via `rbenv` or `mise`).
