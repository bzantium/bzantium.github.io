# Structure

## What makes a good post here

Taken from well-read technical writing (Horace He's "Making Deep Learning Go Brrrr", Thinking
Machines' nondeterminism post, vLLM and SGLang performance posts, Character.AI's inference post)
and from what worked in the two reference posts:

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

## Titles, subtitles, descriptions

- **Title** names the insight or the surprise, not the deliverable. "The Bottleneck Wasn't the
  Experts" beat "Four Fixes from 2,336 to N Tokens per Second" (a list of contributions). "The
  Research Stack Is Becoming Everyone's Stack" states the claim of the recap.
- **Subtitle** carries the concrete specifics: model, hardware, software. An event recap may put
  the event in the title after a colon instead ("...: Notes from Google I/O Connect China 2025"),
  since the event name is what readers search for; the subtitle then names the topics.
- **Description** (cards, search, link previews): one sentence with the 2-3 concrete findings.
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
