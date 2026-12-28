# Structure

Decide what story the material holds, pick the narrative style that tells it, then fill the
style's arc with this post's own sections. Past posts show the voice, not a template.

## Contents

- What every post does
- Pick the narrative style (styles 1-9 and their arcs)
- Flow templates (T1-T10) and lengths
- Headings
- Opening
- Ending, and when a post gets "Try it yourself"
- One post or a series
- Title, subtitle, description
- The summary block (S1-S10) and the TL;DR box

## What every post does

- **A story, not a changelog.** One question carries the post; show where expectation and
  reality split (or another pull: a model that clicks, a decision the reader faces), explain the
  mechanism with a picture, and keep the real dead ends. Contributions are the ending, not the
  headline.
- **The struggle, told plainly** (F3). The walls come in the order they were hit, each with how it
  was solved. Plain feelings, no melodrama, nothing invented: every event comes from the journal,
  the logs or the owner.
- **Two or three decisive tables;** everything else is a figure or one number in a sentence.

Models of the voice: Horace He's [Making Deep Learning Go Brrrr](https://horace.io/brrr_intro.html)
(explainer), Thinking Machines' [Defeating Nondeterminism](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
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
| **9. Showcase** | Something made with a new model or tool (an album, a painting, a game) and a demo page | The thing itself, how each part was made, and the urge to try it |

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
9. **Showcase** (F13): the thing and its demo link, with the models that made it → why I made it (the motive, "Opening")
   → one section per part of the build, in the order it was made, each leaning on one feature of
   the model and showing it (a clip, an image, a before and after) → practical tips that made it
   work, phrased as what works → the demo page and the other tools behind it → a short "what's
   still not right" (two or three items) → what this opens up. Upbeat and promotional: limits
   become tips, measurements stay in the repo behind one "how I checked" line, and there is no
   twist section about what broke. Every model or tool is named where it did its job. Model:
   [A Gigapixel Day in Seoul](/posts/seoul-nano-banana-3/).
   Pitfall: turning into an investigation of the model's flaws, or a credits list with no build
   story.

## Flow templates: how the post unfolds

The style says what the material is; the flow says in what order the reader meets it. Posts that
all unfold the same way (hook, motive, TL;DR, one wall per section, what's left, repo line,
further reading) read like one template, whatever their topics (F12). Each flow
below is an established structure, with its source. Pick one per post from the ones its style
allows, then check the last three published posts' flows (recorded in their guidelines, or read
their openings and headings): don't use the flow all three used. Record it in the guideline
("Flow") with why.

