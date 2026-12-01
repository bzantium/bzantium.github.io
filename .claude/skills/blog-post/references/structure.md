# Structure

The structure comes from the material, not from the last post. First decide what kind of story the
material holds, then pick the narrative style that tells that story, then fill its arc with the
post's own sections. Past posts on this blog show the voice; they are not templates.

## What good technical posts share

From well-read technical writing (read one or two before planning a post of the same kind):

| Post | What it is good at |
|---|---|
| [Making Deep Learning Go Brrrr From First Principles](https://horace.io/brrr_intro.html) (Horace He) | A mental model first (compute, memory, overhead); every later claim refers back to it. |
| [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) (Thinking Machines) | Opens on a puzzle, rejects the common explanation with an experiment, then builds the real one. |
| [Accelerating Generative AI with PyTorch II: GPT, Fast](https://pytorch.org/blog/accelerating-generative-ai-2/) (PyTorch) | One baseline number, then one technique per section, each with its gain and its code. |
| [Optimizing AI Inference at Character.AI](https://research.character.ai/optimizing-inference/) | Short and decision-focused: what changed, why it mattered at their scale, the result. |
| [ThunderKittens](https://hazyresearch.stanford.edu/blog/2024-05-12-tk) (Hazy Research) | Explains hardware in plain words with a personal voice before showing the code. |
| [How to Scale Your Model](https://jax-ml.github.io/scaling-book/) (JAX team) | Hardware explained with numbers and rooflines, built up chapter by chapter. |
| [vLLM v0.6.0 performance update](https://blog.vllm.ai/2024/09/05/perf-update.html), [SGLang Llama 3 benchmarks](https://lmsys.org/blog/2024-07-25-sglang-llama3/) | Benchmark reports: setup up front, reproducible commands, results per load. |
| [Dan Luu's posts](https://danluu.com/), [Julia Evans' zines and posts](https://jvns.ca/) | Plain questions asked out loud, small concrete examples, admitting what was confusing. |

What they share, whatever the style:

- **One question carries the post.** The open question is what keeps the reader going.
- **Show where expectation and reality split**, if they did. If they didn't, the post needs a
  different pull (a model that makes things click, a decision the reader faces).
- **Explain the mechanism with a picture.** A diagram of how it works is remembered; a table of
  timings is not.
- **Keep the real dead ends.** They show the work was done and save the reader the same detour.
- **Two or three decisive tables.** Everything else is a figure or one number in a sentence.

## Pick the narrative style

Read the material and answer three questions:

1. **What changed in the author's head?** A wrong belief replaced (investigation), a number moved
   (optimization), a system understood (explainer), two options weighed (comparison), a claim
   formed (claim and evidence), a task learned (tutorial), an attempt that failed (postmortem). A
   grid of numbers that is itself the product is a benchmark report (question 3).
2. **What does the reader leave with?** A way to diagnose, a recipe, a mental model, a decision
   rule, a point of view, working code, a warning.
3. **How final are the numbers?** Results that are the product (benchmark report) need a
   different shape from results that are evidence for a story.

Then pick from this table. The guideline (SKILL.md step 2) names the style and why.

| Style | The material looks like | The reader leaves with |
|---|---|---|
| **1. Investigation** | A result that surprised you, a hypothesis that was wrong, a profile that pointed elsewhere | How to find the real cause; the cause itself |
| **2. Optimization journey** | A baseline and a sequence of changes, each with its own gain | A recipe and which steps mattered most |
| **3. Explainer** | "How does X actually work?", internals, a mental model you built | A model they can reuse on new problems |
| **4. Comparison** | The same task done two (or three) ways on the same machine | When to use which, and why they differ |
| **5. Benchmark report** | A grid of measurements that is the product (versions, loads, hardware) | Numbers they can trust and rerun |
| **6. Claim and evidence** | An event, a talk, a period of work, an opinion formed from several sources | One idea, argued with evidence |
| **7. Tutorial** | A task the reader wants to do, steps you ran, errors you hit | Working code and the way around each error |
| **8. Postmortem** | Something that did not work, or worked worse than expected | What to avoid, and why it failed |

Combining is normal: one style is the spine, another lends one section. An optimization journey
often has one investigation section at its core; a comparison often starts with an explainer
section that sets up the model. Don't stack more than two.

When two styles fit equally, pick by the reader: practitioners who will act on it want the
journey, the comparison or the tutorial; readers who want to understand want the investigation
or the explainer.

### 1. Investigation

Arc: puzzle → the obvious explanation → the experiment that rules it out → the evidence that
points elsewhere → the real cause → the fix and what it changed.

- Open on the puzzle with its number, and say where the obvious place to look was.
- Each step: what you expected, what you measured, what that ruled in or out.
- The main figure shows the cause (a trace, a breakdown), not the final speed.
- End with the general lesson: how to find this kind of cause on another system.
- Pitfall: telling it in the order you understood it afterwards, which removes the suspense and
  the dead ends. Tell it in the order you walked it.

### 2. Optimization journey

Arc: baseline → change 1 → number → change 2 → number → ... → final table → what mattered.

- Each section: observation (a number) → why it is wrong or surprising → cause, with the evidence
  → fix → result on the same machine → one-line consequence.
- A running chart (the journey) that each section adds a bar to.
- End with the cumulative table and two or three lessons that transfer, as bold imperatives.
- Pitfall: a changelog ("fix 1, fix 2, fix 3"). Lead with the question; group changes by the cause
  they address, and let the biggest surprise be the core section.

### 3. Explainer

Arc: why it matters to the reader → the system in one picture → one section per part or
mechanism → how the parts combine → what it means for code they write.

- Introduce each part once with the one number the reader needs (size, bandwidth, latency), then
  refer back to it by the same name.
- Each section: principle → a small example → an experiment or a measurement that shows it.
- Pitfall: a tour of every part. Keep only what the reader needs for the closing guidance.

### 4. Comparison

Arc: the question and why it matters → the shared model (an explainer section) → one section
per difference → where they really differ → when to use which.

- Same workload on both sides, one machine, one table or figure per comparison. Explain any
  setting that differs.
- Fair to both: use each the way its docs recommend; say what is default and what is opt-in. If
  one side loses to a bug or a missing feature, say so and link the issue. No winner in the title
  unless the data is one-sided.
- Show the mechanism, not only the timing (a trace, a count of compiled programs, an op list).
- End with guidance, not a score: "If your code does X, expect Y; do Z."

### 5. Benchmark report

Arc: what was measured and why → setup (hardware, versions, flags, method) → results per
dimension (load, size, hardware) → what explains the shape → how to rerun.

- Setup comes before any number and is complete enough to rerun.
- One figure per dimension; tables for exact values.
- Pitfall: no explanation. Each results section says why the curve has its shape.

### 6. Claim and evidence

Arc: who I am in this context → the one idea, stated as a claim → context for readers who weren't
there → two or three sections, each one part of the claim → what I'm taking home → where to start.

- Headings are claims or quoted misconceptions, not session names.
- Each section: the concept, evidence (a talk, a code sample, a number), a link to the official
  source, and how it connects to the author's own work.
- Pitfall: a transcript or a schedule. Pick the idea that was still there a week later.

### 7. Tutorial

Arc: what you will have at the end → prerequisites (versions, hardware) → steps, each runnable →
the errors you will hit and the fix for each → what to do next.

- Every block runs as pasted, in order, on a fresh machine. Say what each step should print.
- Pitfall: hiding the errors. The errors you hit are the most useful part.

### 8. Postmortem

Arc: what we expected and why it was reasonable → what we tried → what happened (with numbers) →
why it failed → what we would do differently → what still might work.

- Fair to the idea: show why it was worth trying.
- Pitfall: an apology or a list of excuses. State causes and evidence, as in an investigation.

### Lengths

Rough guides, prose only (not code or tables):

| Style | Words |
|---|---|
| Investigation, optimization journey | 3,000-4,000 |
| Explainer, comparison | 2,500-3,500 |
| Benchmark report | 1,500-2,500 |
| Claim and evidence, postmortem | 1,500-2,500 |
| Tutorial | as long as the steps need |

The core section is the longest and holds the main figure.

## Headings

The section names in this file (setup, core section, ending, what's left) are roles, not headings.
Write each heading for this post, from what the section says (examples, not results):

| Role | A role used as a heading | A heading that carries the post |
|---|---|---|
| Setup | The setup | A laptop GPU, a 7B model, three prompt lengths |
| Core section | Surprise two | The cache was never warm |
| Results | Where it ended up | From 40 to 95 requests a second |
| Decision guide | When to use which | Shard only past eight chips |
| What's left | What's left | Three things I didn't get to |

- A heading is a claim, a question or a concrete noun phrase from this post. A reader who only
  reads the headings should get the story.
- Before drafting, list the headings of every other post (leave out the one being written or
  revised): `grep -HE "^#{2,3} " _posts/*.md | grep -v "<this post's file>"`. Don't reuse one,
  except the functional headings readers scan for: "Further reading", "Try it yourself".
  Published posts keep the headings they have; the rule applies to the post being written.
- Parallel headings inside one post are fine (the three barriers of a claim-and-evidence post);
  the same headings across posts are not.

The same goes for the moves around them: the TL;DR, the "three lessons" ending and the italic
program line are tools, not a template. Use the ones the post needs, in the form that fits it
(a TL;DR of decisions for a journey, of the model for an explainer, none for a postmortem that
has to build up), and vary the order and number when the material asks for it.

## Opening and ending

Opening, in order (drop what doesn't apply). A claim-and-evidence post opens with its own arc
instead: who I am in this context, the claim, then a photo if there is one.

1. *An italic line* when the work belongs to a program, with one clause saying what the program is.
2. The hook: what the thing is in plain terms, and the question.
3. What I did (hardware, software, goal), then the turn if there is one.
4. A sentence that says how the post is laid out ("This post follows that path in the order I
   walked it.").
5. TL;DR, when the reader can act on the result (below).
6. Optionally a short command block for readers who only want the recipe.

Ending, chosen by style: lessons that transfer (investigation, journey), a decision guide
(comparison), a model summary (explainer), how to rerun and what the numbers don't cover
(benchmark report), takeaways and where to start (claim and evidence), next steps (tutorial),
what we would do differently and what still might work (postmortem).
Then, as they apply:

- **What's left:** honest and specific.
- **Upstream:** a table of change → PR link, if anything went upstream.
- **Try it yourself:** only when it fits (below). A block that was run as written, followed by
  one paragraph saying what that run produced and how it differs from the post's numbers.
- **Code link:** when there is no Try it yourself, one line instead: "The code and the commands
  to rerun every number are in [the repo](https://github.com/bzantium/<repo>#reproduce)." The link
  goes to the README's Reproduce section. If a fresh rerun of it came out different from the
  post's numbers, say how in the same paragraph.
- **Further reading:** 3-6 official links.

No section ends on a list of unfinished ideas, except "What's left".

### When a post gets "Try it yourself"

When both hold:

1. **The reader can run it:** on hardware they have or can rent cheaply (a CPU, Colab, one
   accelerator chip), in minutes to tens of minutes.
2. **Running it is the reader's next step:** applying a recipe to their own setup, checking a
   number, following along.

Or as the one exception below: a recipe on a large machine.

| Style | Try it yourself |
|---|---|
| Tutorial | No separate section: the body is the steps |
| Optimization journey, benchmark report | Usually: the recipe and the numbers |
| Comparison | When it runs cheaply |
| Investigation, explainer, claim and evidence, postmortem | Usually not: the code link line |

**The exception:** a post that needs a large machine can still have one when it is a recipe
readers will apply on their own hardware of that size; its first line says what it needs.

## One post or a series

Split when the material holds two stories that each have their own question and their own
reader, or when one part is still in progress. Signs:

- The guideline needs two "promise" sentences, or two styles fight to be the spine.
- The draft passes about 5,000 prose words, or a section needs its own setup to make sense.
- One part's numbers are final and the other's are not.

Each post in a series stands alone: its own TL;DR and setup, a one-line link to the other part,
and no "stay tuned" promises without a plan.

## Titles, subtitles, descriptions

- **Title** names the insight, the question or the claim, not the deliverable. A finding ("The
  Bottleneck Wasn't the Experts") beats a list of contributions ("Four Fixes from 2,336 to N
  Tokens per Second"). A question works for an explainer or a comparison. A tutorial may name the
  task plainly.
- **Subtitle** carries the specifics: model, hardware, software, or the event. When the name is
  what readers search for (an event, a product), it may go in the title after a colon.
- **Description** (cards, search, link previews): one sentence with the one or two concrete
  findings, about 160 characters or less (see `references/site.md`).
- Offer 3-4 candidates in different registers (finding, question, claim) with a recommendation;
  the user decides.

## TL;DR

Use one where the reader can act on the result. Put it after the opening paragraphs, as a
blockquote:

```markdown
> **TL;DR: <what, on what>**
> - **<Decision in bold.>** <Why, in one sentence.>
> - **<Setting.>** `<exact flag or env var>` <what it does; when it is valid>.
> - **Result on <dataset>:** <before> → <after> <unit> at <load> (<x>x), ...
```

Each bullet is something the reader can copy. Flags and env vars are exact, and caveats stay
attached to the flag they limit. If a bullet depends on an unreleased fix, link the PR in that
bullet. An explainer's TL;DR states the model in three to five bullets instead.
