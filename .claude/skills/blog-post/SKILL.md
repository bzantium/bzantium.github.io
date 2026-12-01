---
name: blog-post
description: Plan, write, revise and publish a post on bzantium.github.io (Jekyll, English body). Use when the user wants a new blog post, a draft from experiment results or an event, a rewrite or restructure of an existing post, a title/TL;DR/ending, figures for a post, or the LinkedIn post that announces one. Encodes the skeletons, style rules, markup and publish flow used for the Gemma 4 MoE and Google I/O Connect China posts.
---

# Writing a post for bzantium.github.io

The author is Minho Ryu: research scientist, Google Developer Expert in AI/ML, works with JAX and
TPUs. Posts are in **English**; talk to the user in **Korean**.

Two posts are the reference. Read the one closest to the new post before drafting (a
comparison or explainer post borrows from both; see Skeleton C in `references/structure.md`):

| Post | Type | File |
|---|---|---|
| The Bottleneck Wasn't the Experts | Technical deep-dive from experiments | `_posts/2026-11-30-gemma4-moe-tpu.md` |
| The Research Stack Is Becoming Everyone's Stack: Notes from Google I/O Connect China 2025 | Event recap with code | `_posts/2025-08-20-google-io-connect-china-2025.md` |

Reference files in this skill:

- `references/structure.md`: three skeletons (deep-dive, comparison/explainer, event recap),
  section pattern, when to split into a series, titles, TL;DR, endings.
- `references/style.md`: voice, sentences, punctuation, numbers, tables, figures, what to leave out.
- `references/site.md`: front matter, tags, cover image, figure and chart markup, photos, preview,
  PR and merge.
- `references/repo.md`: the companion code repo (layout, results file, README, cleanup before
  going public) and how to measure so the numbers hold up.
- `references/announce.md`: LinkedIn post template and reply style.

## Workflow

Follow these steps in order. Do not skip step 2: the user wants to agree on the shape before prose.

1. **Collect the material.** Results files, logs, notes, photos, slides, links. Every number in the
   post must come from a file you can point to (for experiments: one results file in the companion
   repo, `docs/results.md`; see `references/repo.md`). Every first-person experience must come
   from the user; never invent one.
2. **Write a guideline and talk it through with the user before drafting.** Put it in a scratch
   file (not in the code repo) and summarize it in Korean:
   - **Reader:** who, and what they already know (e.g. "serves LLMs, knows vLLM and GPUs, has not
     looked inside a TPU").
   - **Promise:** the one sentence the reader should remember, and the reusable lessons they leave
     with (not a list of flags).
   - **Main thread:** the question or surprise that pulls the reader through.
   - **Structure table:** part, section, job, rough length (see `references/structure.md`).
   - **Title candidates:** 3-4, with a recommendation and why.
   - **Leave out:** what will not be in the post.
   - **One post or a series:** if the material holds two stories, propose splitting it.
   Ask only what the material cannot answer (reader, the one sentence, I vs we, emphasis between
   parts). Then wait for the user's direction.
3. **Draft** against the guideline, following `references/style.md`. Mark numbers that are not
   final with `<!-- FINAL -->` and list them for the user.
4. **Figures.** One point per figure, light and dark versions, alt text that states the finding.
   Make charts with plotkit (load the `plotkit` skill), in the companion repo's
   `analysis/plots.py`. For anything a plotkit template doesn't cover (a mechanism diagram, a
   schematic, a drawn cover), also load the `dataviz` skill and use plotkit's colors and fonts.
   A post without a companion repo keeps its figure scripts in the blog repo under
   `scripts/posts/<slug>/` (Jekyll skips `scripts/`). Rendered PNGs always go to
   `img/posts/YYYYMMDD/` (`name.png` and `name-dark.png`), never next to the script.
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
6. **Verify.** Run every code block and every command in "Try it yourself" as written (on the real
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
- A post is a story about finding something out, not a changelog. "Fix 1 → number → fix 2 →
  number" reads like a PR list. Lead with the question and the surprise; contributions are the
  ending, not the headline.
- Don't let it become only numbers and short explanations. Explain the mechanism (with a
  diagram), and include the dead ends you actually hit.
- First person ("I") for what the author did. Only experiences and opinions the user confirmed.
- Leave out logistics and meta: VM queues, costs, sprint status, pending items, review bots,
  "the theme of this event is", "illustration only". Label a made-up figure "Example".
- Changing a title after sharing is fine (the URL comes from the file name). Never rename a
  shared post's file; if unavoidable, add `redirect_from`.
- Editing a published post: add `*Updated <Month Year>: ...*` at the top and mark later changes
  with "Update:".
