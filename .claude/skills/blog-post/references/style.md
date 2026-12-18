# Style

## Voice

- The reader reads straight through and takes in what the title promised. Each paragraph follows
  from the one before and serves the topic; anything that makes a reader ask "why am I reading
  this?" is cut or moved to the repo.
- First person (SKILL.md). Past tense for what happened, present tense for how things work.
- The reader is technical but new to this stack: define each term at first use, then keep one name
  per thing (block, not tile or chunk).
- Calm and specific; confidence comes from evidence, not adjectives. Personal sentences are
  welcome when the user said or confirmed them.

## Sentences

- One claim per sentence, short common words, no filler ("it is worth noting", "let's dive in").
- Hedge only with a reason ("I only measured v6e").
- In place of "·" or an em dash (banned, SKILL.md), use a colon, comma, parentheses or two
  sentences. An en dash in a numeric range (August 13–14) is fine.
- No AI-sounding phrasing: no "fixed in commit abc123", no "key takeaways" that restate the
  headings, no exclamation marks.

## Numbers and verification

- Every number traces to a row in the results file (for a post without experiments, to a source
  you can point to). One comparison comes from one machine and one
  software version, or the text says otherwise.
- Thousands with commas (5,346); times in ms or µs; gains as % or x against a named baseline
  ("1,200 → 3,000 tokens/s at 64 requests (2.5x)"). Say what was measured: dataset, concurrency,
  input/output lengths, warm pass.
- The method (warm passes only, repeats with their spread, pinned versions and hardware; the separate research-repo skill has the details when installed) and the
  fairness checks (numerics matched, spread was small, a control behaved) are stated **once**, in
  a short "how it was measured" note in the setup that links the repo's docs. A post that keeps
  saying the two sides "agree", "match" or were "both" checked has made verification the story.
- Don't narrate setup work ("to make them comparable I pinned X, then aligned Y"): give the result
  and, once, what makes it fair. The steps belong in the repo.

## Argue, don't list

A paragraph makes a point; numbers and facts are its evidence, not its content.

- Say the point in words first, then the number that proves it. A number with no sentence saying
  what it shows is cut, or goes to a table or the repo.
- Join facts with why and so (because, which means, so); a fact that moves no point is cut.
- When a comparison needs many numbers, that is a table or figure with one sentence saying what to
  look at, not a run of figures in the prose.
- Test: can you say what the paragraph shows without its numbers? If not, it is a list.

The same holds for the summary block (`structure.md`), the ending (F11) and the LinkedIn
intro (`announce.md`).

## Tables

At most five columns, a sentence above saying what to look at, bold only the best value per
column, numeric columns right-aligned (`---:`).

## Figures

- One point per figure; its title states the point. Charts with plotkit, which already applies the
  `dataviz` rules (one y-axis, fixed category order, legend for two or more series, gray
  baselines).
- Light and dark versions (`name.png`, `name-dark.png`).
- Alt text states the finding ("Batch 64 reaches 3,000 tokens/s, 2.5x the baseline; the gain
  flattens after batch 32"), not "chart of X".
- A diagram of the mechanism is worth more than another results chart. A schematic with made-up
  values is labeled "Example", nothing more.

## Code

- Every block runs when pasted: imports, example data, versions that exist today. Run it; if the
  hardware isn't at hand, run what can run elsewhere (JAX multi-device on CPU:
  `XLA_FLAGS=--xla_force_host_platform_device_count=4`) and say in the post what wasn't run.
- Comments explain the non-obvious line. In long shell blocks, say why an env var is there and
  when it stops being needed.

## Links

Link each PR at first mention (and in the Upstream table). Prefer official docs and primary
sources; 3-6 in "Further reading".

## Leave out

- Logistics and meta: program status, VM queues, costs and credits, pending items, review bots,
  CI chatter, internal file names, "the theme of this event is".
- Anything the reader can neither act on nor verify.
- A second comparison in a section that already made its point: each section makes one point, and
  if the post's point doesn't fit in one sentence it is comparing too much.

## Pre-publish checklist

- [ ] Numbers match the results file; no `<!-- FINAL -->` markers left.
- [ ] Every paragraph's point can be said without its numbers ("Argue, don't list").
- [ ] Every claim, captions and alt text included, traces to the results file, logs or the user's
      notes; untraced ones were cut or listed for the user.
- [ ] Every code block (and Try it yourself command) was run as written, or the post says what
      wasn't run.
- [ ] Verification is stated once: `grep -ciwE 'agree[ds]?|match(es|ed)?|same|both|identical'
      _posts/<file>.md` is a handful, not dozens, and each section makes one point.
- [ ] `grep -n '·\|—' _posts/<file>.md` returns nothing.
- [ ] Every confirmed rule in `owner-feedback.md` holds (hook set up inside the narrative, real
      motive, walls in order with their fixes, an ending the body earns, cover palette unlike the
      previous 2 covers), and no reader finding was dropped only because its wording was approved.
- [ ] Links resolve; PRs are linked at first mention.
- [ ] Each figure has light and dark versions and finding-style alt text.
- [ ] Preview checked in light, dark and phone width.
- [ ] Title, subtitle, description and cover read well as a link preview.
- [ ] The front matter `date` is not later than the merge time (future posts are not built).
