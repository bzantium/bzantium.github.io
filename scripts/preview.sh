#!/usr/bin/env bash
# Build a ref of the blog with future-dated posts included and put it on the preview
# site, a Cloudflare Worker serving static files (bzantium-preview.*.workers.dev).
# Uses the local `wrangler login` (OAuth); no API token is needed.
#
#   scripts/preview.sh            # main: what the site will look like once every post's date passes
#   scripts/preview.sh <branch>   # a draft branch, at its own preview URL
#
# Prints the preview URL. The URL is unlisted, not private: anyone with it can open it. Every page is served with X-Robots-Tag: noindex, and the
# canonical links still point at bzantium.github.io.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
ref=${1:-$(git -C "$repo" branch --show-current)}
if [ -z "$ref" ]; then
  echo "usage: scripts/preview.sh <branch>   (no current branch to default to)" >&2
  exit 2
fi
wrangler=(npx --yes wrangler@4.170.0)
project=bzantium-preview
alias=$(printf "%s" "$ref" | tr -c "a-zA-Z0-9-" "-" | tr "A-Z" "a-z" | sed "s/^-*//; s/-*$//" | cut -c1-28)
work=$(mktemp -d)
trap 'git -C "$repo" worktree remove --force "$work/src" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT

git -C "$repo" fetch -q origin 2>/dev/null || true
rev=$ref; git -C "$repo" rev-parse -q --verify "origin/$ref" >/dev/null && rev="origin/$ref"
git -C "$repo" worktree add -q --detach "$work/src" "$rev"
(cd "$work/src" && BUNDLE_PATH="${BUNDLE_PATH:-$HOME/.cache/blog-bundle}" JEKYLL_ENV=production \
  conda run -n jekyll bundle exec jekyll build --future --quiet --destination "$work/site")
printf '/*\n  X-Robots-Tag: noindex\n' > "$work/site/_headers"

# Run wrangler from the temp dir so its .wrangler/ cache never lands in the repo.
cd "$work"
if [ "$ref" = main ]; then
  out=$("${wrangler[@]}" deploy --assets site --name "$project" --compatibility-date 2026-12-01 2>&1) || { echo "$out" >&2; exit 1; }
else
  out=$("${wrangler[@]}" versions upload --assets site --name "$project" --compatibility-date 2026-12-01 \
        --preview-alias "$alias" 2>&1) || { echo "$out" >&2; exit 1; }
fi
url=$(printf '%s\n' "$out" | grep -Eo 'https://[a-z0-9.-]+\.workers\.dev' | tail -1)
if [ -z "$url" ]; then
  echo "$out" >&2
  echo "preview.sh: wrangler printed no URL" >&2
  exit 1
fi
echo "$url"
