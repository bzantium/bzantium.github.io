---
name: blog-post
description: Plans, writes, revises and publishes posts on bzantium.github.io (Jekyll, English body) and drafts the LinkedIn and X posts that announce them. Use when the user wants a new blog post, a draft from experiment results, notes or an event, a rewrite or restructure of an existing post, a new title, summary or ending, figures or a cover for a post, a local or shareable preview, publishing, or the announcement text. Picks a narrative style and flow from the material (investigation, optimization journey, explainer, comparison, benchmark report, claim and evidence, tutorial, postmortem, showcase) and holds the blog's style rules, front matter, cover rules, figure markup and publish flow.
---

# Writing a post for bzantium.github.io

The author is Minho Ryu (research scientist, Google Developer Expert in AI/ML, JAX and TPUs).
Posts, commits and PRs are in **English**; talk to the user in **Korean**.

The post's shape comes from its material, not from earlier posts. Read one or two recent posts in
`_posts/` for the voice only.

| File | Holds | Read it at |
|---|---|---|
| `references/structure.md` | what every post does, narrative styles, flow templates, headings, opening, ending, series, title, summary block | steps 2, 3, 5 |
| `references/style.md` | voice, sentences, numbers and verification, argue don't list, tables, figures, code, what to leave out, the pre-publish checklist | steps 3, 5, 8 |
| `references/site.md` | file names, front matter, cover, photo, figure and animation markup, previews, PR and merge | steps 4, 7, 8 |
| `references/announce.md` | the LinkedIn and X posts, replies to comments | step 9 |
| `references/owner-feedback.md` | the owner's words behind each rule, how new feedback becomes a rule, the reviewers' checks | step 5, and whenever the owner corrects something |

The companion code repo (layout, measurement, results file, README, going public) is the
`research-repo` skill; charts and covers are the `plotkit` skill.

## Rules for everything this skill writes

- **No "·" (middle dot) and no em dash (—)** anywhere: posts, captions, alt text, PRs, READMEs,
  announcements. Use a colon, comma, parentheses or two sentences instead. An en dash in a numeric
  range (August 13–14) is fine.
- **Nothing invented.** Every number comes from a file you can point to. Every first-person
  experience, motive or opinion comes from the user. "I" for the author's own work; "we" only
  when the user says the work was shared.
- **The user decides** the shape (step 2), the merge (step 8) and the posting (step 9).
- **Owner feedback becomes a rule only through `owner-feedback.md`** "Turning feedback into a
  rule": one home per rule, the owner's words quoted, nothing added.

Where the rules that most often cost a rewrite live:

| Rule | Lives in |
|---|---|
| A story, not a changelog; the struggle told in order | `structure.md` "What every post does" |
| The hook inside the narrative, the motive from the author's situation | `structure.md` "Opening" |
| An ending that concludes and that the body earns | `structure.md` "Ending" |
| A flow and summary form that fit this post and differ from the last three | `structure.md` "Flow templates", "The summary block" |
| Headings carry this post's content | `structure.md` "Headings" |
| The reader reads straight through; verification stated once, setup work in the repo | `style.md` "Voice", "Numbers and verification" |
| Argue, don't list numbers or facts | `style.md` "Argue, don't list" |
| The cover is a picture of the idea, with no words, unlike the last two covers | `site.md` "Cover image" |
| A reviewer finding is never dropped because the wording was approved | step 5, pass 3, below |
| Three fresh readers, each a new subagent, before a draft is done | step 5, pass 3, below |
| The LinkedIn intro tells the struggle, opening on a hook | `announce.md` "LinkedIn post" |
| Never rename a shared post's file; mark updates to a published post | `site.md` "File and URL" |

## Workflow

Steps run in order. Step 2 is a checkpoint: the user agrees on the shape before any prose. When
`research-post` runs the whole loop, its approved brief (Gate A) is the step 2 guideline. A
partial request (a title, a cover, an announcement, a fixed paragraph) runs only the steps it
needs; publishing (step 8) only when the user asks for it.

