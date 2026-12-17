# Structure

Decide what story the material holds, pick the narrative style that tells it, then fill the
style's arc with this post's own sections. Past posts show the voice, not a template.

Good technical posts, whatever the style, have one question that carries the post, show where
expectation and reality split (or another pull: a model that clicks, a decision the reader
faces), explain the mechanism with a picture, keep the real dead ends, and use two or three
decisive tables; everything else is a figure or one number in a sentence. Models of the voice:
Horace He's [Making Deep Learning Go Brrrr](https://horace.io/brrr_intro.html) (explainer),
Thinking Machines' [Defeating Nondeterminism](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
(investigation), PyTorch's [GPT, Fast](https://pytorch.org/blog/accelerating-generative-ai-2/)
(optimization journey).

## Pick the narrative style

Ask what changed in the author's head, what the reader leaves with, and whether the numbers are
the product or evidence for a story.

| Style | The material looks like | The reader leaves with |
|---|---|---|
| **1. Investigation** | A surprising result, a wrong hypothesis, a profile that pointed elsewhere | How to find the real cause; the cause |
| **2. Optimization journey** | A baseline and a sequence of changes, each with its gain | A recipe and which steps mattered |
| **3. Explainer** | "How does X actually work?", a mental model you built | A model they reuse on new problems |
| **4. Comparison** | The same task done two or three ways on one machine | When to use which, and why they differ |
| **5. Benchmark report** | A grid of measurements that is itself the product | Numbers they can trust and rerun |
| **6. Claim and evidence** | An event, a talk, a period of work, an opinion from several sources | One idea, argued with evidence |
| **7. Tutorial** | A task the reader wants to do, the steps and errors you hit | Working code and the way around each error |
| **8. Postmortem** | Something that didn't work, or worked worse than expected | What to avoid, and why it failed |

One style is the spine; another may lend one section (a journey with one investigation section
at its core, a comparison that opens with an explainer section). Never more than two. When two
fit equally, pick by the reader: practitioners who will act want the journey, comparison or
tutorial; readers who want to understand want the investigation or explainer.

### Arcs and the pitfall of each

1. **Investigation:** puzzle (with its number) → the obvious explanation → the experiment that
   rules it out → the evidence that points elsewhere → the cause → the fix. The main figure shows
   the cause (a trace, a breakdown), not the final speed; end with how to find this kind of cause
   elsewhere. Pitfall: telling it in the order you understood it afterwards, which loses the
   suspense and the dead ends.
2. **Optimization journey:** baseline → change → number → ... → cumulative table → two or three
   transferable lessons as bold imperatives. Each section: observation, why it's wrong, cause with
   evidence, fix, result on the same machine. A running chart gains a bar per section. Pitfall: a
   changelog; group changes by the cause they address and make the biggest surprise the core.
3. **Explainer:** why it matters → the system in one picture → one section per part (principle,
   small example, a measurement that shows it) → how the parts combine → what it means for the
   reader's code. Introduce each part once with the one number the reader needs. Pitfall: a tour
   of every part; keep only what the closing guidance needs.
