---
title: "A Steadier, Cheaper Judge: Gemini Decision 1 on Human Preference Pairs"
subtitle: "Calibration, order swaps, companion questions and cost per verdict against a prompted Gemini 3.5 Flash-Lite judge, on 1,000 HelpSteer3 preference pairs"
description: "On 1,000 HelpSteer3 pairs, Gemini Decision 1 judges as well as a prompted Flash-Lite, flips less when the responses swap, and costs 3.3x less per verdict."
date: 2026-12-07 15:00:00 +0900
image: /img/posts/20261207/cover-dials.png
image_alt: "Two gauges reading one real preference pair asked in both orders: the prompted judge's needle swings from one end of the dial to the other when the two responses swap, while Decision 1's two needles sit almost on top of each other; 89 confident reversals in 1,000 pairs for the prompted judge, none for Decision 1"
tags: [Gemini, LLM Judge, Calibration]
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
>   0.5; Flash-Lite's are often swings from one end to the other.
> - **The same answer to the last bit.** Decision 1's probabilities were bitwise identical on a
>   repeat and beside 99 or 999 other questions about the same input. Flash-Lite changed 7% of its
>   verdicts on a plain repeat.
> - **A third of the price.** $0.31 vs $1.01 per 1,000 pairs judged in both orders at list
>   prices, 3.3x per pair.

## Probabilities instead of a written verdict

A Decisions request has one shared `input` and a map of named `questions`. Each question has a
type: `choice` picks one of a few named options, `score` rates on a scale, and `noul` (the API's
name for a true-or-false question) returns the probability that the answer is true. A `choice`
question gets a probability per option, so one with options `A` and `B` comes back as two numbers
that sum to one. There are no output tokens: the
request is billed by its input, and the input includes each question's own text. This is the
whole judge:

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
print(r.answers["pref_choice"].probabilities)
```

```text
{'A': 0.9828789370888875, 'B': 0.017121062911112504}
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
response would get 61% on these pairs, so neither judge is just counting words.

So Decision 1's probabilities are not more honest than a prompted Flash-Lite's on this task, only
differently wrong: squeezed toward 0.5 where Flash-Lite's are pushed to the ends.

One caveat on the labels. HelpSteer3 releases only the annotations that agree most, and on every
pair used here all annotators preferred the same response. So "honest" here means honest against
a clear human consensus. On 400 MT-Bench items judged by experts, whose votes can split,
accuracy was again close: 86.0% against 84.6%.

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
in one order and 0.8 or more in the other, a confident verdict in each direction. Not all of that
is the order: Flash-Lite also changes 7% of its verdicts when the same request is simply sent
again, so part of its flip count is sampling noise that Decision 1 doesn't have. Either way, the
verdict you get depends on the call.

## The same bits alone or beside 999 questions

The simplest steadiness test is to send the same request twice. Flash-Lite, at its default
settings, changed its verdict on 7% of 200 repeated calls, the noise from the section above.
Decision 1 returned the same probabilities to the last bit on all 100 repeats.

The API is built for many questions about one input, up to 1,000, and Google's guide says they
"can't see each other, and adding or removing one doesn't change the other answers". For a judge
that is a practical promise: if it holds, the overall verdict, per-criterion verdicts
(correctness, safety, clarity) and paraphrases can share one request, and each answer is the one
you would get by asking alone.

I tested it on 100 of the pairs, with response 1 shown first. The `pref_choice` question went
out alone, then beside 99 related questions about that pair (paraphrases of it, the reversed "Is
Response B better?", and per-aspect versions), then beside 99 short unrelated ones ("Does
Response A contain at least 12 sentences?"), and on 30 pairs beside 999 of those. All 230
answers beside companions came back as the same floating-point numbers as the question alone.
The guide's claim holds as far as I could push it, and in the strong sense: not close, but
bitwise.

The catch is in the bill, and it leads into cost. Each question's text is billed as input:

| request | input tokens per request |
|---|---:|
| `pref_choice` alone | 1,583 |
| +99 related questions on the same pair | 7,190 |
| +99 unrelated questions | 6,524 |
| +999 unrelated questions | 52,935 |

A request with 1,000 short questions cost about 33 times as much as the question alone. Several
criteria about one pair can share a request without changing any answer, but each one is billed.

What I did not test is packing several pairs into one input with one question per pair. That is a
different request, where each question does see the other pairs' text, and the result above says
nothing about it.

## A third of the price per verdict

Decision 1 bills only input tokens, at a list price of $0.10 per million. Flash-Lite lists $0.30
per million input tokens and $2.50 per million output tokens, thought tokens included. The two
judges read inputs of similar size, 1,556 tokens per call for Decision 1 and 1,528 for Flash-Lite,
and Flash-Lite adds 19 output tokens for its JSON verdict. Judging 1,000 pairs in both orders costs
$0.31 with Decision 1 and $1.01 with Flash-Lite. Per pair, Flash-Lite costs 3.3 times as much (the
median over pairs). That is short of Google's "nearly 5x", because the input prices alone differ
by 3x and a judge's input dwarfs its output.

## When to hand the verdict to Decision 1

Decision 1 doesn't judge more accurately than a prompted Flash-Lite, and its probabilities are no
better calibrated. It judges as well, more steadily and for less, and it gives up the written
reasoning:

| if you need | use | because |
|---|---|---|
| labels that don't change on a rerun | Decision 1 | its answers are bitwise repeatable |
| verdicts that depend less on order | Decision 1 | fewer flips, mostly near 0.5 |
| several criteria per pair | Decision 1, in one request | each answer is bitwise what it would be alone |
| labels at volume | Decision 1 | a third of the price per verdict |
| a reason with each verdict | Flash-Lite | Decision 1 returns probabilities, never text |

If you threshold the probabilities, rescale them first on a few hundred labeled pairs: a Platt
fit helped both judges, and after it neither came out clearly better calibrated.

Where this can break. The labels are clear-consensus labels, and the expert-vote check covers only
400 items. I did not split results by domain or language. Flash-Lite ran at its default, minimal
thinking; more thinking may judge better, and would bill more thought tokens. The question had
one fixed wording.

**How it was measured.** Every call went through `google-genai` 3.6.1 with the SDK's own retries
off. Flash-Lite's repeat noise next to its order flips, the MT-Bench expert votes, the
single-order and Platt-fit numbers and per-call latency are in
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
