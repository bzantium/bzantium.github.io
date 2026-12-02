---
name: blog-post
description: Plan, write, revise and publish a post on bzantium.github.io (Jekyll, English body). Use when the user wants a new blog post, a draft from experiment results or an event, a rewrite or restructure of an existing post, a title/TL;DR/ending, figures for a post, or the LinkedIn post that announces one. Picks a narrative style from the material (investigation, optimization journey, explainer, comparison, benchmark report, claim and evidence, tutorial, postmortem) and encodes the style rules, covers, markup and publish flow.
---

# Writing a post for bzantium.github.io

The author is Minho Ryu: research scientist, Google Developer Expert in AI/ML, works with JAX and
TPUs. Posts are in **English**; talk to the user in **Korean**.

The shape of a post comes from its material, not from earlier posts: `references/structure.md`
maps what the material looks like to one of eight narrative styles. Read one or two recent posts
in `_posts/` for the voice only, and don't copy their sections, headings, figures or cover.

Reference files in this skill:

- `references/structure.md`: how to pick a narrative style, the eight styles (arc, sections,
  pitfalls), openings and endings, when to split into a series, titles, TL;DR.
- `references/style.md`: voice, sentences, punctuation, numbers, tables, figures, what to leave out.
- `references/site.md`: front matter, tags, cover (layouts and surfaces from plotkit), figure and
  chart markup, photos, preview, PR and merge.
- The companion code repo (layout, measurement, results file, README, going public) is the
  `research-repo` skill.
- `references/announce.md`: LinkedIn post template and reply style.

## Workflow

Follow these steps in order. Do not skip step 2: the user wants to agree on the shape before prose.
When the `research-post` skill runs the whole loop, its Gate A is step 2: the approved brief is
the guideline.

1. **Collect the material.** Results files, logs, notes, photos, slides, links. Every number in the
   post must come from a file you can point to (for experiments: one results file in the companion
   repo, `docs/results.md`; see the `research-repo` skill). Every first-person experience must come
   from the user; never invent one.
2. **Write a guideline and talk it through with the user before drafting.** Put it in a scratch
   file (not in the code repo) and summarize it in Korean:
   - **Reader:** who, and what they already know (e.g. "trains models in PyTorch on GPUs, has
     never used a TPU").
   - **Promise:** the one sentence the reader should remember, and the reusable lessons they leave
     with (not a list of flags).
   - **Main thread:** the question or surprise that pulls the reader through.
   - **Narrative style:** the spine (and at most one borrowed style) from
     `references/structure.md`, with one line on why the material fits it. If two styles fit,
     name both and recommend one.
   - **Structure table:** part, section, job, rough length, following the style's arc.
   - **Title candidates:** 3-4, with a recommendation and why.
   - **Cover idea:** the one idea the cover draws, as a relation the title doesn't already say
     (the cover carries no title), its one message line, and the three picture ideas to draw (`references/site.md`).
   - **Leave out:** what will not be in the post.
   - **One post or a series:** if the material holds two stories, propose splitting it.
   Ask only what the material cannot answer (reader, the one sentence, I vs we, emphasis between
   parts). Then wait for the user's direction.
3. **Draft** against the guideline, following `references/style.md`. Mark numbers that are not
   final with `<!-- FINAL -->` and list them for the user.
4. **Figures.** One point per figure, light and dark versions, alt text that states the finding.
   Make charts with plotkit (load the `plotkit` skill), in the companion repo's
   `analysis/plots.py`. The cover is one PNG with no dark pair, no title and one message line, drawn with
   plotkit's cover layouts and surfaces (`references/site.md`).
   For anything plotkit doesn't cover (a mechanism diagram, a schematic), also load the `dataviz`
   skill and use plotkit's colors and fonts.
   A post without a companion repo keeps its figure scripts in the blog repo under
   `scripts/posts/<slug>/` (Jekyll skips `scripts/`). Rendered PNGs always go to
   `img/posts/YYYYMMDD/` (`name.png` and `name-dark.png`), never next to the script.
   When the point is change over time, one figure may be a looping animation instead
   (`pk.animate`, embedded with `_includes/anim.html`; `references/site.md`).
5. **Revise in three passes**, once the figures are in, so captions and alt text are revised
   with the text. Each pass has its own focus; don't fold them into one reread. After each pass,
   tell the user in Korean what changed and why, in a few lines. This is for a new draft or a
   large restructure; for a small edit (a new TL;DR, title or ending, a fixed paragraph), run
   only pass 1's claim check on the changed text.
   1. **Structure and sources.** Does the draft keep the guideline's promise and follow its
      structure table? Does each section do its job, and is anything there that should go? Then
      check every claim in the text, captions and alt text against the experiment material: the
      results file, logs and the user's notes. The guideline is the plan, not evidence, so a claim
      that only the guideline makes is untraced. Check not only the numbers but what they are said
      to mean: causes, comparisons, conditions (hardware, versions, batch sizes) and the order
      things were tried in must match what was measured and written down. Cut or soften any claim
      the material does not support, and list for the user anything you could not trace. Also
      list the claims that rest on `<!-- FINAL -->` numbers; step 6 checks them again.
   2. **Paragraphs and sentences**, against `references/style.md`: padding, vague subjects,
      numbers with no explanation, jargon used before it is defined.
   3. **Fresh eyes.** Run two subagents with no other context. The reader gets only the draft and
      the reader line from the guideline, and says where a reader would get lost (undefined
      terms, skipped steps, a title or TL;DR that doesn't match the body, a weak ending). The
      checker gets the draft and the material, and says where the text says more than the
      material shows, since pass 2 can drift wording. Fix what holds up; tell the user what you
      left and why.
6. **Verify.** Run every code block, and every command in "Try it yourself" if the post has one
   (`references/structure.md` says when), as written (on the real
   hardware for TPU commands, or say in the post what was and wasn't run). Check numbers against
   the results file, and links resolve. When a `<!-- FINAL -->` number changes, check again the
   claims that rest on it (pass 1 listed them), not only the number.
7. **Preview** on localhost:4000 (`references/site.md`) and give the user the URL. Look at both
   themes and phone width.
8. **Review and publish.** Branch, commit, PR, `/code-review`, fix every finding. **Merge only when
   the user says so** ("리뷰 후 머지" means review, fix, then merge).
9. **Announce.** Draft the LinkedIn post (`references/announce.md`) as a plain code block the user
   can copy. The user posts it; never post for them.

## Rules that matter most

These came from the user's corrections. Breaking one means a rewrite.

- No "·" (middle dot) and no em dash (—) anywhere, in posts, captions, PRs or READMEs.
- A post is a story, not a changelog. "Fix 1 → number → fix 2 → number" reads like a PR list.
  Lead with the question (and the surprise, if there was one); contributions are the ending, not
  the headline.
- Don't let it become only numbers and short explanations. Explain the mechanism (with a
  diagram), and include the dead ends you actually hit.
- Every post reads like itself. Headings carry this post's content, not a role ("The setup",
  "Where it ended up"), and no heading repeats an earlier post's, apart from the functional ones
  readers look for ("Further reading", "Try it yourself"). See "Headings" in
  `references/structure.md`.
- First person ("I") for what the author did. Only experiences and opinions the user confirmed.
- Leave out logistics and meta: VM queues, costs, sprint status, pending items, review bots,
  "the theme of this event is", "illustration only". Label a made-up figure "Example".
- Changing a title after sharing is fine (the URL comes from the file name). Never rename a
  shared post's file; if unavoidable, add `redirect_from`.
- Editing a published post: add `*Updated <Month Year>: ...*` at the top and mark later changes
  with "Update:".