| # | flow | the order | fits styles | source |
|---|---|---|---|---|
| T1 | **Scene, nut graf, themes, circle kicker** | a concrete scene or moment → the nut graf: what this is about and why read on → body by theme → an ending that returns to the opening scene | 6, 9, 3 | the Wall Street Journal feature formula ([nut graph](https://en.wikipedia.org/wiki/Nut_graph); [Poynter](https://www.poynter.org/archive/2003/the-nut-graf-part-i/)) |
| T2 | **And, But, Therefore** | context (and) → the wall (but) → what I did about it (therefore), repeated per section, each therefore leading to the next but | 2, 1, 8 | Randy Olson, *Houston, We Have a Narrative* ([NCSE](https://ncse.ngo/and-therefore-randy-olson-and-art-science-storytelling-part-1)) |
| T3 | **SCQA, then the pyramid** | situation → complication → the question it raises → the answer → two to four supporting sections that don't overlap → what to do | 4, 6, 1 | Barbara Minto, *The Pyramid Principle* ([Monash guide](https://www.monash.edu/student-academic-success/excel-at-writing/how-to-write/business-paper-using-the-minto-approach)) |
| T4 | **Inverted pyramid** | the result and what it means first → the most important details → background and the rest, so any cut from the bottom still leaves a whole post | 5, 4, 3 | news writing; NN/g ([inverted pyramid](https://www.nngroup.com/articles/inverted-pyramid/)) |
| T5 | **Ki, seung, jeon, gyeol (기승전결)** | set up the thing → develop it → a turn that changes how you see it (a new angle, not a failure) → bring the parts together | 9, 3 | kishōtenketsu, from classical four-line poetry ([overview](https://en.wikipedia.org/wiki/Kish%C5%8Dtenketsu)) |
| T6 | **IMRaD** | why this question → how it was measured, before any number → results by dimension → what explains them and what they don't cover | 5, 4 | the research-article norm ([JMLA study](https://pmc.ncbi.nlm.nih.gov/articles/PMC442179)) |
| T7 | **AIDA** | attention (the thing at its best) → interest (how it works) → desire (what you could make with it) → action (try it, with the link and the first step) | 9 | E. St. Elmo Lewis's sales funnel ([AIDA](https://en.wikipedia.org/wiki/AIDA_(marketing))) |
| T8 | **Learn by doing** | what you'll have → prerequisites → steps, each with what it should print → errors and fixes → next steps | 7 | Diátaxis tutorials ([diataxis.fr](https://diataxis.fr/start-here/)) |
| T9 | **Blameless postmortem** | summary and impact → timeline → root causes → what went well, what went wrong, where we got lucky → action items | 8 | Google SRE ([postmortem culture](https://sre.google/sre-book/postmortem-culture/)) |
| T10 | **Press release, then FAQ** | the launch as a short news story (what, for whom, a quote, how to start) → the questions readers will ask, answered | 9, 6 | Amazon Working Backwards ([Werner Vogels](https://www.allthingsdistributed.com/2006/11/working_backwards.html)) |

Pairings that work: T1 with summary S3 or S7; T2 with S1 or S2; T3 with S3 or S6; T4 and T6 with
S5; T5 and T7 with S7; T8 with S8; T9 with S10; T10 with S4 and S9.

Rules for every flow:

- "What every post does", "Opening" and "Ending" hold in every flow.
- A flow decides the order, not the voice: a T9 postmortem still reads as a story, a T7 showcase
  still has a build story in its interest part.
- The arcs above are the default flow of each style; a different flow from the table is fine when
  it fits the material better, and preferred when the last three posts all used the default.

**Lengths** (prose only): investigation, journey 3,000-4,000 words; explainer, comparison
2,500-3,500; showcase 2,000-3,000; benchmark report, claim and evidence, postmortem 1,500-2,500; tutorial as long as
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
- A heading stands on its own. A relative name (hard, easy, new, second) needs its pair in the
  post; when an edit removes the pair, rename the section after what it is (F17).
- Before drafting, list the other posts' headings:
  `grep -HE "^#{2,3} " _posts/*.md | grep -v "<this post's file>"`. Reuse none except the
  functional ones readers scan for: "Further reading", "Try it yourself". Published posts keep
  theirs. Parallel headings inside one post are fine.

The summary block, the "three lessons" ending and the italic program line are tools, not a template: use
the ones this post needs, in the form that fits it ("The summary block" below).

## Opening

Drop what doesn't apply; a claim-and-evidence post opens with its own arc instead.

1. *An italic line* when the work belongs to a program, with a clause saying what the program is.
2. **The hook** (F1): what the thing is in plain terms, and the question. It sits inside the
   narrative, never as a lone line at the top, and any number in it is set up first (what the
   recipe needed, what I had) so the reader knows what it measures.
3. **The motive** (F2), in the author's real situation: I wanted to reproduce X; I didn't have Y;
   so I tried Z. Never abstract curiosity ("I wanted to know how much hardware it really needs"),
   and only a motive the user stated.
4. What I did (hardware, software, goal), then the turn if there is one.
5. One sentence on how the post is laid out.
6. The summary block, in the form that fits the post ("The summary block" below), or none.
7. Optionally a short command block for readers who only want the recipe.

## Ending

Ending by style: transferable lessons (investigation, journey), a decision guide (comparison), a
model summary (explainer), how to rerun and what the numbers don't cover (benchmark report),
takeaways and where to start (claim and evidence), next steps (tutorial), what we'd do
differently (postmortem).

- **Earned by the body** (F4): no slogan, and no claim larger than the results show. If the body
  says "most of the way", the close can't say the hardware was "optional". Check the last
  paragraph and the last heading against the results section.
- **The last paragraph concludes** (F11): it closes what the post set out to do, in a sentence the
  reader can carry away. That is the question or motive it opened with when there is one;
  otherwise the opening's promise (for a showcase, what the thing adds up to or what the reader
  can now make; for a tutorial, what the reader can now do and where to go next). A replay of
  numbers, a list or a bare repo pointer is not an ending, and "no slogan" is not a reason to end
  flat: a plain conclusion is neither.

Then, as they apply:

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
part's numbers are final and the other's aren't. Each part stands alone (its own setup and summary block,
a one-line link to the other), with no "stay tuned" without a plan.

## Title, subtitle, description

- **Title** names the insight, question or claim, not the deliverable: "The Bottleneck Wasn't the
  Experts" beats "Four Fixes from 2,336 to N Tokens per Second". A tutorial may name the task.
- **Subtitle** carries the specifics (model, hardware, software, event). A searched-for name (an
  event, a product) may go in the title after a colon.
- **Description:** one sentence with the one or two concrete findings, about 160 characters.
- Offer 3-4 candidates in different registers (finding, question, claim) and recommend one.

## The summary block: pick a form

Every post has at most one summary block after the opening paragraphs, but it is **not always a
TL;DR**, and S10 (none) is a real choice: keep a block only if it tells the reader something the
opening and the headings don't (F18). Posts that all open with the same `> **TL;DR: ...**` box read like a template (F12). The forms below are established ones, each from a source that uses or teaches it.
Pick the form from the narrative style and the flow, then check the last three published posts
(`grep -n -m1 -E "^> \*\*|^\*\*" _posts/<last three>`): don't use the form all three used unless
the style below demands it. Record the choice and why in the guideline ("Summary form").

| # | form | fits | shape | source |
|---|---|---|---|---|
| S1 | **TL;DR box** | optimization journey, recipe: the reader copies flags or numbers | blockquote, 3-5 bullets (below) | the common tech-blog convention; this blog's earlier posts |
| S2 | **Key takeaways** | investigation, lessons learned, a post with several transferable points | `**Key takeaways**` then 3-5 complete, self-standing sentences, each something to act on or think about, not a teaser | InfoQ article guidelines ([infoq.com/guidelines](https://www.infoq.com/guidelines/)) |
| S3 | **Bottom line up front** | claim and evidence, explainer: one answer to a question the opening has already posed | one bold-led paragraph of 2-4 sentences (`**The short version:** ...`), no bullets; only after the problem is set up | BLUF, US Army Regulation 25-50 ([overview](https://en.wikipedia.org/wiki/BLUF_(communication))); Garner's caveat: problem first, then the answer |
| S4 | **What's new / Why it matters** | a first look at a new model, release or API | two or three bold signposts, one or two sentences each: `**What's new:**`, `**Why it matters:**`, optional `**Go deeper:**` with links | Axios Smart Brevity ([axioshq.com/smart-brevity](https://www.axioshq.com/smart-brevity)) |
| S5 | **Numbers at a glance** | benchmark report, comparison with 3-6 headline numbers | a small table (one row per option, the key column bold) and one sentence on how to read it | NN/g: summaries and bulleted highlights up top ([inverted pyramid](https://www.nngroup.com/articles/inverted-pyramid/)) |
| S6 | **Decision rule** | comparison, "which should I use" | an `if you need ... / use ... / because ...` table early in the post, not only at the end | the decision-guide ending of this skill, moved up front |
| S7 | **Start here** | showcase (style 9), build story, demo-first posts (an album, a painting, a game) | the demo itself (embed, image or link), then "what to try first": 3-4 things to open, play or look for, each a link or a moment | demo-first launch posts; lead with the artifact (inverted pyramid applied to a demo) |
| S8 | **What you'll build** | tutorial | the end result (screenshot or output), then the steps as a numbered list that matches the headings | Diátaxis: tutorials teach by doing, the reader sees where they are going ([diataxis.fr](https://diataxis.fr/start-here/)) |
| S9 | **Questions you might have** | showcase or launch post whose readers will ask the same few things (cost, license, can I use it) | no box up top; near the end, 3-6 bold questions, each answered in one or two sentences | Amazon Working Backwards PR/FAQ ([Working Backwards](https://www.allthingsdistributed.com/2006/11/working_backwards.html)) |
| S10 | **None** | postmortem, short notes, a narrative that has to build up | the hook paragraph carries the point | inverted pyramid's limit: some stories need the buildup (Garner) |

S9 is an ending form and can pair with S4 or S7 at the top; every other form is used alone.

Rules for every form:

- It sits after the hook and motive ("Opening"), never as the first lines.
- It says the post's one point; bullets, rows or questions are things the reader can act on, look
  at or ask.
- A showcase never opens on a findings list: its summary is the thing to try, and the tips come in
  the body.
- The ending varies the same way: "Further reading" stays (readers scan for it), but the line
  before it fits the post (a repo link for a benchmark, "made with" credits for a showcase, the
  next step for a tutorial, S9 for a launch) instead of the same repo sentence every time.

### TL;DR box

When the reader copies flags or numbers:

```markdown
> **TL;DR: <what, on what>**
> - **<Decision in bold.>** <Why, in one sentence.>
> - **<Setting.>** `<exact flag or env var>` <what it does; when it is valid>.
> - **Result on <dataset>:** <before> → <after> <unit> at <load> (<x>x), ...
```

Each bullet is something to copy: exact flags, caveats attached to the flag they limit, a PR link
on any bullet that depends on an unreleased fix. An explainer that uses a box states the model in
three to five bullets.
