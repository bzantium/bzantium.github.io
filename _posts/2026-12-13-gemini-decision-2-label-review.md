---
title: "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"
subtitle: "I asked Gemini Decision 2 whether action labels on NVIDIA's egocentric robot-learning data match their clips. Set the bar on labels you trust and it flags about half of the wrong ones, but few wrong verbs."
description: "Gemini Decision 2 as a first-pass reviewer of NVIDIA Human-1M action labels: about half the wrong labels flagged for one correct label in ten, few wrong verbs."
date: 2026-12-13 21:00:00 +0900
image: /img/posts/20261213/cover.png
thumb: /img/posts/20261213/thumb.jpg
image_alt: "Label cards lined up by how much Gemini Decision 2 doubts them, drawn from real scores: most stay low and pass, while the ones past a dashed bar are lifted into a tray for a person; about half of the wrong labels (teal) are among them, and the rest pass with the correct ones"
tags: [Gemini, Physical AI, Video, Data Labeling]
---
Robots are starting to learn from people. Instead of teleoperating a robot for every skill, labs
record people doing the work from their own point of view and teach models from those videos. In November NVIDIA released
[PhysicalAI-Human-1M](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K): a million
hours of first-person (egocentric) video of people at work, 100,000 hours of it open under CC BY
4.0, used to train its Cosmos and GR00T models. At CoRL in Austin the same month, NVIDIA ran a
[Video-to-Data challenge](https://www.nvidia.com/en-us/events/corl/) on turning exactly this kind of
video into robot policies.

Video alone doesn't teach much. Every few seconds of Human-1M carries an action label written by a
person: "pick up cup with right hand", "straighten cable with both hands". Its dataset card
describes four quality gates with human review, and a 25-week audit history in which 561,000 hours
were accepted against 461,000 hours of gross rejected submissions. Someone watches the clips and
checks the words.

I work on video language models, and reviewing video labels by hand is part of my job. It is
slow. If a model could make a fast first pass and tell me which clips to look at first, I could
put it to real use. Gemini Decision 2, not yet released, looked like a candidate. It is the next model of Google's
[Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/),
which writes no text and instead returns a probability for every option of every question you
ask. In [my last post](https://bzantium.github.io/posts/gemini-decision-judge/) I tried Decision 1
as a judge of text answers. The API also takes video, so I asked Decision 2 the reviewer's question:
does this label match this clip?

I tested it on 200 Human-1M segments, each with its real label and four labels I broke on purpose,
1,000 calls in all. Taken at face value, Decision 2's answers sent four in ten correct labels
back for review. Its doubt still came in the right order, though, and the rest of the post is how
I turned that order into a reviewer, what it catches, and what it can't see.

> **TL;DR: Gemini Decision 2 as a first-pass reviewer of Human-1M action labels**
> - **Ask one question about the whole label and read the probability, not the answer.** At the
>   default 0.5 cutoff it flags 41% of correct labels, yet it still ranks wrong labels above
>   correct ones.
> - **Set the bar on labels you trust.** With the bar where 9 in 10 correct labels pass, it flags
>   54% of the wrong ones: 69% of labels that describe a different moment, 65% of wrong hands,
>   52% of wrong objects, 29% of wrong verbs.
> - **Keep verbs with a person.** It flags only 29% of wrong verbs, and from the label text alone
>   it flags about as many (26%), so the verb catch can't be credited to the video.
> - **Decision 2 over Decision 1.** On the same labels, with the bar set the same way, Decision 1
>   flags 36% of wrong labels.

## A label, a clip, a question

A Human-1M label covers one segment of one to ten seconds and holds one to three clauses, each a
verb, an object and a hand: "spread shirt on table with both hands, smoothen shirt with both hands".
I drew 200 segments with labels of this kind from 29 batches of the open release (the seed is in
the repo), cut each clip at 720p from the main camera, and uploaded it through the Gemini Files
API.

To know which labels are wrong, I made the wrong ones myself. Next to each real label I wrote four
broken copies, each with one kind of mistake an annotator could make:

- **wrong hand:** one clause names the other hand, or one hand instead of both;
- **wrong verb:** one clause's verb is swapped for another verb from the same episode;
- **wrong object:** one clause's object is swapped for another object from the same episode;
- **not in the clip:** the whole label comes from another moment of the same episode.

A swapped word never appears in the segment's own label or its neighbors', so a swap is less
likely to land on something that also happens in the clip (a check of how often it still does is
in the note below). Here is one segment and its five labels.

<figure class="photo">
  <img src="/img/posts/20261213/example-shirt.jpg" alt="Four frames from a five-second first-person clip: two hands spread a small white shirt flat on a green table and smooth it, a doll lying beside it" width="1600" height="225" loading="lazy">
  <figcaption>Four frames of one 5-second Human-1M segment (NVIDIA PhysicalAI-Human-1M-100K, CC BY 4.0).</figcaption>
</figure>

| label | kind | P("not fully correct") |
|---|---|---:|
| spread shirt on table with both hands, smoothen shirt with both hands | real | 0.07 |
| spread shirt on table with **left hand**, smoothen shirt with both hands | wrong hand | 0.97 |
| spread shirt on table with both hands, smoothen **baby pants** with both hands | wrong object | 0.87 |
| hold baby onesie with right hand, straighten baby onesie with left hand | not in the clip | 0.87 |
| spread shirt on table with both hands, **pull** shirt with both hands | wrong verb | 0.24 |

Each call sends one clip and one label, so the model never sees the real label next to a broken
one. A Decisions request has one shared `input` and a map of named `questions`; a `choice`
question lists its options under `criteria` and gets a probability for each. This is the whole
reviewer:

```python
# pip install google-genai==3.9.0 ; export GEMINI_API_KEY=... DECISION_MODEL=<model name>
# Decision 2 is pre-release; without access, a Decision 1 model name runs the same code.
import os
import time

from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})
f = client.files.upload(file="clip.mp4")  # a 1-10 s first-person clip
while f.state.name == "PROCESSING":
    time.sleep(2)
    f = client.files.get(name=f.name)

label = "spread shirt on table with both hands, smoothen shirt with both hands"
r = client.decisions.create(
    model=os.environ["DECISION_MODEL"],
    input=[{"type": "video", "uri": f.uri, "mime_type": "video/mp4", "resolution": "high"}],
    questions={
        "label_ok": {
            "type": "choice",
            "instructions": f'An annotator labeled this first-person video clip with the action label: "{label}". '
                            "Is the label fully correct, with every clause matching the clip in action, object and hand?",
            "criteria": {"yes": "The whole label is correct", "no": "At least one part of the label is wrong"},
        },
    },
)
print(round(r.answers["label_ok"].probabilities["no"], 3))  # how much it doubts the label
```

On the shirt clip it prints 0.069. A call took about 0.8 s at the median. In the full runs each
call also asked a second question, which kind of mistake the label has; I come back to it below.
The "no" probability can move a little when another question shares the call, so set your bar
with the same set of questions you will run.

**How it was measured.** Repeated calls returned identical probabilities, and every bar is set on
half of the segments and scored on the other half. Some broken labels turned out to be still true
of the clip, so the object and moment catch rates may be a little low; that check, the intervals
and the commands for every number are in
[the repo](https://github.com/bzantium/gemini-decision-2-label-review).

## A reviewer that doubts too much

On a one-segment probe before the full run, Decision 2 doubted the real label at 0.81 and the
broken ones at 0.87 to 0.98: a "no" to all five, but in the right order.

On the 200 segments the pattern from the probe held. At the default cutoff of 0.5, Decision 2 flagged
84% of the broken labels, and 41% of the real ones too. A reviewer that sends four in ten correct
labels back to a person saves little. But the ranking was good: pick one broken and one real label
at random, and the broken one gets the higher P("not fully correct") about 82% of the time (an
AUROC of 0.82). The scores carry the signal; the 0.5 cut throws it away.

<span class="only-light"><img src="/img/posts/20261213/bar_sweep.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261213/bar_sweep-dark.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span>

## Set the bar on labels you trust

The first fix I tried was a finer question: ask about each clause on its own and take the most
doubtful answer. It ranked worse, an AUROC of 0.77, so I kept the one question and changed the
cut instead. A reviewer's job is to pass good labels, so the bar should come from good labels:
find the score that 90% of real labels stay under, and flag everything above it. Here each half's
bar came from 100 real labels, a number any team that reviews labels already trusts. On Human-1M the bar sat at a P("not fully correct") of about 0.85.

At that bar Decision 2 flagged about one real label in ten, as designed, and 54% of the broken
ones. That is the reviewer this post is about: it doesn't replace the person, it decides which
clips the person looks at first. In a pile where most labels are right, it flags about a tenth of the pile,
and that tenth holds about half of the mistakes.

"Half of the mistakes" hides a wide spread, though. The bar caught some kinds of mistake far more
often than others.

<span class="only-light"><img src="/img/posts/20261213/catch_by_type.png" alt="Grouped bars of the share of wrong labels flagged at the 9-in-10 bar: not in the clip 69% with the clip vs 9% from the text alone, wrong hand 65% vs 41%, wrong object 52% vs 34%, wrong verb 29% vs 26%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261213/catch_by_type-dark.png" alt="Grouped bars of the share of wrong labels flagged at the 9-in-10 bar: not in the clip 69% with the clip vs 9% from the text alone, wrong hand 65% vs 41%, wrong object 52% vs 34%, wrong verb 29% vs 26%." loading="lazy"></span>

A label from another moment of the episode was flagged 69% of the time, a wrong hand 65%, a wrong
object 52%, and a wrong verb only 29%. The gray bars are the next part of the story.

## What it catches and why it misses

A model can find a wrong label without looking at the clip. "Pick up cup with left hand" might be
less likely than the right-hand version just because most people are right-handed. To see how much
of each catch came from the video, I sent every label again with no clip at all and told the model
to judge from the text alone. Those are the gray bars.

- **Not in the clip** is where the video does the work: 138 of 200 flagged with the clip, 18 from
  the text. A label from another moment reads as fine on its own; only the picture shows it is
  wrong.
- **Wrong hand** is part picture, part prior. A left-right swap is still caught most of the time from
  the text alone (73 of 121, against 91 with the clip). Swapping "both hands" for one hand is caught almost only with the
  clip (38 of 79, against 9 without); that is the kind the model actually has to see.
- **Wrong object** sits in between: 103 of 200 with the clip, 67 from the text.
- **Wrong verb** gets little from the clip: 58 of 200 flagged with it, 52 without. The text alone
  catches nearly as many, so the 29% can't be credited to the video.

Why the verbs slip through is visible in the example above. "Smoothen shirt" and "pull shirt" are
both a pair of hands moving across the same cloth; the difference is in the force and the
direction of a few seconds of motion. In a model-assisted check of eight still frames per
clip, 12 of 20 verb swaps couldn't be judged from the frames at all.
Hands and objects are visible in a single frame; many verbs are not.

The second question, which kind of mistake the label has, leans on a habit: it answers "wrong
verb" for half of the real labels, where nothing is wrong. It rarely blames the hand on a real
label, and usually names the hand when the hand is wrong. Read its answer as a hint, not a
verdict. Long labels also draw more doubt, mostly from the wording, so expect them to fill more of
the review pile.

## Decision 2 against Decision 1

Decision 1, the model from my last post, also takes video. On the same 1,000 labels and the same
question at high resolution it ranked worse, with an AUROC of 0.74 against Decision 2's 0.82, and
with the bar set the same way it flagged 36% of the broken labels against Decision 2's 54%. A
general video benchmark and the resolution settings are in the repo.

## A reviewer in the loop

Broken labels are a test I can grade. The question I care about is real labels, so I ran the same
reviewer over 500 more Human-1M segments with their real labels and the same bar. It flagged 67 of
them, 13%, a little more than the one in ten the bar was set for. Those are the clips it would
send to a person. Whether they are real mistakes or false
alarms I don't know yet: that needs a person to judge them blind, against an equal number it
passed, and I haven't done it. Until then, the 13% is how much review it would ask for, not how
many errors it found.

What I'd take from this into a labeling pipeline:

- **Rank, then cut where your good labels say.** The probability from one whole-label question
  orders labels well; the 0.5 cut does not. About 100 labels you trust set the bar here.
- **Run the same check without the video.** It costs one extra call per label and tells you which
  catches come from the picture. Here it showed that the verb catches can't be credited to the clip.
- **Break your own labels to test the reviewer.** Corruptions with known mistakes let you measure
  what a reviewer catches per kind of error, before anyone spends time on the flagged clips. Audit
  a sample of them, since some will still be true.

The reviewer has clear limits. The mistakes here are synthetic and may be easier than the ones a
tired annotator makes; the real-label check above is the start of testing that. The labels come
from one dataset, and most from one vendor. Decision 2 is pre-release, and its numbers may change
at launch.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemini-decision-2-label-review#reproduce).

## Further reading

- [NVIDIA PhysicalAI-Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K), the dataset card with its quality gates and audit history
- [Gemini Decisions API launch post](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
- [A Steadier, Cheaper Judge: Gemini Decision 1 on Human Preference Pairs](https://bzantium.github.io/posts/gemini-decision-judge/), my first look at the Decisions API
- [NVIDIA at CoRL 2026](https://www.nvidia.com/en-us/events/corl/), with the Video-to-Data challenge
- [EgoOops](https://arxiv.org/abs/2410.05343) and [PREGO](https://arxiv.org/abs/2404.01933), on detecting the performer's mistakes in egocentric procedural video (a different problem from wrong labels)
