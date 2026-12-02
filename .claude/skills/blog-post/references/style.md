# Style

## Voice

- First priority: the reader reads straight through and takes in what the title promised, without
  ever feeling the post wander. Each paragraph follows from the one before and serves the topic;
  anything that makes a reader stop to ask "why am I reading this?" is cut or moved to the repo.
- Don't narrate the setup work. "To make the two sides comparable I pinned X, then aligned Y,
  then reran Z" blurs what the post is about; the reader needs the result and, once, what makes
  it fair. The steps belong in the repo's README or docs.
- First person singular. Past tense for what happened ("I profiled one decode step"), present tense
  for how things work ("The v6e matrix unit multiplies BF16 and INT8").
- The reader is technical but new to this specific stack. Define each term and acronym at first
  use and then keep one name per thing (block, not tile or chunk).
- Calm and specific. Confidence comes from evidence, not adjectives.
- Personal sentences are allowed and welcome, but only ones the user said or confirmed.

## Sentences

- One claim per sentence. Short common words.
- No filler ("it is worth noting", "in this post we will explore", "let's dive in").
- Hedge only with a reason ("I only measured v6e").
- **Never use "·" or an em dash (—).** Use a colon, a comma, parentheses or two sentences. An en
  dash in a numeric range (August 13–14) is fine.
- No "AI-sounding" phrasing: no "fixed in commit abc123", no lists of "key takeaways" that restate
  the headings, no exclamation marks.

## Numbers

- Every number traces to a row in the results file.
- A comparison in one table or sentence comes from one machine and one software version. If not,
  the text says so.
- Thousands with commas (5,346). Times in ms or µs. Gains as % or x against a named baseline
  ("1,200 → 3,000 tokens/s at 64 requests (2.5x)").
- Say what was measured: dataset, concurrency, input/output lengths, which pass (warm).
- How the numbers were taken (warm passes, repeats, versions) is in the `research-repo` skill's `references/measure.md`; the post
  states the method once, in the setup section.
- Checks that the comparison was fair (the numerics matched, the run-to-run spread was small,
  a control came out as expected) go in that one place too, as a short "how it was measured"
  note that links the repo's docs for the exact figures. Don't repeat them section by section:
  a post that keeps saying the two sides "agree", "match", are "the same" or were "both"
  checked has turned its verification into the story.

## Tables

- At most five columns. A sentence above the table says what to look at.
- Bold only the best value in each column.
- Right-align numeric columns (`---:`).

## Figures

- Each figure makes one point; its title states that point.
- Charts are made with plotkit (https://github.com/bzantium/plotkit; the `plotkit` skill says
  which template fits).
- Light and dark versions (`name.png`, `name-dark.png`), same fonts as the site.
- Alt text states the finding, not "chart of X" ("Batch 64 reaches 3,000 tokens/s, 2.5x the
  baseline; the gain flattens after batch 32").
- Charts follow the `dataviz` rules that plotkit already applies: one y-axis, fixed categorical
  order, 2px lines, a legend for two or more series, gray for baselines.
- Diagrams that explain a mechanism (a tile, a block, a bucket) are worth more than another
  results chart.
- A schematic with made-up values is labeled "Example", nothing more.

## Code

- Every block runs when pasted: imports, example data, versions that exist today.
- Run it. If the real hardware isn't at hand, run what can run elsewhere (for JAX multi-device
  examples on CPU: `XLA_FLAGS=--xla_force_host_platform_device_count=4`) and say in the post what
  was not run.
- Comments explain the non-obvious line, not every line.
- Long shell blocks: comment why an env var is there and when it stops being needed.

## Links

- Link each PR at its first mention and again in the Upstream table, if the post has one.
- Prefer official docs and the primary source. Put 3-6 in "Further reading".

## Leave out

- Program status, VM and queue logistics, costs, credits math, pending items.
- Review bots, CI chatter, internal file names the reader can't open.
- Meta framing ("the theme of this event", "for the purposes of this blog").
- Anything the reader can neither act on nor verify.
- Side-by-side comparisons that don't move the section's point forward. Each section makes one
  point; a second comparison in it belongs in the repo's docs or nowhere. If the post's point
  can't be said in one sentence, it is comparing too much.

## Pre-publish checklist

- [ ] Numbers match the results file; `<!-- FINAL -->` markers are gone.
- [ ] Every claim (cause, comparison, condition, order), including captions and alt text,
      traces to the results file, logs or the user's notes; untraced ones were cut or listed for
      the user.
- [ ] Every code block was run as written, and the "Try it yourself" commands if the post has
      them; otherwise the post links the repo's Reproduce section.
- [ ] Verification is stated once: `grep -ciwE 'agree[ds]?|match(es|ed)?|same|both|identical'
      _posts/<file>.md` is small (a handful, not dozens), and each section makes one point.
- [ ] No "·", no em dash: `grep -n '·\|—' _posts/<file>.md` returns nothing.
- [ ] Links resolve. PRs are linked at first mention.
- [ ] Each figure has a light and dark version and finding-style alt text.
- [ ] Local preview checked in light, dark and phone width.
- [ ] Title, subtitle, description and cover image read well as a link preview.
- [ ] The front matter `date` is not later than the merge time (future posts are not built).