```
- [ ] 1. Collect the material
- [ ] 2. Guideline, then wait for the user
- [ ] 3. Draft
- [ ] 4. Figures
- [ ] 5. Revise in three passes (structure and sources, sentences, fresh eyes: three readers)
- [ ] 6. Verify
- [ ] 7. Preview
- [ ] 8. Review and publish (merge only when the user says so)
- [ ] 9. Announce
```

1. **Collect the material**: results files, logs, notes, photos, slides, links. For experiments,
   the numbers come from the companion repo's `docs/results.md`.
2. **Guideline, then wait.** Write it in a scratch file (not the code repo), summarize it in
   Korean, ask only what the material can't answer (reader, the one sentence, I vs we, emphasis),
   then wait for the user's direction. It holds:
   - **Reader:** who, and what they already know.
   - **Promise:** the one sentence the reader should remember, and the lessons they reuse.
   - **Main thread:** the question or surprise that pulls the reader through.
   - **Narrative style:** the spine (plus at most one borrowed style), with why the material fits.
   - **Flow** and **Summary form**, with why (`structure.md`).
   - **Structure table:** part, section, job, rough length, following the flow.
   - **Title candidates:** 3-4, with a recommendation.
   - **Cover idea:** the relation the cover draws, as a picture with no words on it (`site.md`).
   - **Leave out**, and **one post or a series**.
3. **Draft** against the guideline, `structure.md` and `style.md`. Mark numbers that aren't final
   with `<!-- FINAL -->` and list them for the user.
4. **Figures.** One point per figure, no title, subtitle or Source line, light and dark PNGs, alt
   text that states the finding (`style.md` "Figures"). Look at every rendered PNG, light and dark,
   before it goes in the post.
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
   3. **Fresh eyes.** Two subagents with no other context. The *reader* gets the post as a reader
      meets it: the rendered page from the local preview (cover, title, description, summary
      block, body, figures) and the guideline's Reader line, nothing else. It answers, in order:
      (a) from the cover and title alone, what does it expect the post to claim, and would it
      click; (b) after reading, the one thing it remembers, and whether that is the promise;
      (c) where it got lost; (d) where it started skimming, and whether the story turned into a
      list of numbers or side checks there; (e) whether the cover carries the point it
      remembered; (f) which figure it could not read, and which mark or line it had to guess. The *checker* gets the draft and the material and reports where the text says
      more than the material shows. Both also answer every question in `owner-feedback.md`
      "What the reviewers check".

      Fix what blocks the reader, overstates, or pulls the post off its promise (cut before
      adding); don't add sections or material because a reviewer asked a question. Then rebuild
      the preview and run the next *reader*. A draft gets three reader rounds before it is called
      done (in a `research-post` run, before Gate B), each a new subagent (never the same one) on
      the page as revised after the round before, even when an earlier reader already read
      straight through and remembered the promise (F9). When `research-post` drives the post,
      its cover loop is this pass: its three readers are these three.
      Tell the user what you left and why. A finding is never dropped because the user approved
      that wording earlier (F5): bring it to the user with the finding, a recommendation and the
      alternative wording, and let them decide.
6. **Verify.** Run every code block, and the Try it yourself commands if there are any, as
   written (TPU commands on real hardware, or say in the post what wasn't run). Numbers match the
   results file; links resolve. When a `<!-- FINAL -->` number changes, recheck the claims on it.
7. **Preview** on localhost:4000, or at a shareable URL with `scripts/preview.sh <branch>`
   (`site.md`); give the user the URL and check light, dark and phone width.
8. **Review and publish.** Go through `style.md`'s pre-publish checklist, then branch, commit, PR,
   one `/code-review` run, and fix every finding. **Merge only when the user says so** ("리뷰 후
   머지" means review, fix, then merge).
9. **Announce.** Draft the LinkedIn and X posts (`announce.md`), each in a plain code block. The
   user posts them; never post for them.