4. **Comparison:** the question → the shared model → one section per difference → when to use
   which. Same workload, one machine; each side used the way its docs recommend, defaults vs
   opt-ins named, a loss to a bug linked to its issue. Show the mechanism, not only the timing.
   No winner in the title unless the data is one-sided. End with guidance ("if your code does X,
   expect Y; do Z"), not a score.
5. **Benchmark report:** what and why → setup complete enough to rerun, before any number →
   results per dimension (one figure each, tables for exact values) → what explains the shape →
   how to rerun. Pitfall: results with no explanation of their shape.
6. **Claim and evidence:** who I am here → the claim → context for readers who weren't there →
   two or three sections, each one part of the claim (concept, evidence, official link, tie to
   the author's work) → what I'm taking home → where to start. Headings are claims or quoted
   misconceptions, not session names. Pitfall: a transcript; pick the idea still there a week
   later.
7. **Tutorial:** what you'll have → prerequisites (versions, hardware) → runnable steps, each
   saying what it should print → the errors and their fixes → next steps. Pitfall: hiding the
   errors, the most useful part.
8. **Postmortem:** what we expected and why it was reasonable → what we tried → what happened →
   why it failed → what we'd do differently → what still might work. Pitfall: an apology; state
   causes and evidence.

**Lengths** (prose only): investigation, journey 3,000-4,000 words; explainer, comparison
2,500-3,500; benchmark report, claim and evidence, postmortem 1,500-2,500; tutorial as long as
the steps need. The core section is the longest and holds the main figure.

## Headings

Section names in this file (setup, core section, ending, what's left) are roles, not headings.
Write each heading from what the section says:

| Role | A role used as a heading | A heading that carries the post |
|---|---|---|
| Setup | The setup | A laptop GPU, a 7B model, three prompt lengths |
| Core section | Surprise two | The cache was never warm |
| Results | Where it ended up | From 40 to 95 requests a second |
| Decision guide | When to use which | Shard only past eight chips |

- A heading is a claim, a question or a concrete noun phrase from this post; reading only the
  headings should give the story.
- Before drafting, list the other posts' headings:
  `grep -HE "^#{2,3} " _posts/*.md | grep -v "<this post's file>"`. Reuse none except the
  functional ones readers scan for: "Further reading", "Try it yourself". Published posts keep
  theirs. Parallel headings inside one post are fine.

The TL;DR, the "three lessons" ending and the italic program line are tools, not a template: use
the ones this post needs, in the form that fits it.

## Opening and ending

Opening (drop what doesn't apply; a claim-and-evidence post opens with its own arc instead):

1. *An italic line* when the work belongs to a program, with a clause saying what the program is.
2. The hook: what the thing is in plain terms, and the question, inside the narrative, never a
   lone line, with its numbers set up first (`owner-feedback.md` F1, F2).
3. What I did (hardware, software, goal), then the turn if there is one.
4. One sentence on how the post is laid out.
5. TL;DR, when the reader can act on the result.
6. Optionally a short command block for readers who only want the recipe.

Ending by style: transferable lessons (investigation, journey), a decision guide (comparison), a
model summary (explainer), how to rerun and what the numbers don't cover (benchmark report),
takeaways and where to start (claim and evidence), next steps (tutorial), what we'd do
differently (postmortem). The close is earned by the body: no slogan, and no claim larger than
the results show (`owner-feedback.md` F4). Whatever the style, the last paragraph closes what the
opening set up (its question or motive, or, for a showcase or tutorial with no question, its
promise: what the thing adds up to, what the reader can now do), in a sentence the reader can
carry away; a replay of numbers, a list or
a bare repo pointer is not an ending (`owner-feedback.md` F11). Then, as they apply:

- **What's left:** honest and specific. No other section ends on a list of unfinished ideas.
- **Upstream:** a table of change → PR link.
- **Try it yourself** (below): a block that was run as written, then one paragraph on what that
  run produced and how it differs from the post's numbers.
- **Code link**, when there is no Try it yourself: "The code and the commands to rerun every
  number are in [the repo](https://github.com/bzantium/<repo>#reproduce)." If a fresh rerun came
  out different, say how in the same paragraph.
- **Further reading:** 3-6 official links.

### When a post gets "Try it yourself"

When the reader can run it (a CPU, Colab or one accelerator chip, in minutes to tens of minutes)
**and** running it is their next step (applying a recipe, checking a number, following along).
Usually yes for an optimization journey or benchmark report, yes for a comparison when it runs
cheaply, no for investigation, explainer, claim and evidence and postmortem (use the code link).
A tutorial has none: the body is the steps. Exception: a recipe that needs a large machine can
have one when readers will apply it on hardware of that size; its first line says what it needs.

## One post or a series

Split when the material holds two stories with their own question and reader: the guideline needs
two promises, two styles fight to be the spine, the draft passes about 5,000 prose words, or one
part's numbers are final and the other's aren't. Each part stands alone (its own setup and TL;DR,
a one-line link to the other), with no "stay tuned" without a plan.

## Title, subtitle, description

- **Title** names the insight, question or claim, not the deliverable: "The Bottleneck Wasn't the
  Experts" beats "Four Fixes from 2,336 to N Tokens per Second". A tutorial may name the task.
- **Subtitle** carries the specifics (model, hardware, software, event). A searched-for name (an
  event, a product) may go in the title after a colon.
- **Description:** one sentence with the one or two concrete findings, about 160 characters.
- Offer 3-4 candidates in different registers (finding, question, claim) and recommend one.

## TL;DR

Where the reader can act on the result, after the opening paragraphs, as a blockquote:

```markdown
> **TL;DR: <what, on what>**
> - **<Decision in bold.>** <Why, in one sentence.>
> - **<Setting.>** `<exact flag or env var>` <what it does; when it is valid>.
> - **Result on <dataset>:** <before> → <after> <unit> at <load> (<x>x), ...
```

Each bullet is something to copy: exact flags, caveats attached to the flag they limit, a PR link
on any bullet that depends on an unreleased fix. An explainer's TL;DR states the model in three to
five bullets; a postmortem that has to build up may have none.
