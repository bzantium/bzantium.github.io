# Structure

## What makes a good post here

Taken from well-read technical writing and from what worked in the two reference posts. Read one
or two of these before planning a post of the same kind; each is good at something specific:

| Post | What to take from it |
|---|---|
| [Making Deep Learning Go Brrrr From First Principles](https://horace.io/brrr_intro.html) (Horace He) | A mental model first (compute, memory, overhead), then every later claim refers back to it. The model for Skeleton C. |
| [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) (Thinking Machines) | Opens on a puzzle, rejects the common explanation with an experiment, then builds the real one. Ships a companion library. |
| [Accelerating Generative AI with PyTorch II: GPT, Fast](https://pytorch.org/blog/accelerating-generative-ai-2/) (PyTorch) | One baseline number, then one technique per section, each with its gain and its code. The model for a step-by-step speedup story. |
| [Optimizing AI Inference at Character.AI](https://research.character.ai/optimizing-inference/) | Short, decision-focused: what they changed, why it mattered at their scale, the result. |
| [ThunderKittens](https://hazyresearch.stanford.edu/blog/2024-05-12-tk) (Hazy Research) | Explains hardware (H100 units, memory) in plain words with a personal voice before showing the kernel. |
| [How to Scale Your Model](https://jax-ml.github.io/scaling-book/) (JAX team) | TPU hardware explained with numbers and rooflines; the reference to link for TPU parts. |
| [vLLM v0.6.0 performance update](https://blog.vllm.ai/2024/09/05/perf-update.html), [SGLang Llama 3 benchmarks](https://lmsys.org/blog/2024-07-25-sglang-llama3/) | Benchmark posts: setup stated up front, reproducible commands, results per load. |

What they share:

- **One question carries the post.** "Why is FP8 slower than BF16?", "Why is attention half the
  step for a 256-token request?" The open question is what makes the reader keep going.
- **Show where expectation and reality split.** The Gemma post has two turns: FP8 (the GPU
  answer) was the slowest format, and the bottleneck was masked attention, not the experts.
- **Explain the mechanism with a picture.** A diagram of a 176-wide slice in a 256-wide MXU tile is
  remembered; a table of throughputs is not.
- **Keep real dead ends.** W8A16 gaining 1-5%, SparseCore not starting, DP replicas waiting on each
  other. They make the post read as written by someone who did the work.
- **Two or three decisive tables.** Everything else is a figure or one number in a sentence.
- **One idea per event recap.** Don't transcribe sessions. Pick the idea that was still there a
  week later and use the sessions as evidence for it.

## Skeleton A: technical deep-dive (from experiments)

Reference: `_posts/2026-11-30-gemma4-moe-tpu.md`. Structure it as 기승전결:

| Part | Section | Job | Length |
|---|---|---|---|
| 기 | Program line, hook, TL;DR, The setup | The expectation, what was measured and how, the baseline number | ~500 words |
| 승 | Surprise one, next cheap wins | Wins found by questioning a result | ~900 |
| 전 | Surprise two (the core) | Profile, evidence (kernel names, traces), the fix, the main figure | ~1,100 |
| 전 | Consequence of the fix | Re-measure old answers; what changed | ~600 |
| 결 | Where it ended up; Try it yourself | Final table, lessons, what's left, upstream, commands, further reading | ~600 |

Target about 3,500-3,800 words of prose, not counting code blocks and tables (the Gemma post is
about 3,700 prose words, 4,700 with code). The core section is the longest and holds the main figure.

Opening, in order:
1. *Italic program line* when the work belongs to a program (e.g. TorchTPU Sprint, with one clause
   saying what the program is).
2. Hook: what the thing is in plain terms, and where the obvious place to look for the answer is.
3. What I did (hardware, software, goal), then the turn: "The experts turned out to matter less
   than I expected." Name the two places the wins actually came from.
4. "This post follows that path in the order I walked it." plus what came out of it (e.g. upstream
   PRs).
5. TL;DR blockquote (below).
6. Optionally a short command block for readers who only want the recipe.

Each body section follows one pattern:

> observation (a number) → why it is wrong or surprising → cause, with the evidence (trace,
> kernel name, checkpoint layout) → fix → result (number, same VM) → one-line consequence

No section ends on a list of unfinished ideas, except "What's left".

Ending (in "Where it ended up"):
- One final table: stock vs each step vs best, across loads.
- **Three lessons** that transfer to other models and chips, each a bold imperative with one or two
  sentences: "Check what your matrix unit multiplies." "Profile before you tune." "Re-measure the
  old answers after a fix, and profile again."
- **Scaling or extra hardware** in one short paragraph if it was measured.
- **What's left:** honest, specific.
- **Upstream:** a table of change → PR link.
- "Try it yourself": a block that was run as written on a fresh machine, followed by one paragraph
  saying what that run produced and how it differs from the post's numbers.
- "Further reading": 3-6 official links.

## Skeleton B: event recap or experience post

Reference: `_posts/2025-08-20-google-io-connect-china-2025.md`.

1. **Who I am in this context** (one or two sentences: what I do with the technology).
2. **The event and the one idea I brought home**, stated as a claim. "The rest of this post is the
   evidence for it."
3. Photo.
4. **Context for readers who weren't there:** what kind of event, who it was for, what the main
   stage covered. One paragraph.
5. **Two or three sections, each one part of the claim.** Headings are claims or quoted
   misconceptions ("The first barrier: 'JAX is for researchers'"). Each section: the concept the
   reader takes away, a runnable code sample, a link to the official guide, and how it connects to
   the author's own work.
6. **"What I'm taking home":** three bold one-sentence takeaways, each with a short paragraph.
   One may be personal (being there in person, the GDE role).
7. Photo.
8. **"Here's where I'd start":** three bullets, each a first action plus an official link.
9. A one-line thanks.

Recap don'ts: session-by-session lists, schedules and venue logistics, promotional adjectives
without evidence.

## Skeleton C: comparison or explainer (how X and Y work on Z)

For posts that explain a system and compare two ways of using it, e.g. "How differently do JAX and
TorchTPU work on TPU?". The question is "how does it work and why does it matter", not "what did I
find", so the surprise is smaller and the mental model carries the post.

| Part | Section | Job | Length |
|---|---|---|---|
| 기 | Hook, the question, TL;DR | Why the difference matters to a practitioner; the answer in 3-5 bullets | ~400 words |
| 기 | The hardware (or system) in one picture | The parts the reader needs and nothing more, as one diagram they keep | ~600 |
| 승 | One section per part or mechanism | Principle → how X handles it → how Y handles it → the experiment that shows it | ~600 each |
| 전 | Where they really differ | The one or two differences that change what you write or how fast it runs, with the decisive measurement | ~700 |
| 결 | When to use which; Try it yourself | A short decision guide, caveats, the benchmark repo and commands, further reading | ~500 |

Rules for this type:

- **Build the mental model first, then spend it.** Introduce each hardware part once (e.g. MXU,
  VPU, HBM, host link) with the number the reader needs (size, bandwidth), then refer back to it.
  Each later section names which part it is about.
- **Same experiment, both sides, same machine.** Every comparison runs the same workload on both
  frameworks in one environment and one table or figure. Explain any setting that differs.
- **Fair to both.** Use each framework the way its docs recommend; say when a mode is the
  default and when it is opt-in. If one side loses because of a missing feature or a bug, say
  that, and link the issue. No winner in the title unless the data is one-sided.
- **Show the mechanism, not only the timing.** A trace, a count of compiled programs, an op list,
  a dumped graph. Timings answer "how much"; the mechanism answers "why", which is the point here.
- **End with guidance**, not a score: "If your code does X, expect Y; do Z."

## One post or a series

Split when the material holds two stories that each have their own question and their own
reader, or when one part is still in progress. For the Gemma work, serving results became one post
and kernel optimization was left for a second one. Signs that a split is due:

- The guideline needs two "promise" sentences.
- The draft passes about 5,000 prose words, or a section needs its own setup to make sense.
- One part's numbers are final and the other's are not.

When you split, each post stands alone: its own TL;DR and setup, a one-line link to the other
part, and no "stay tuned" promises without a plan.

## Titles, subtitles, descriptions

- **Title** names the insight or the surprise, not the deliverable. "The Bottleneck Wasn't the
  Experts" beat "Four Fixes from 2,336 to N Tokens per Second" (a list of contributions). "The
  Research Stack Is Becoming Everyone's Stack" states the claim of the recap.
- **Subtitle** carries the concrete specifics: model, hardware, software. An event recap may put
  the event in the title after a colon instead ("...: Notes from Google I/O Connect China 2025"),
  since the event name is what readers search for; the subtitle then names the topics.
- **Description** (cards, search, link previews): one sentence with the one or two concrete
  findings, about 160 characters or less (see `references/site.md`).
- Offer 3-4 candidates with a recommendation; the user decides.

## TL;DR

Use one at the top of a technical post where the reader can act on the result. Put it after the
opening paragraphs, as a blockquote:

```markdown
> **TL;DR: <what, on what>**
> - **<Decision in bold.>** <Why, in one sentence.>
> - **<Setting.>** `<exact flag or env var>` <what it does; when it is valid>.
> - **Result on <dataset>:** <before> → <after> <unit> at <load> (<x>x), ...
```

Each bullet is something the reader can copy. Flags and env vars are exact, and caveats ("valid
only when every request's top-k is 64 or less") stay attached to the flag they limit. If a bullet
depends on an unreleased fix, link the PR in that bullet.
