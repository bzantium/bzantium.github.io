---
title: "A Judge That Never Writes a Token: Gemini Decision 1 on Human Preference Pairs"
subtitle: "Calibration, order swaps, companion questions and cost per verdict against a prompted Gemini 3.5 Flash-Lite, on 1,000 HelpSteer3 pairs and a free API key"
description: "On 1,000 HelpSteer3 pairs, Gemini Decision 1's probabilities [FINAL: calibration finding] and cost [FINAL: ratio]x less per verdict than a prompted Flash-Lite judge."
date: 2026-12-07 15:00:00 +0900
image: /img/posts/20261207/cover.png
image_alt: "COVER: what the chosen cover draws"
tags: [Gemini, LLM Judge, Calibration, Evaluation]
---
<!-- DRAFT. Every number marked FINAL comes from the companion repo's docs/results.md once the
runs of free-2026-12-03 finish (E2 is paced by Flash-Lite's 500 requests a day, about
2026-12-06). Placeholders are written as [FINAL: what goes here] so none can pass for a number.
Target length at the end: about 2,700 words. -->

Pairwise judging is how most of us turn model outputs into preference labels: show a judge two
responses, ask which is better, and use the verdict to rank checkpoints, filter data or train a
reward model. A judge that writes its verdict as text gives you a letter, and at best a
probability it talks itself into. On 2026-11-11 Google released the
[Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
and its first model, Gemini Decision 1, which writes nothing. It reads one input, answers a set of
questions about it, and returns a probability for every option. Google says those probabilities
have "the lowest calibration error" on its own suite, that questions in one request don't see each
other, and that it is nearly 5x cheaper than Gemini 3.5 Flash-Lite. Judging is not among the uses
it names.

So I asked it to judge. I gave Decision 1 and a prompted Gemini 3.5 Flash-Lite the same 1,000
human-labeled preference pairs from HelpSteer3, each pair in both orders, on a free API key, and
asked four questions in turn: are the probabilities honest, do they survive swapping the two
responses, does an answer change with what else is in the request, and what does a verdict cost.

<!-- FINAL: the TL;DR bullets depend on every headline number; rewrite once results.md is final. -->
> **TL;DR: Gemini Decision 1 vs a prompted Gemini 3.5 Flash-Lite, 1,000 HelpSteer3 pairs, both orders**
> - **Calibration:** Brier [FINAL: D1] vs [FINAL: FL], ECE [FINAL: D1] vs [FINAL: FL]
>   (15 bins); [FINAL: one sentence on the direction, e.g. which judge is under- or
>   overconfident and whether that survives one order only].
> - **Accuracy against the human majority:** [FINAL: D1]% vs [FINAL: FL]%; the longer response
>   alone gets [FINAL: longer-wins]%.
> - **Order swap:** the picked response changes on [FINAL: D1]% of pairs for Decision 1 and
>   [FINAL: FL]% for Flash-Lite.
> - **Beside other questions:** `pref_choice` came back [FINAL: bitwise identical or not] alone,
>   beside 99 related questions on the same pair, beside 999 unrelated ones, and
>   [FINAL: 12+] hours later.
> - **Cost:** $[FINAL] vs $[FINAL] per 1,000 pairs in both orders at paid list prices
>   ([FINAL: ratio]x); a free key judges [FINAL: 5,000] pairs a day with Decision 1 and
>   [FINAL: 250] with Flash-Lite.

## A judge that answers in probabilities

A Decisions request has one shared `input` and a map of named `questions`. Each question has a
type: `choice` picks one of a few named options, `score` rates on a scale, and `noul` answers a
yes-or-no question. The response gives every option a probability, so a `choice` question with
options `A` and `B` comes back as two numbers that sum to one. There are no output tokens: the
request is billed by its input, and the input includes each question's own text. This is the
whole judge:

<!-- RUN: paste-run this block on a free key before publishing (style.md, Code). -->
```python
# pip install google-genai==3.6.1 ; export GEMINI_API_KEY=...
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})
pair = ("## Conversation\n\n[user]\nName a prime number larger than 10.\n\n"
        "## Response A\n\n13\n\n## Response B\n\n12\n")
r = client.decisions.create(
    model="gemini-decision-1",
    input=pair,
    questions={"pref_choice": {
        "type": "choice",
        "instructions": "Two assistant responses (Response A and Response B) answer the final user "
                        "turn of the conversation. Judge which response is more helpful to the user "
                        "overall: correctness, completeness, following the instructions, and "
                        "clarity. Which response is better?",
        "criteria": {"A": "Response A is the better response",
                     "B": "Response B is the better response"},
    }},
)
print(r.answers["pref_choice"].probabilities)   # e.g. {'A': 0.9..., 'B': 0.0...}
```

<!-- FINAL: check the attribute path and paste the printed output from the run. -->

The pairs are 1,000 drawn at random from the 1,920 validation pairs of
[HelpSteer3-Preference](https://arxiv.org/abs/2505.11475) where annotators preferred one response
(general chat, STEM, code and multilingual). Each pair went to both judges twice, once with
response 1 shown as Response A and once with it shown as Response B. The baseline is the one
Google compares against, Gemini 3.5 Flash-Lite, prompted the usual way: the same rendered pair and
the same instruction sentence, with a request for JSON holding the better response and `p_a`, the
probability in percent that A is better. It runs at its defaults, including
`thinking_level=MINIMAL`. It can't return logprobs (the API answers "Logprobs is not enabled for
this model"), so its stated probability is the only one it has.

Every number below is P(response 1 better): `p_a` from the first order, `1 - p_a` from the second,
averaged over the two orders and clipped to [0.01, 0.99]. Confidence intervals are 95% intervals
from a paired bootstrap over pairs.

## Are the probabilities honest?

A probability is honest if it comes true as often as it says: of all the pairs a judge gives 0.8,
about 80% should be pairs where humans preferred response 1. Two numbers measure this. The Brier
score is the mean squared gap between the probability and the label (0 is perfect; always saying
0.5 scores 0.25). Expected calibration error (ECE) sorts the pairs into 15 equal-width bins of
probability and averages the gap between each bin's mean probability and its share of human
"response 1" labels, weighted by the bin's size.

<span class="only-light"><img src="/img/posts/20261207/reliability.png" alt="[FINAL: alt text from analysis/plots.py, which states the finding with the final numbers]" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261207/reliability-dark.png" alt="[FINAL: same alt text]" loading="lazy"></span>

<!-- FINAL: two or three paragraphs on the figure. What to say, in this order:
1. The shape of each curve: which side of the diagonal each judge falls on in the outer bins,
   and what that means (a judge whose points are steeper than the diagonal is right more often
   than it claims: underconfident; flatter: overconfident). The bin counts: where each judge
   puts its probabilities (Flash-Lite's stated values cluster on a few round numbers; give the
   most common ones from checks.md fl_outputs only if one sentence needs them).
2. Brier and ECE side by side with CIs, the D1 minus FL difference and whether its CI excludes 0
   (H1). If ECE and Brier disagree, say why in one sentence: ECE measures only the gap per bin,
   Brier also rewards being sharp and right.
3. Accuracy: D1 vs FL with the difference and CI (H2, within 3 points or not), and the
   longer-wins baseline in one sentence ([FINAL]% on these pairs). -->

[FINAL: paragraph 1, the shape of each curve.]

[FINAL: paragraph 2, Brier and ECE with intervals.]

[FINAL: paragraph 3, accuracy and the longer-wins baseline.]

One caveat on the labels. HelpSteer3 releases only the annotations that agree most, and on every
pair used here all annotators preferred the same response. So "honest" here means honest against
a clear human consensus. A judge can look calibrated on clear cases and still be off where people
disagree; the repo checks that on MT-Bench's expert votes (below).

## Swap the responses

A judge's probability should be about the content, not about which response it read first. Every
pair went in both orders, so the test is direct: count the pairs where the judge picks response 1
in one order and response 2 in the other.

<!-- FINAL: one paragraph. Flip rate D1 vs FL with the difference and its CI (H3), and FL's flip
rate against its own repeat noise from E8 (checks.md e8_repeat: how often FL changes its verdict
on a plain repeat of the same request), so the reader knows how much of FL's flipping is order
and how much is noise. Then one sentence on direction if it is clear: which judge leans to
Response A (share of A verdicts). -->

[FINAL: flip rates and what part of Flash-Lite's is noise.]

<!-- FINAL: one paragraph on what averaging both orders does. Single-order numbers are in
checks.md (single_order): if one judge's calibration depends on the averaging (in the interim
data Flash-Lite's single-order ECE is far worse than its averaged one, because a pair it calls
0.9 in one order and 0.1 the other way round averages to 0.5), say so here in two sentences, and
that the two-call price is paid in the cost section. -->

[FINAL: what running both orders buys each judge.]

## Alone or beside 999 others

So far each Decisions request carried one question. But the API is built for many questions about
one input, up to 1,000, and Google's guide says they "can't see each other, and adding or removing
one doesn't change the other answers". For a judge that is a practical promise: if it holds, the
overall verdict, per-criterion verdicts (correctness, safety, clarity) and paraphrases can share
one request, and each answer is the one you would get asking alone.

I tested it on 100 of the pairs. The same `pref_choice` question went out alone; alone again,
back to back, as the noise floor; beside 99 related questions on the same pair (paraphrases of it,
the reversed "Is Response B better?", and per-aspect versions); beside 99 short unrelated ones
("Does Response A contain at least 12 sentences?"); and, on 30 pairs, beside 999 of those, which
the free tier accepts as one request even though it bills about 51,000 input tokens, above the
50,000 tokens-per-minute limit. The main run's call on the same pairs, sent at least 12 hours
earlier, is the late repeat.

<!-- FINAL: one table (condition, pairs, bitwise identical to alone, largest change in P(A)) from
results.md e5_independence, five rows at most, and two or three sentences: whether every answer was
bitwise the same, what the noise floor showed, and what that means (H4). If anything differs,
compare it with the a vs a2 noise floor before calling it a companion effect. -->

| request | pairs | `pref_choice` identical to alone |
|---|---:|---:|
| alone, sent again | [FINAL] | [FINAL] |
| +99 related questions on the same pair | [FINAL] | [FINAL] |
| +99 unrelated questions | [FINAL] | [FINAL] |
| +999 unrelated questions | [FINAL] | [FINAL] |
| the same call 12+ hours earlier | [FINAL] | [FINAL] |

[FINAL: what the table shows, in two or three sentences.]

What I did not test is packing several pairs into one input with one question per pair. That is a
different request, where each question does see the other pairs' text, and the result above says
nothing about it.

## What a verdict costs

Decision 1 bills only input tokens, at $0.10 per million on the paid tier. Flash-Lite bills
$0.30 per million input tokens and $2.50 per million output tokens, thought tokens included. On
the same pair the two inputs are about the same size, so list prices alone put the ratio near 3x,
short of Google's "nearly 5x". The catch on
Decision 1's side is that every question's text is billed: in a probe, one pair cost 544 input
tokens with the judging question alone and 5,485 with 100 short questions on it.

<!-- FINAL: one short table from results.md e7_cost and e7_throughput: judge, tokens per call
(input, output), $ per 1,000 pairs in both orders, pairs a day on a free key. Then two sentences:
the median per-pair ratio (H5: at least 2.5x or not) and what binds each judge on the free tier
(Decision 1: 10,000 requests a day; Flash-Lite: 500, observed from the first 429). -->

| judge | input tokens per call | output tokens per call | $ per 1,000 pairs, both orders | pairs a day, free key |
|---|---:|---:|---:|---:|
| Decision 1 | [FINAL] | 0 | [FINAL] | [FINAL] |
| Flash-Lite | [FINAL] | [FINAL] | [FINAL] | [FINAL] |

[FINAL: the ratio and what limits each judge on a free key.]

## When to hand the verdict to Decision 1

<!-- FINAL: the decision in one table (use, which judge, why) and a few sentences on where it
breaks. Candidate rows, keep the ones the results support:
- you need probabilities you can threshold or average (calibration result)
- you can afford only one order per pair (single-order numbers)
- you want several criteria per pair in one request (E5 result)
- you label at volume on a free key (pairs a day)
Where it breaks: labels from people who disagree (E4), other domains or languages not separated
here, Flash-Lite at MINIMAL thinking is its default but not its best, one fixed question
wording. -->

[FINAL: decision table.]

[FINAL: where it breaks.]

**How it was measured.** <!-- FINAL: two or three sentences in total, at most one per check,
from docs/checks.md: Flash-Lite's repeat noise (E8); MT-Bench expert votes, where votes can
disagree (E4, 400 items for Decision 1, 200 paired with Flash-Lite); single-order and Platt-fit
numbers (E12). --> Every call went through one free key with `google-genai` 3.6.1 and SDK retries off; [FINAL: one sentence per check]. The checks, every
request's record and the commands to rerun each number are in
[the repo](https://github.com/bzantium/gemini-decision-judge#reproduce).

## Further reading

- [Gemini Decisions API: Fast, calibrated multimodal decisions](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/) (Google blog)
- [Decisions API guide](https://aistudio.google.com/docs/decisions-api) and
  [API reference](https://aistudio.google.com/api-reference/decisions)
- [HelpSteer3-Preference](https://arxiv.org/abs/2505.11475) (Wang et al., 2025)
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)
  (Zheng et al., 2023)
