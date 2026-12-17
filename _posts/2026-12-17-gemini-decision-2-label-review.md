---
title: "A Second Pair of Eyes for Egocentric Labels: Gemini Decision 2 on NVIDIA Human-1M"
subtitle: "I asked Gemini Decision 2 whether action labels on NVIDIA's egocentric robot-learning data match their clips. Set the bar on labels you trust and it flags about half of the labels I broke on purpose, but it catches few wrong verbs."
description: "Gemini Decision 2 as a first-pass reviewer of NVIDIA Human-1M action labels: about half of deliberately broken labels flagged for one correct label in ten, but it catches few wrong verbs."
date: 2026-12-17 09:00:00 +0900
image: /img/posts/20261217/cover.png
thumb: /img/posts/20261217/thumb.jpg
image_alt: "AI-generated photo: strips of film with first-person shots of hands at work cover a glowing light table, and a loupe rests on one frame for a closer look"
tags: [Gemini, Physical AI, Video, Data Labeling]
---
Five seconds of first-person video: two hands spread a small white shirt flat on a green table
and smooth it, a doll lying beside it. The label under the clip reads "spread shirt on table with
both hands, smoothen shirt with both hands". A person wrote those words, and before the clip
counts as data, someone checks that they match what the hands did.

The clip comes from NVIDIA's [PhysicalAI-Human-1M](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K),
released in November: a million hours of first-person (egocentric) video of people at work,
100,000 hours of it open under CC BY 4.0, used to train its Cosmos and GR00T models so robots can
learn from people instead of from teleoperation. Every few seconds of it carries a label like the
shirt one, and its dataset card describes four quality gates with human review.

