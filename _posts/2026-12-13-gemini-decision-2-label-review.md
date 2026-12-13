---
title: "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"
subtitle: "I asked Gemini Decision 2 whether action labels on NVIDIA's egocentric robot-learning data match their clips. Set the bar on labels you trust and it flags about half of the wrong ones, but few wrong verbs."
description: "Gemini Decision 2 as a first-pass reviewer of NVIDIA Human-1M action labels: about half the wrong labels flagged for one correct label in ten, few wrong verbs."
date: 2026-12-13 21:00:00 +0900
image: /img/posts/20261213/cover.png
thumb: /img/posts/20261213/thumb.jpg
image_alt: "Label cards lined up by how much Gemini Decision 2 doubts them, drawn from real scores: most stay low and pass, while the ones past a dashed bar are lifted into a tray for a person, and about half of the wrong labels (orange) are among them"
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

I know that job. I work on video language models, so reviewing video labels by hand is part of
my job, and human review is slow. If a model could do a fast first pass, and its verdicts
tracked a human reviewer's closely, I could put it to real use. Gemini Decision 2 looked like a
candidate. It is the next model of Google's
[Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/),
which writes no text and instead returns a probability for every option of every question you
ask. In [my last post](https://bzantium.github.io/posts/gemini-decision-judge/) I tried Decision 1
as a judge of text answers. The API also takes video, so I asked Decision 2 the reviewer's question:
does this label match this clip?

I tested it on 200 Human-1M segments, each with its real label and four labels I broke on purpose,
1,000 calls in all. The first question I wrote made Decision 2 doubt almost everything, correct
labels included. The doubt still came in the right order, though, and the rest of the post is how
I turned that order into a reviewer, what it catches, and what it can't see.

> **TL;DR: Gemini Decision 2 as a first-pass reviewer of Human-1M action labels**
> - **Ask one question about the whole label and read the probability, not the answer.** At 0.5
>   it flags 41% of correct labels; ranked by P("not fully correct"), wrong labels come first
>   (AUROC about 0.82).
> - **Set the bar on labels you trust.** With the bar where 9 in 10 correct labels pass, it flags
>   54% of the wrong ones: 69% of labels that describe a different moment, 65% of wrong hands,
>   52% of wrong objects, 29% of wrong verbs.
> - **Keep verbs with a person.** Wrong verbs are caught about as often from the label text alone
>   as with the clip, so that 29% isn't the model watching the video.
> - **Decision 2 over Decision 1.** On the same labels Decision 1 ranks them worse (AUROC 0.74)
>   and, with the bar set the same way, flags 36% of wrong labels.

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

A swapped word never appears in the segment's own label or its neighbors', so "pick up cup" can't
become a different action that also happens in the clip. Here is one segment and its five labels.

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
# pip install google-genai==3.9.0 ; export GEMINI_API_KEY=... DECISION_MODEL=<Decision 2 model name>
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

On the shirt clip it prints 0.069. In the full runs each call also asks a second question, which
kind of mistake the label most likely has (hand, verb, object, or not in the clip); I come back to
it below. A call took about 0.8 s at the median.

**How it was measured.** Every label is one call to Decision 2 at high video resolution, and the
probabilities came back identical when I repeated 150 calls, even with each clip uploaded again.
Bars are set on half of the segments and applied to the other half, so no number is scored on the
labels that set it. Most segments come from one vendor (171 of 200), and segments from one batch
share a camera setup, so the intervals in the repo resample whole batches. The corruption audit,
the per-batch intervals and the commands for every number are in
[the repo](https://github.com/bzantium/gemini-decision-2-label-review).

## The reviewer that doubted everything

Before the full run I tried the question on one segment: its real label and four broken ones.
Decision 2 said "no" to all five. It doubted the real label with probability 0.81 and the broken
ones with 0.87 to 0.98. Read as a verdict, that reviewer is useless: it rejects everything. Read
as a ranking, it was right, since the real label was the one it doubted least.

The first full set of labels had a problem of its own: broken labels differed from real ones in
punctuation and casing, so a reviewer could tell them apart before reading a single word. I
rebuilt every variant, the real labels included, with the same clause-joining code and the
label's own casing, and tightened the rule on swapped words, all before the runs.

On the 200 segments the pattern from the probe held. At the natural cut of 0.5, Decision 2 flagged
84% of the broken labels, and 41% of the real ones too. A reviewer that sends four in ten correct
labels back to a person saves little. But the ranking was good: pick one broken and one real label
at random, and the broken one gets the higher P("not fully correct") about 82% of the time (an
AUROC of 0.82). The scores carry the signal; the 0.5 cut throws it away.

<span class="only-light"><img src="/img/posts/20261213/bar_sweep.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261213/bar_sweep-dark.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span>

My first idea for a sharper reviewer was to stop asking about the label as a whole. A label with
three clauses gives the model three chances to find one that doesn't fit, so I asked about each
clause on its own ("does this happen in the clip?") and took the most doubtful answer. It did
worse: an AUROC of 0.77 against 0.82 for the single question, on the same segments. Splitting the
label lost more than it found, so the rest of the post uses the one whole-label question.

## Set the bar on labels you trust

The fix was not a better question but a better cut. A reviewer's job is to pass good labels, so
the bar should come from good labels: find the score that 90% of real labels stay under, and flag
everything above it. Here each half's bar came from 100 real labels, a number any team that reviews labels already
trusts. On Human-1M the bar sat at a P("not fully correct") of about 0.85.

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
- **Wrong hand** is part picture, part prior. Swapping left and right was flagged 91 times out of
  121 with the clip and still 73 times without it. Swapping "both hands" for one hand was flagged
  38 times out of 79 with the clip and 9 times without. That second kind is the one the model
  actually has to see.
- **Wrong object** sits in between: 103 of 200 with the clip, 67 from the text.
- **Wrong verb** barely needs the clip: 58 of 200 flagged with it, 52 without, and only 26 labels
  flagged both times. Its 29% is mostly the model judging how plausible the words sound.

Why the verbs slip through is visible in the example above. "Smoothen shirt" and "pull shirt" are
both a pair of hands moving across the same cloth; the difference is in the force and the
direction of a few seconds of motion. In an audit of 20 broken labels of each kind against eight
frames of their clips, 12 of the 20 verb swaps couldn't be judged from the frames at all.
Hands and objects are visible in a single frame; many verbs are not.

The same audit showed that some of my corruptions failed. A swapped object was still true of the
clip in 5 of 20 cases, and a label from another moment still described the clip in 3 of 20. A reviewer can't be blamed for passing those, so the
catch rates for objects and moments are, if anything, a little low.

The second question, which kind of mistake the label has, answers right more often than not when
the label is broken: 59% of the time over all four kinds, where a guess would get 25%. That number needs care,
because the model's favorite answer is "wrong verb": it picks it for 51% of real labels, where
nothing is wrong. Its 62% on verb swaps is barely above that habit. Its 74% on wrong hands, a
reason it gives for only 9% of real labels, is the real signal. Read the reason as a hint when it
says "hand", and with suspicion when it says "verb".

One more thing raises the model's doubt that has nothing to do with mistakes: length. Real labels
with three clauses were flagged 24% of the time (9 of 38), against 8% for one clause and 7% for
two. A long label gives the model more to doubt, so long labels will fill more of the review pile
than their share of errors.

## Decision 1, and the resolution knob

Decision 1, the model from my last post, also takes video. On the same 1,000 labels and the same
question at high resolution it ranked worse, with an AUROC of 0.74 against Decision 2's 0.82, and
with the bar set the same way it flagged 36% of the broken labels (and 13.5% of the real ones)
against Decision 2's 54% (and 10.5%). The gap of
0.08 in AUROC holds when whole batches are resampled. On 528 questions of a general video
benchmark (Perception Test, multiple choice), Decision 2 also answered more of them right, 85%
against 73%.

Decision 2 has a resolution setting for video. On a subset of 30 segments, low resolution ranked
labels about as well as high (AUROC 0.80 against 0.81, a difference well inside the noise of 30
segments) with about 40% of the input tokens. If cost matters more than the last bit of accuracy, low is
worth trying; I'd check it on a larger set first.

## A reviewer in the loop

Broken labels are a test I can grade. The question I care about is real labels, so I ran the same
reviewer over 500 more Human-1M segments with their real labels and the same bar. It flagged 67 of
them, 13%. Those are the clips it would send to a person. Whether they are real mistakes or false
alarms I don't know yet: that needs a person to judge them blind, against an equal number it
passed, and I haven't done it. Until then, the 13% is how much review it would ask for, not how
many errors it found.

What I'd take from this into a labeling pipeline:

- **Rank, then cut where your good labels say.** The probability from one whole-label question
  orders labels well; the 0.5 cut does not. A few hundred labels you trust are enough to set the
  bar.
- **Run the same check without the video.** It costs one extra call per label and tells you which
  catches come from the picture. Here it showed that the verb catches mostly don't.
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
