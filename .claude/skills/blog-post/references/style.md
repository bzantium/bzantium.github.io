# Style

## Voice

- The reader reads straight through and takes in what the title promised (F7). Each paragraph
  follows from the one before and serves the topic; anything that makes a reader ask "why am I
  reading this?" is cut or moved to the repo.
- First person as SKILL.md says. Past tense for what happened, present tense for how things work.
- The reader is technical but new to this stack: define each term at first use, then keep one name
  per thing (block, not tile or chunk).
- Calm and specific; confidence comes from evidence, not adjectives. Personal sentences are
  welcome when the user said or confirmed them.
- Commentary and "what this means" passages take a researcher's view of the post's field (F16):
  what the finding says about how the method, model or system works, and what it leaves open.
  State implications as findings and interpretation, not as advice: no "For X builders" or
  "you should" passages addressed to groups of readers. Not the author's own tooling habits
  either.

## Sentences

- One claim per sentence, short common words, no filler ("it is worth noting", "let's dive in").
- Hedge only with a reason ("I only measured v6e").
- No AI-sounding phrasing: no "fixed in commit abc123", no "key takeaways" that restate the
  headings, no exclamation marks.

## Numbers and verification

Side comparisons and verification live in the companion repo (F7); the post keeps its one thread.

- Every number traces to a row in the results file (for a post without experiments, to a source
  you can point to). One comparison comes from one machine and one software version, or the text
  says otherwise.
- Name a tool or library with its version in parentheses at first mention, "vLLM (0.9.2)" (F19).
- Thousands with commas (5,346); times in ms or µs; gains as % or x against a named baseline
  ("1,200 → 3,000 tokens/s at 64 requests (2.5x)"). Say what was measured: dataset, concurrency,
  input/output lengths, warm pass.
- The method (warm passes only, repeats with their spread, pinned versions and hardware; the
  research-repo skill has the details when installed) and the fairness checks (numerics matched,
  spread was small, a control behaved) are stated **once**, in a short "how it was measured" note
  in the setup that links the repo's docs. A post that keeps saying the two sides "agree",
  "match" or were "both" checked has made verification the story.
- Don't narrate setup work ("to make them comparable I pinned X, then aligned Y"): give the result
  and, once, what makes it fair. The steps belong in the repo.

## Argue, don't list

Don't string numbers or bare facts together (F14): a paragraph makes a point, and its numbers and
facts are the evidence for it.

- Say the point in words first, then the number that proves it. A number with no sentence saying
  what it shows is cut, or goes to a table or the repo.
- Join facts with why and so (because, which means, so); a fact that moves no point is cut.
- When a comparison needs many numbers, that is a table or figure with one sentence saying what to
  look at, not a run of figures in the prose. Where numbers pile up, explain the mechanism behind
  them instead, often as a figure of how the system behaves (F14).
- Test: can you say what the paragraph shows without its numbers? If not, it is a list.

The same holds for the summary block and the ending (`structure.md`) and the LinkedIn intro
(`announce.md`).

## Tables

At most five columns, a sentence above saying what to look at, bold only the best value per
column, numeric columns right-aligned (`---:`).

## Figures

- One point per figure. The figure carries no title, subtitle or Source line (F15): the sentence
  before it states the point, and the alt text states the finding. Charts with plotkit, which
  already applies the `dataviz` rules (one y-axis, fixed category order, legend for two or more
  series, gray baselines); pass `title=""` and leave out `subtitle` and `note` (plotkit skill).
- Without a title or footnote, the chart has to explain itself: every encoding a reader must know
  (marker shape, hatching, a dashed reference line, numbers inside cells) is named in the legend
  or in a label next to the mark (F15).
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
- [ ] Every question in `owner-feedback.md` "What the reviewers check" was answered and holds.
- [ ] Links resolve; PRs are linked at first mention.
- [ ] Each figure has light and dark versions and finding-style alt text.
- [ ] No figure has a title, subtitle or Source line; each one's point is in the sentence before it.
- [ ] Preview checked in light, dark and phone width.
- [ ] Title, subtitle, description and cover read well as a link preview.
- [ ] The front matter `date` is not later than the merge time (future posts are not built).
