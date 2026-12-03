---
title: "A Steadier Judge, Not a Better One: Gemini Decision 1 on Human Preference Pairs"
subtitle: "Calibration, order swaps, companion questions and cost per verdict against a prompted Gemini 3.5 Flash-Lite judge, on 1,000 HelpSteer3 preference pairs"
description: "On 1,000 HelpSteer3 pairs, Gemini Decision 1 judges as well as a prompted Flash-Lite, flips less when the responses swap, and costs 3.3x less per verdict."
date: 2026-12-07 15:00:00 +0900
image: /img/posts/20261207/cover-ruler.png
image_alt: "Two bars on one dollar ruler: Flash-Lite at $1.01 and Decision 1 at $0.31 for 1,000 preference pairs judged in both orders, a third of the price"
tags: [Gemini, LLM Judge, Calibration, Evaluation]
---
Pairwise judging is how most of us turn model outputs into preference labels: show a judge two
responses, ask which is better, and use the verdict to rank checkpoints, filter data or train a
reward model. A judge that writes its verdict as text gives you a letter, and at best a
probability it talks itself into. On 2026-11-11 Google released the
[Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)
and its first model, Gemini Decision 1, which writes nothing. It reads one input, answers a set of
questions about it, and returns a probability for every option. Google says those probabilities
have "the lowest calibration error" on its own suite, that questions in one request don't see each
other, and that the model is nearly 5x cheaper than Gemini 3.5 Flash-Lite. Judging is not among
the uses it names.

So I asked it to judge. Decision 1 and a prompted Gemini 3.5 Flash-Lite judged 1,000
human-labeled preference pairs from HelpSteer3, each pair in both orders. The probabilities were
the question I started with, and they turned out not to be the story: on accuracy and calibration
the two judges tie. The difference is in how steady the verdict is, and in what it costs. The
sections follow the questions in the order they came up: are the probabilities honest, do they
survive swapping the two responses, does an answer depend on what else is in the request, and
what does a verdict cost.

> **TL;DR: Gemini Decision 1 vs a prompted Gemini 3.5 Flash-Lite, 1,000 HelpSteer3 pairs, both orders**
> - **As accurate and as calibrated.** 78.6% vs 77.8% agreement with the human label, Brier score
>   0.152 vs 0.156, and the intervals of both differences contain zero. Decision 1 is
>   underconfident, Flash-Lite overconfident.
> - **Steadier under an order swap.** Decision 1's pick changes on 13.2% of pairs when the two
>   responses trade places, Flash-Lite's on 18.3%. Decision 1's changes happen mostly near
>   0.5; Flash-Lite's are often confident reversals.
> - **The same answer to the last bit.** Decision 1's probabilities were bitwise identical on a
>   repeat and beside 99 or 999 other questions about the same input. Flash-Lite changed 7% of its
>   verdicts on a plain repeat.
> - **A third of the price.** $0.31 vs $1.01 per 1,000 pairs judged in both orders at paid list
>   prices. On a free key, Decision 1's documented limit covers 5,000 pairs a day; Flash-Lite
>   stopped at 250.

## Probabilities instead of a written verdict

A Decisions request has one shared `input` and a map of named `questions`. Each question has a
type: `choice` picks one of a few named options, `score` rates on a scale, and `noul` answers a
yes-or-no question. The response gives every option a probability, so a `choice` question with
options `A` and `B` comes back as two numbers that sum to one. There are no output tokens: the
request is billed by its input, and the input includes each question's own text. This is the
whole judge:

