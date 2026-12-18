---
name: blog-post
description: Plans, writes, revises and publishes a post on bzantium.github.io (Jekyll, English body), and drafts the LinkedIn and X posts that announce it. Use when the user wants a new blog post, a draft from experiment results, notes or an event, a rewrite or restructure of an existing post, a new title, TL;DR or ending, figures or a cover for a post, a local preview, or the announcement text. Picks a narrative style from the material (investigation, optimization journey, explainer, comparison, benchmark report, claim and evidence, tutorial, postmortem, showcase) and holds the blog's style rules, front matter, cover rules, figure markup and publish flow.
---

# Writing a post for bzantium.github.io

The author is Minho Ryu (research scientist, Google Developer Expert in AI/ML, JAX and TPUs).
Posts are in **English**; talk to the user in **Korean**.

The post's shape comes from its material, not from earlier posts. Read one or two recent posts in
`_posts/` for the voice only.

| Reference | Read it when |
|---|---|
| `references/structure.md` | Step 2: picking the narrative style, headings, opening and ending, Try it yourself, series, title, the summary block (TL;DR and other forms) |
| `references/style.md` | Steps 3 and 5: voice, sentences, numbers, tables, figures, code, what to leave out; the pre-publish checklist before step 8 |
| `references/site.md` | Steps 4, 7, 8: front matter, tags, cover, figure/photo/animation markup, local preview, PR and merge |
| `references/announce.md` | Step 9: the LinkedIn and X posts and replies to comments |
| `references/owner-feedback.md` | Steps 3 and 5 and the checklist: the owner's corrections as rules (confirmed and candidate); add new feedback there |

The companion code repo (layout, measurement, results file, README, going public) is the
`research-repo` skill; charts and covers are the `plotkit` skill.

## Workflow

Steps run in order. Step 2 is a checkpoint: the user agrees on the shape before any prose. When
`research-post` runs the whole loop, its approved brief (Gate A) is the step 2 guideline. A
partial request (a title, a cover, an announcement, a fixed paragraph) runs only the steps it
needs; publishing (step 8) only when the user asks for it.

1. **Collect the material**: results files, logs, notes, photos, slides, links. Every number
   comes from a file you can point to (for experiments, the companion repo's `docs/results.md`).
   Every first-person experience or opinion comes from the user; never invent one.
2. **Guideline, then wait.** Write it in a scratch file (not the code repo), summarize it in
   Korean, ask only what the material can't answer (reader, the one sentence, I vs we, emphasis),
   then wait for the user's direction. It holds:
   - **Reader:** who, and what they already know.
   - **Promise:** the one sentence the reader should remember, and the lessons they reuse.
   - **Main thread:** the question or surprise that pulls the reader through.
   - **Narrative style:** the spine (plus at most one borrowed style), with why the material fits.
   - **Structure table:** part, section, job, rough length, following the style's arc.
   - **Title candidates:** 3-4, with a recommendation.
   - **Cover idea:** the relation the cover draws, as a picture with no words on it (`site.md`).
   - **Leave out**, and **one post or a series**.
3. **Draft** against the guideline, `style.md` and the confirmed rules in `owner-feedback.md`. Mark numbers that aren't final with
   `<!-- FINAL -->` and list them for the user.
4. **Figures.** One point per figure, light and dark PNGs, alt text that states the finding.
   Charts with plotkit in the companion repo's `analysis/plots.py`; a post with no companion repo
   keeps figure scripts in `scripts/posts/<slug>/` (Jekyll skips `scripts/`). Rendered files
   always go to `img/posts/YYYYMMDD/`. For a mechanism diagram plotkit doesn't cover, also load
   `dataviz` and use plotkit's colors and fonts. Cover, photos and animations: `site.md`.
5. **Revise in three passes**, after the figures are in so captions and alt text are revised too.
   Keep the passes separate and tell the user in Korean, in a few lines, what each changed. For a
   small edit (a title, summary block, ending, one paragraph), run only pass 1's claim check on the
   changed text.
   1. **Structure and sources.** Does the draft keep the promise and follow the structure table,
      and does each section earn its place? Then check every claim, captions and alt text
      included, against the material (results file, logs, the user's notes; the guideline is a
      plan, not evidence). Check what numbers are said to mean too: causes, comparisons,
      conditions, the order things were tried. Cut or soften what the material doesn't support,
      list what you couldn't trace, and list the claims resting on `<!-- FINAL -->` numbers.
   2. **Paragraphs and sentences** against `style.md`.
   3. **Fresh eyes.** Two subagents with no other context. The *reader* gets the post as a
      reader meets it: the rendered page from the local preview (cover, title, description,
      summary block, body, figures) and the guideline's Reader line, nothing else. It answers, in order:
      (a) from the cover and title alone, what does it expect the post to claim, and would it
      click; (b) after reading, the one thing it remembers, and whether that is the promise;
      (c) where it got lost; (d) where it started skimming, and whether the story turned into a
      list of numbers or side checks there; (e) whether the cover carries the point it remembered.
      The *checker* gets the draft and the material and reports where the text says more than
      the material shows. Both also get the confirmed rules' checks from `owner-feedback.md`
      ("What the reviewers check") and answer each. Fix what blocks the reader, overstates, or pulls the post off its
      promise (cut before adding); don't add sections or material because a reviewer asked a
      question. Then rebuild the preview and run a new *reader* (a fresh subagent, never the same
      one) on the revised page; repeat until a reader says it reads straight through and its
      remembered point is the promise, at most 3 readers. Tell the user what you left and why; a
      finding is never dropped because the user approved that wording earlier: bring it to them
      with a recommendation (`owner-feedback.md` F5).
6. **Verify.** Run every code block, and the Try it yourself commands if there are any, as
   written (TPU commands on real hardware, or say in the post what wasn't run). Numbers match the
   results file; links resolve. When a `<!-- FINAL -->` number changes, recheck the claims on it.
7. **Preview** on localhost:4000, or at a shareable URL with `scripts/preview.sh <branch>` (`site.md`), give the user the URL, check light, dark and phone
   width.
8. **Review and publish.** Go through `style.md`'s pre-publish checklist, then branch, commit, PR,
   one `/code-review` run, and fix every finding. **Merge only when the user says so** ("리뷰 후 머지"
   means review, fix, then merge).
9. **Announce.** Draft the LinkedIn and X posts (`announce.md`), each in a plain code block. The user posts
   them; never post for them.

## Rules that cost a rewrite

These came from the user's corrections. The full ledger, with newer rules (openings, motive,
struggle story, endings, covers) and candidates, is `references/owner-feedback.md`; record new
feedback there.

- No "·" (middle dot) and no em dash (—) anywhere: posts, captions, PRs, READMEs.
- A post is a story, not a changelog: lead with the question (and the surprise), explain the
  mechanism with a picture, keep the real dead ends; contributions are the ending, not the
  headline.
- The reader reads straight through and gets what the title promised. Setup work, verification
  and side comparisons live in the companion repo; the post states the method and its fairness
  checks once (`style.md`).
- Argue, don't list: each paragraph says its point in words, and numbers are the evidence
  (`style.md`).
- Every post reads like itself: headings carry this post's content, never a role or an earlier
  post's heading (`structure.md`, "Headings").
- First person: "I" for the author's own work ("we" only when the user says the work was
  shared), and only experiences and opinions the user confirmed.
- Never rename a shared post's file (the URL comes from it; titles can change). If unavoidable,
  add `redirect_from`. Editing a published post: `*Updated <Month Year>: ...*` at the top and
  "Update:" on later changes.