I work on video language models, and reviewing video labels by hand is part of my job. It is
slow. If a model could make a fast first pass and tell me which clips to look at first, I could
put it to real use. Gemini Decision 2, which I tested in the Gemini API Early Access Program before its [December 15 launch](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/), looked like a candidate. It is the next model of Google's
[Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/),
which writes no text and instead returns a probability for every option of every question you
ask. In [an earlier post](https://bzantium.github.io/posts/gemini-decision-judge/) I tried Decision 1
as a judge of text answers. The API also takes video, so I asked Decision 2 the reviewer's question:
does this label match this clip?

I tested it on 200 Human-1M segments, each with its real label and four labels I broke on purpose,
1,000 calls in all. Taken at face value, Decision 2's answers sent four in ten correct labels
back for review. Its doubt still came in the right order, though, and the rest of the post is how
I turned that order into a reviewer, what it catches, and what it can't see.

**The short version:** Read Decision 2's probability, not its yes or no. At the default 0.5
cutoff it doubts 41% of correct labels, yet it ranks a broken label above a real one about 82% of
the time, and with the bar set on about 100 trusted labels it sends a person about one correct
label in ten along with about half of the broken ones. On real labels, a blind check of 50 found
17 of the 26 it flagged really wrong, against 3 of the 24 it passed. What it misses is wrong
verbs: it flags only 29% of them, about as many as it flags from the label text alone.

## A label, a clip, a question

A Human-1M label covers one segment of one to ten seconds and holds one to three clauses, each a
verb, an object and a hand, like the shirt label above.
I drew 200 segments with labels of this kind from 29 batches of the open release (the seed is in
the repo), cut each clip at 720p from the main camera, and uploaded it through the Gemini Files
API.

To know which labels are wrong, I made the wrong ones myself. Next to each real label I wrote four
broken copies, each with one kind of mistake an annotator could make:

- **wrong hand:** one clause names the other hand, or one hand instead of both;
- **wrong verb:** one clause's verb is swapped for another verb from the same episode;
- **wrong object:** one clause's object is swapped for another object from the same episode;
- **not in the clip:** the whole label comes from another moment of the same episode.

I picked swap words that appear nowhere in the segment's label or its neighbors', so a broken
label rarely turns out true by accident (how often it still does is in the note below). Here is the shirt clip from the top with its five labels, each with how much Decision 2
doubted it: the probability it gave to "no" when asked whether the label is fully correct.

<figure class="photo">
  <img src="/img/posts/20261217/example-shirt.jpg" alt="Four frames from a five-second first-person clip: two hands spread a small white shirt flat on a green table and smooth it, a doll lying beside it" width="1600" height="225" loading="lazy">
  <figcaption>Four frames of one 5-second Human-1M segment (NVIDIA PhysicalAI-Human-1M-100K, CC BY 4.0).</figcaption>
</figure>

| label | kind | doubt, P("no") |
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
# DECISION_MODEL=gemini-decision-2 (a Decision 1 model name runs the same code)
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

On the shirt clip it prints 0.069, the real label's 0.07 in the table. The median call took 0.7 to 1.2 s
across five runs. Every number in this post comes from calls that also asked a second question, which kind of
mistake the label has (its answers are in the repo). The "no" probability can move a little when
another question shares the call, so set your bar with the same questions you will run.

**How it was measured.** Repeated calls returned identical probabilities. The segments were split in
half: the bar was set on one half's real labels and tested on the other half, then the halves
swapped. Both bars came out near 0.85. Some broken labels turned out to be still true
of the clip, so the object and moment catch rates may be a little low; that check, the intervals
and the commands for every number are in
[the repo](https://github.com/bzantium/gemini-decision-2-label-review).

## A reviewer that doubts too much

On the 200 segments, at the default cutoff of 0.5, Decision 2 flagged
84% of the broken labels, and 41% of the real ones too. A reviewer that sends four in ten correct
labels back to a person saves little. But the ranking was good: pick one broken and one real label
at random, and the broken one gets the higher doubt about 82% of the time (an
AUROC of 0.82). The scores carry the signal; the 0.5 cut throws it away.

<span class="only-light"><img src="/img/posts/20261217/bar_sweep.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261217/bar_sweep-dark.png" alt="Two falling curves of the share of labels flagged as the bar rises. At 0.5 the reviewer flags 84% of wrong labels and 41% of correct ones; at 0.85, where 9 in 10 correct labels pass, it still flags 54% of wrong labels." loading="lazy"></span>

## Set the bar on labels you trust

The first fix I tried was a finer question: ask about each clause on its own and take the most
doubtful answer. It ranked worse, an AUROC of 0.77, so I kept the one question and changed the
cut instead. A reviewer's job is to pass good labels, so the bar should come from good labels:
find the score that 90% of real labels stay under, and flag everything above it. Here the bar
came from 100 real labels, about as many as any team that reviews labels already trusts. On
Human-1M it sat at a doubt of about 0.85.

At that bar Decision 2 flagged about one real label in ten, as designed, and 54% of the broken
ones. That is the reviewer this post is about: it doesn't replace the person, it decides which
clips the person looks at first. In a pile where most labels are right, it sends about a tenth of the pile to a person and still
flags about half of the mistakes, at least of the kinds I broke.

"Half of the mistakes" hides a wide spread, though. The bar caught some kinds of mistake far more
often than others.

<span class="only-light"><img src="/img/posts/20261217/catch_by_type.png" alt="Grouped bars of the share of wrong labels flagged at the 9-in-10 bar: not in the clip 69% with the clip vs 9% from the text alone, wrong hand 65% vs 41%, wrong object 52% vs 34%, wrong verb 29% vs 26%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261217/catch_by_type-dark.png" alt="Grouped bars of the share of wrong labels flagged at the 9-in-10 bar: not in the clip 69% with the clip vs 9% from the text alone, wrong hand 65% vs 41%, wrong object 52% vs 34%, wrong verb 29% vs 26%." loading="lazy"></span>

Wrong verbs are the weak spot, at 29%. The gray bars are the next part of the story.

## What it catches and why it misses

A model can find a wrong label without looking at the clip. "Pick up cup with left hand" might be
less likely than the right-hand version just because most people are right-handed. To see how much
of each catch came from the video, I sent every label again with no clip at all and told the model
to judge from the text alone, with its own bar set the same way on the trusted labels. Those are the gray bars, and the gap between the two bars of a kind
is what the video added.

A label from another moment reads as fine on its own, so the text alone almost never flags it;
only the picture shows it is wrong. A wrong hand is part picture, part prior: the text alone catches
many of them, and the clip adds more. A wrong
object sits in between. A wrong verb gets almost nothing from the clip: the text alone flags
nearly as many, so the 29% can't be credited to the video.

Why the verbs slip through is visible in the example above. "Smoothen shirt" and "pull shirt" are
both a pair of hands moving across the same cloth; the difference is in the force and the
direction of a few seconds of motion. Hands and objects are visible in a single frame; many verbs
are not.

## A reviewer in the loop

Broken labels are a test I can grade. The question I care about is real labels, so I ran the same
reviewer over 500 more Human-1M segments with their real labels and the same bar. It flagged 67 of
them, 13%, a little more than the one in ten the bar was set for. Those are the clips it would
send to a person.

So I became that person. I mixed flagged clips with about as many passed ones, hid which was
which, and judged each label against its clip myself, 50 in all: 26 flagged and 24 passed. Of the
26 flagged labels, 17 were really wrong, most often the object (7) or the action (5). Of the 24
passed labels, 3 were wrong, so it does let some through. Fifty labels is still a small sample: the
share of wrong labels among flagged ones could be anywhere from about 44% to 83%, and among passed
ones from about 3% to 32%. But a gap that wide between the two piles is very unlikely by chance
(one-sided Fisher p < 0.001): on real labels too, the clips it doubted were the ones worth a look.
Scaled to all 500 real labels (67 flagged, 433 passed), those rates also say something less
comfortable: roughly one real label in five may be wrong, and the flagged pile holds a bit under
half of them. The intervals make both figures rough, but the reviewer is a first pass, not a
replacement for one.

What I'd take from this into a labeling pipeline:

- **Rank, then cut where your good labels say.** The probability from one whole-label question
  orders labels well; the 0.5 cut does not. About 100 labels you trust set the bar here.
- **Run the same check without the video.** It costs one extra call per label and tells you which
  catches come from the picture. Here it showed that the verb catches can't be credited to the clip.
- **Break your own labels to test the reviewer.** Corruptions with known mistakes let you measure
  what a reviewer catches per kind of error, before anyone spends time on the flagged clips. Audit
  a sample of them, since some will still be true.

The reviewer has clear limits. Most of the numbers here come from synthetic mistakes, which may be
easier than the ones a tired annotator makes; the real-label check above is small, 50 clips judged
by one person. The labels come
from one dataset, and most from one of its three labeling vendors. The runs used the early-access endpoint (gemini-decision-2-eap) before
launch; the released gemini-decision-2 may score a little differently.

Within those limits, the shirt clip from the top tells the whole story in one place. Its real
label passed, the wrong hand, the wrong object and the label from another moment all went to a
person, and "pull shirt" slipped through.

That is what Decision 2 changes about the check I started with. It doesn't make the check
unnecessary; it changes where my time goes. Instead of watching every clip, I start with the one
in eight it doubts, where about two in three labels in my small blind check were really wrong.
And I know what it can't see: when the hands and the object are right, the verb is still mine to
read. Setting it up takes one question and about 100 labels you trust (every clip and number
here reruns from [the repo](https://github.com/bzantium/gemini-decision-2-label-review#reproduce));
the rest of the pile still needs a person, just later.

## Further reading

- [NVIDIA PhysicalAI-Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K), the dataset card with its quality gates and audit history
- [Gemini Decisions API launch post](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
- [A Steadier, Cheaper Judge: Gemini Decision 1 on Human Preference Pairs](https://bzantium.github.io/posts/gemini-decision-judge/), my first look at the Decisions API
- [NVIDIA at CoRL 2026](https://www.nvidia.com/en-us/events/corl/), with the Video-to-Data challenge
- [EgoOops](https://arxiv.org/abs/2410.05343) and [PREGO](https://arxiv.org/abs/2404.01933), on detecting the performer's mistakes in egocentric procedural video (a different problem from wrong labels)