<!-- RUN: not run while drafting (no API calls in this phase). Paste-run on a free key before publishing and paste the printed output. The attribute path r.answers[...].probabilities matches google-genai 3.6.1 (_gaos/types/decisions/choiceanswer.py). -->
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
print(r.answers["pref_choice"].probabilities)   # a probability for "A" and for "B"
```

The pairs are 1,000 drawn at random from the 1,920 validation pairs of
[HelpSteer3-Preference](https://arxiv.org/abs/2505.11475) where annotators preferred one response
(general chat, STEM, code and multilingual). Each pair went to both judges twice, once with
response 1 shown as Response A and once with it shown as Response B. The baseline is the model
Google compares against, Gemini 3.5 Flash-Lite, prompted the usual way: the same rendered pair and
the same instruction sentence, with a request for JSON holding the better response and `p_a`, the
probability in percent that A is better. It runs at its defaults, which include
`thinking_level=MINIMAL`. It can't return logprobs (the API answers "Logprobs is not enabled for
this model"), so its stated probability is the only one it has.

Every number below is P(response 1 better): P(A) from the call with response 1 as A, 1 - P(A)
from the call with it as B, averaged and clipped to [0.01, 0.99], then scored against the human
label. Intervals are 95% intervals from a paired bootstrap
over pairs.

## A tie on honest probabilities

A probability is honest if it comes true as often as it says: of all the pairs a judge gives 0.8,
about 80% should be pairs where humans preferred response 1. Two numbers measure this. The Brier
score is the mean squared gap between the probability and the label (0 is perfect; always saying
0.5 scores 0.25). Expected calibration error (ECE) sorts the pairs into 15 equal-width bins of
probability and averages, weighted by bin size, the gap between each bin's mean probability and
how often humans actually preferred response 1 in it. A reliability diagram draws those bins: a
calibrated judge sits on the diagonal.

<span class="only-light"><img src="/img/posts/20261207/reliability.png" alt="Reliability diagrams on 1,000 HelpSteer3 pairs. Decision 1's points lie on a steeper line than the diagonal: mean confidence 0.71 against accuracy 0.79, ECE 0.076. Flash-Lite piles its probabilities at the extremes: mean confidence 0.82 against accuracy 0.78, ECE 0.057." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261207/reliability-dark.png" alt="Reliability diagrams on 1,000 HelpSteer3 pairs. Decision 1's points lie on a steeper line than the diagonal: mean confidence 0.71 against accuracy 0.79, ECE 0.076. Flash-Lite piles its probabilities at the extremes: mean confidence 0.82 against accuracy 0.78, ECE 0.057." loading="lazy"></span>

The two curves miss the diagonal in opposite directions. Decision 1's is steeper than the
diagonal: in its bins above 0.8, humans preferred response 1 at least 97% of the time. It is
underconfident, with an average confidence of 0.71 on pairs it gets right 79% of the time.
Flash-Lite is the other way round. Its stated probabilities cluster on a few round numbers (95
and 10 alone are 39% of its answers), and those numbers claim more than they deliver: average
confidence 0.82, accuracy 0.78.

Summed up, the errors come out about even. The Brier score is 0.152 for Decision 1 and 0.156 for
Flash-Lite, and the interval of the difference, [-0.0145, 0.0048], contains zero. ECE leans the
other way, 0.076 against 0.057, and its interval contains zero too. Accuracy is a tie as well:
78.6% against 77.8%, with the difference between -0.95 and +2.8 points. Picking the longer
response would get 61% on these pairs, so neither judge is just counting words. The one place
Decision 1 is measurably ahead is ranking: its probabilities sort the pairs slightly better
(AUROC 0.873 against 0.857), an edge that doesn't show in accuracy.

So Decision 1's probabilities are not more honest than a prompted Flash-Lite's on this task. They
are differently wrong, and Decision 1's kind of wrong responds well to a simple fix. Its
probabilities are squeezed toward 0.5, so a Platt fit (a two-parameter rescaling of the log-odds)
on a few hundred labeled pairs stretches them back out; the last section has the number.

One caveat on the labels. HelpSteer3 releases only the annotations that agree most, and on every
pair used here all annotators preferred the same response. So "honest" here means honest against
a clear human consensus. On 400 MT-Bench items judged by experts, whose votes can split,
accuracy was again close (86.0% against 84.6%), and there Decision 1's Brier score was lower by
a margin whose interval excludes zero.

## Swap the responses

A judge's probability should be about the content, not about which response it read first. Every
pair went in both orders, so the test is direct: count the pairs where the judge picks response 1
in one order and response 2 in the other.

Decision 1 flips on 13.2% of pairs, Flash-Lite on 18.3%; the difference, 5.1 points, has an
interval of [2.4, 7.7] points. The count understates the difference, because it treats every flip
alike. The figure puts each pair at its two probabilities, one per order: a judge that ignores
order puts every pair on the diagonal, and a flip lands in a shaded corner.

<span class="only-light"><img src="/img/posts/20261207/order_swap.png" alt="For each of 1,000 HelpSteer3 pairs, the judge's probability with response 1 shown first against shown second. Decision 1's dots stay on a band along the diagonal: it flips on 13.2% of pairs, never by 0.5 or more. Flash-Lite's sit in the corners, and 89 pairs jump from one end to the other: 0.2 or less in one order and 0.8 or more in the other; it flips on 18.3%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261207/order_swap-dark.png" alt="For each of 1,000 HelpSteer3 pairs, the judge's probability with response 1 shown first against shown second. Decision 1's dots stay on a band along the diagonal: it flips on 13.2% of pairs, never by 0.5 or more. Flash-Lite's sit in the corners, and 89 pairs jump from one end to the other: 0.2 or less in one order and 0.8 or more in the other; it flips on 18.3%." loading="lazy"></span>

Decision 1's probabilities move a little when the order swaps, and its flips are pairs it was
unsure about anyway: on three quarters of them both orders sit between 0.35 and 0.65, and no pair
moves by 0.5 or more. Flash-Lite's flips are of a different kind. On 89 pairs it says 0.2 or less
in one order and 0.8 or more in the other, a confident verdict in each direction. Averaging the
two orders turns such a pair into a shrug near 0.5, and averaging helps Flash-Lite's calibration a
lot: with one order per pair its ECE is about 0.10 instead of 0.057, while Decision 1's stays near
0.07 either way. Decision 1 can run in one order when the budget is tight;
Flash-Lite's probabilities need both.

## The same bits alone or beside 999 questions

The simplest steadiness test comes first: send the same request twice. Flash-Lite, at its default
settings, changed its verdict on 7% of 200 repeated calls. Decision 1 returned the same
probabilities to the last bit on all 100 repeats.

The API is built for many questions about one input, up to 1,000, and Google's guide says they
"can't see each other, and adding or removing one doesn't change the other answers". For a judge
that is a practical promise: if it holds, the overall verdict, per-criterion verdicts
(correctness, safety, clarity) and paraphrases can share one request, and each answer is the one
you would get by asking alone.

I tested it on 100 of the pairs, with response 1 shown first. The `pref_choice` question went
out alone, then beside 99 related questions about that pair (paraphrases of it, the reversed "Is
Response B better?", and per-aspect versions), then beside 99 short unrelated ones ("Does
Response A contain at least 12 sentences?"), and on 30 pairs beside 999 of those:

| request | pairs | `pref_choice` bitwise identical to alone | input tokens per request |
|---|---:|---:|---:|
| alone, sent again | 100 | 100 | 1,583 |
| +99 related questions on the same pair | 100 | 100 | 7,190 |
| +99 unrelated questions | 100 | 100 | 6,524 |
| +999 unrelated questions | 30 | 30 | 52,935 |

Every answer came back bitwise the same. The guide's claim holds as far as I could push it, and it
holds in the strong sense: not "close", but the same floating-point number. The last column is the
catch, and it leads into cost: each question's text is billed, so on these pairs a request with
1,000 short questions cost about 33 times as much as the question alone. Several criteria about
one pair can share a request without changing any answer, but they are not free.

What I did not test is packing several pairs into one input with one question per pair. That is a
different request, where each question does see the other pairs' text, and the result above says
nothing about it.

## A third of the price per verdict

Decision 1 bills only input tokens, at $0.10 per million on the paid tier. Flash-Lite bills $0.30
per million input tokens and $2.50 per million output tokens, thought tokens included. The two
judges read inputs of similar size, 1,556 tokens per call for Decision 1 and 1,528 for Flash-Lite,
and Flash-Lite adds 19 output tokens for its JSON verdict:

| judge | $ per 1,000 pairs, both orders | pairs a day on a free key |
|---|---:|---:|
| Decision 1 | **0.31** | **5,000** |
| Flash-Lite | 1.01 | 250 |

Per pair, Flash-Lite costs 3.3 times as much (the median over pairs). That is short of Google's
"nearly 5x", because the input prices alone differ by 3x and a judge's input dwarfs its output. On
a free key the gap is wider: Decision 1's documented limit is 10,000 requests a day, while
Flash-Lite stopped at 500.

## When to hand the verdict to Decision 1

Decision 1 doesn't judge more accurately than a prompted Flash-Lite, and its probabilities are no
better calibrated. It judges as well, more steadily and for less, and it gives up the written
reasoning:

| if you need | use | because |
|---|---|---|
| probabilities to threshold or average | Decision 1, rescaled | a Platt fit on 500 pairs cut its ECE on the other 500 from 0.076 to 0.040 (Flash-Lite's: 0.067 to 0.051) |
| one order per pair | Decision 1 | its calibration barely depends on averaging the two orders |
| several criteria per pair | Decision 1, in one request | each answer is bitwise what it would be alone |
| volume on a free key | Decision 1 | 5,000 pairs a day in both orders, against 250 |
| a reason with each verdict | Flash-Lite | Decision 1 returns probabilities, never text |

Where this can break. The labels are clear-consensus labels, and the expert-vote check covers only
400 items. I did not split results by domain or language. Flash-Lite ran at its default, minimal
thinking; more thinking may judge better, and would bill more thought tokens. The question had one fixed
wording.

**How it was measured.** Every call went through `google-genai` 3.6.1 with the SDK's own retries
off, on one project; Decision 1 stayed on the free tier, and Flash-Lite's calls past its free daily
limit ran on the paid tier with the same model and settings. Flash-Lite's repeat noise, the
MT-Bench expert votes, the single-order and Platt-fit numbers and per-call latency are in
[the repo's checks](https://github.com/bzantium/gemini-decision-judge/blob/main/docs/checks.md), and
every request's record and the commands to rerun each number are in
[the repo](https://github.com/bzantium/gemini-decision-judge#reproduce).

## Further reading

- [Gemini Decisions API: Fast, calibrated multimodal decisions](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/) (Google blog)
- [Decisions API guide](https://aistudio.google.com/docs/decisions-api) and
  [API reference](https://aistudio.google.com/api-reference/decisions)
- [HelpSteer3-Preference](https://arxiv.org/abs/2505.11475) (Wang et al., 2025)
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)
  (Zheng et al., 2023)
