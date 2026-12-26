<!--
  Default template: a new post or an update to a published post.
  Skill, site or workflow change: open the PR with ?template=change.md, or replace this body
  with .github/PULL_REQUEST_TEMPLATE/change.md.
  Fill every line. Write "not yet" instead of deleting a line you have not checked.
-->

## Post

<!-- Title, then the post's point in one sentence, as a reader would retell it. -->

- **Title:**
- **Point:**
- **Publish:** YYYY-MM-DD 09:00 KST <!-- the front matter date; the Publish workflow puts it live then -->
- **Type:** new post / update to a published post <!-- an update keeps the URL and slug -->

## Companion repo and links

- **Repo:** bzantium/<repo> <!-- private until publication / public / none -->
- **Links that 404 until the repo is public:** <!-- none / which -->
- **Links to other posts:** <!-- none / which post, and whether it is live -->

## Checklist

- [ ] Front matter: `title`, `subtitle`, `description`, `date`, `image`, `thumb`, `image_alt`, `tags`
- [ ] Cover has no words; `thumb.jpg` made from it
- [ ] Every figure has light and dark PNGs, rendered from scripts, with alt text that states the finding
- [ ] No middots or em dashes; every number traces to a run in the companion repo
- [ ] Preview checked on desktop and phone width (390 px), light and dark
- [ ] `build` and `preview` checks pass; the `review` comment is answered or fixed

## Reviews

<!-- What reviewed the draft and what changed: draft rounds, fresh readers, repo review. "none" is a valid answer. -->

## Before merging

<!-- Keep the lines that apply. Merging before the date is safe: the site hides the post until then. -->

- Do not merge before the companion repo is public.
- Merge after <post or PR> is merged.
