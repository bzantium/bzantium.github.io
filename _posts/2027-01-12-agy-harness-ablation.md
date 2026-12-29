---
title: "Taking Apart Google's Agent Harness: In agy, Gemini Leans on the Recovery Turn, Not the Manual"
subtitle: "agy (1.6.4) with gemini-4-neon on long coding sessions, one part removed at a time: the IDE manual and multi-agent tools, the recovery turn after a failed response, the thinking level, and, in a chart pilot, the agent's view of its own renders"
description: "Cutting agy's IDE manual and multi-agent tools changed no score we could detect. Stripping its one-sentence reply to a failed response made all 6 sessions on the two tasks where responses failed end in an error."
date: 2027-01-12 09:00:00 +0900
image: /img/posts/20270112/cover.png
thumb: /img/posts/20270112/thumb.jpg
image_alt: "AI-generated photo (Gemini): a glowing glass four-pointed star shaped like the Gemini logo rests in a small brass cradle, the one part still holding it, fixed to a rainbow arch shaped like the Antigravity logo; a thick closed manual and a few spare modules sit out of focus to the side, unused. The marks are the products' logos."
tags: [Gemini, AI Agent, Benchmark]
---
Every time the Antigravity CLI, `agy` (1.6.4), Google's own terminal agent, calls Gemini, it sends the
same large package: a system prompt of about 15,000 characters, fifteen tool declarations worth
another 33,000, and a set of rules for what to do when a call goes wrong. Most of that package
describes an app with artifacts, slash commands and a team of subagents. On a long coding task
in a terminal, how much of it does the model actually use?

In [the previous post](/posts/gemini-harness-anatomy/) I ran one Gemini model inside three
harnesses. The harness barely moved what passed; the loop around the model decided which runs
survived. agy is the natural place to push on that result, because it is the harness Google
ships for its own model. So I took it apart: with Google's `gemini-4-neon` at agy's default
settings, I removed one part at a time on long coding sessions from SlopCodeBench and
Terminal-Bench, measured what each removal did to Gemini's results and cost, and then read the
transcripts for why.

**Key takeaways**

- **The manual and the multi-agent tools can go.** Dropping the app sections of agy's system
  prompt, shortening its tool descriptions and removing its six multi-agent tools changed the
  score on 10 SlopCodeBench problems by no amount we could detect at this scale. In 58 full
  sessions Gemini never called those tools.
- **The recovery turn carries sessions through failed responses.** Failed responses were rare at
  default settings, and agy answered each one with a one-sentence recovery turn. With that turn
  stripped, so that agy resent the identical request, every session on the two Terminal-Bench
  tasks where responses failed in both arms ended in an error (6 of 6). With the full harness, 5
  of the 6 sessions on those tasks hit a failure and all 6 ended normally.
- **Low thinking was enough here.** On the same SlopCodeBench problems, low thinking lost no score
  we could detect against agy's default high (-0.002), at about a quarter of the cost.
- **The rest of the machinery mostly stayed idle.** History compaction never fired, output
  trimming fired in a few sessions, and in a chart pilot Gemini's view of its own renders was a
  backup: it reads the target's pixels in code before it draws anything.

## What agy sends, and how I took it apart

agy's system prompt is mostly a manual for an app: seven sections on artifacts, slash commands,
messaging, subagents, skills, CLI overrides and the transcript make up about 12,000 of its 15,000
characters. The tools include a shell (`run_command`), file reads and edits, and six multi-agent
tools (subagents, a swarm of workers, workflows, messages between agents). Around the model sits
the loop. Rate-limit and 503 errors are resent; a 500 ends the run. A response that fails (cut off
at the output cap of 65,536 tokens, blocked, or empty) is discarded and answered with a
**recovery turn**, a short user turn that tells the model its attempt failed. The turn counts down
retries (the first says three remain), but that counter did not bound the session: agy ended it at
the fifth or sixth failure. After a cut-off the turn reads:

```text
Error: A response attempt was discarded because its combined reasoning and output exceeded the output token limit
Please keep your reasoning and response shorter
Retries remaining: 3
```

Each experiment pairs a **full** run of agy, untouched, with an **arm**: the same tasks with one
part removed, compared only with a full run on the same route. Parts that live in the request (a
prompt section, a tool, the recovery turn) were removed by a local proxy that rewrote every request
on an API key; the thinking level and the view of its own images were changed on agy's normal
sign-in setup, the latter through its hooks.

The tasks are long coding sessions. Ten
[SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) problems each run for four
checkpoints in one workspace, one session per checkpoint, so the agent keeps extending its own code
as the spec changes; the score is the share of hidden tests passed. Six
[Terminal-Bench](https://github.com/harbor-framework/terminal-bench) (4.1.0) tasks, the same ones as in the
previous post, are pass or fail per run.

**How it was measured.** Every rule was fixed before the runs. On SlopCodeBench a removal counts
as "no effect we could detect at this scale" when the 95% interval of its paired difference lies
within ±0.05 of the share of tests passed; Terminal-Bench is pass or fail, so it is judged per run.
The study ran in two rounds: a small pilot round (4 problems, charts and web pages), which supplies
the figure's last row and the tight-budget test below, and the main round, which supplies the rest.
agy's history compaction and output trimming were counted rather than removed, because neither
fired often enough to test. The route check, those counts and every run's trace are in the
[repo](https://github.com/bzantium/agy-harness-ablation/blob/master/docs/results.md).

Only one removal moved the score off zero, and it was the smallest part of the harness, the
recovery turn. Each row below is one removed part: its effect on the score on the left, in the
task's own unit, and on the cost of a run on the right, with 95% intervals as bars.

<span class="only-light"><img src="/img/posts/20270112/parts.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (interval -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass rate by 0.444 (interval -0.667 to -0.333, three fixed tasks, mostly one) at 21% more cost (interval -2 to +49); thinking level low changes the SlopCodeBench score by -0.002 (interval -0.019 to +0.011) at 72% less cost; in a chart pilot, refusing the agent its own renders changes SSIM by +0.011 at 11% more cost." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/parts-dark.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (interval -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass rate by 0.444 (interval -0.667 to -0.333, three fixed tasks, mostly one) at 21% more cost (interval -2 to +49); thinking level low changes the SlopCodeBench score by -0.002 (interval -0.019 to +0.011) at 72% less cost; in a chart pilot, refusing the agent its own renders changes SSIM by +0.011 at 11% more cost." loading="lazy"></span>

## The manual and the tools: an app that isn't running

The **all-lean** arm dropped the seven app sections from the system prompt (down to 3,225
characters), cut every tool description to its first sentence, and removed the six multi-agent
tools: a prompt about four fifths shorter, with no multi-agent tools. On SlopCodeBench the share
of tests passed changed by +0.001 (interval -0.004 to +0.006), no effect we could detect at this
scale.

**Why.** For the tools, the answer is in the tool calls. In 58 full sessions and 1,143 tool calls,
Gemini called the six multi-agent tools zero times. Every SlopCodeBench session opened with a shell
command, and about half of all calls were `run_command`; the rest were file reads, edits and
writes. A tool the model never calls can be removed without a trace. For the prompt sections the
evidence is thinner: they describe an app that a headless session on one task never opens, so my
hypothesis is that the model had nothing to apply them to.

What the lean prompt saves is a fixed block of about 8,000 tokens on every call. The first call of
a session read 4,900 prompt tokens instead of 13,100; over a whole session the lean arm read about
a quarter fewer, and a run cost 7% less.

## The loop: what happens when a response fails

At default settings failures are rare, and agy recovered from every one. On SlopCodeBench not one
response failed in about 1,080 model calls. On Terminal-Bench the full harness saw 8 failures in
331 calls, on three tasks: empty responses on a cipher task (interleaved-vigenere), and responses
cut off at 65,536 tokens on a debugging task (session-window-debug) and once on a third
(cargo-flight-dispatch). agy sent its recovery turn every time, and every session ended normally.

To see what that turn is worth, a **recovery-stripped** arm removed it in the proxy, so after a
failure agy sent the identical request again. Everything else stayed: agy still discarded the
failed response, counted its attempts the same way and gave up the same way. I ran it, as fixed in
advance, on the three tasks where failures had fired, three times each. Stripped, every session on
the two tasks where responses failed ended in an error:

<span class="only-light"><img src="/img/posts/20270112/x2_sessions.png" alt="On interleaved-vigenere and session-window-debug every run with the full harness ended normally and 4 of 6 passed; with the recovery turn stripped all 6 ended in an error and none passed. On cargo-flight-dispatch, where nothing failed in the stripped runs, no run passed in either arm." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/x2_sessions-dark.png" alt="On interleaved-vigenere and session-window-debug every run with the full harness ended normally and 4 of 6 passed; with the recovery turn stripped all 6 ended in an error and none passed. On cargo-flight-dispatch, where nothing failed in the stripped runs, no run passed in either arm." loading="lazy"></span>

Where failures fired in both arms, the recovery turn decided whether a session survived at all.
On the cipher and debugging tasks all 6 full-harness sessions ended normally, 5 of them after
recovering from a failure, and all 6 stripped sessions ended in an error when agy's attempts ran
out. Passes followed: 4 of 6 against none. On the third task nothing failed in the stripped runs
and no run passed in either arm. Per task, cost went both ways: repeated full-price cut-offs
doubled the debugging task's cost, while the stripped cipher runs ended early and cost less. Net,
the stripped arm cost about a fifth more (interval -2% to +49%). The claim is about these two
tasks at three repeats, not about how often agy fails in general.

**Why.** An identical request tends to fail the same way, for two different reasons here. The
cipher task's "empty" responses came back with HTTP 200, no finish reason and no tokens counted at
all, not even for the prompt, so they look like requests refused before any generation rather than
answers from the model. In two full runs and two stripped runs the very first call came back that
way. With the full harness, the next request carried the recovery turn and went through, and both
runs went on to pass. Stripped, both sent the same request four more times, got the same nothing
back, and were over within five calls. On the sign-in route in the previous post, one run of this
same task logged its error as "blocked by content safety filters", so my hypothesis is a filter
tripping on the request; any change to the request was enough to get past it. On the debugging
task the failure was the model's own: a cut-off at 65,536 tokens means it thought itself out of
budget, and when agy resent the same conversation, it went back into the same long thought, four or five
times in a row, paying for each one. In both cases the recovery turn is the only thing that changes
the request, and changing the request was enough.

Under a small output cap, cut-offs become common and plain resends stall sessions. In the pilot
round I capped output at 8,000 tokens on 4 coding problems; without the recovery turn the share of
tests passed fell from 0.57 to 0.30 (interval for the difference 0.01 to 0.54), mostly because a
few sessions stalled at their first checkpoint and left a broken workspace behind. The call after
each cut-off shows why: after a plain resend the model thought to the cap and wrote nothing, while
after the recovery turn it thought less and wrote something, though most next calls were still
cut:

<span class="only-light"><img src="/img/posts/20270112/cutoff_next.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cutoff_next-dark.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span>

Under a tight budget, naming the problem moved part of the budget from thinking to writing; it did
not make the next call fit.

How often the policy matters depends on the cap. Counting how many default-cap calls a smaller cap
would have cut, the share climbs from about one Terminal-Bench call in a hundred at agy's default to
about one in seven at 8K:

<span class="only-light"><img src="/img/posts/20270112/cap_curve.png" alt="Share of calls at agy's default cap whose thinking plus output would reach a smaller cap: on SlopCodeBench 11.5% at 8K, 6.5% at 12K, 4.4% at 16K, 1.9% at 32K and none at 65,536; on Terminal-Bench 14.6%, 11.5%, 8.5%, 3.8% and 1.2%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cap_curve-dark.png" alt="Share of calls at agy's default cap whose thinking plus output would reach a smaller cap: on SlopCodeBench 11.5% at 8K, 6.5% at 12K, 4.4% at 16K, 1.9% at 32K and none at 65,536; on Terminal-Bench 14.6%, 11.5%, 8.5%, 3.8% and 1.2%." loading="lazy"></span>

A harness that lowers the cap to save cost or time moves its sessions into the range where this
policy decides whether they survive.

## The thinking level: low was enough on these problems

Run at thinking level low instead of high, which is what agy sends by default, the coding sessions
passed 0.924 of the tests against 0.926. The difference of -0.002 (interval -0.019 to +0.011) stays
above the -0.05 margin I set in advance, so low is non-inferior here, and a run cost 72% less. I
did not examine a mechanism for this part, and harder problems may well need the thinking.

## The view of its own work: Gemini measures instead

Gemini did not need to see its own renders, because it had already measured the target in code.
In the pilot round's chart test, on 10 ChartMimic charts, each a target image to reproduce in matplotlib (3.8.4),
agy's hooks refused every read of an image the agent had made, so it could open the
target but never its own render. Before its first draft Gemini read the target as an array anyway,
about a dozen commands a run measuring spines, bar edges and colours. Render similarity (SSIM)
changed by +0.011 (interval -0.019 to +0.042), no effect we could detect at this scale, though
ChartMimic's own code score stayed inconclusive.

## What carries Gemini in agy

For **harness builders**, the effort pays in the policies that decide what a failure costs, and in
the exact words sent back after one. Here a retry that resent the same request reproduced the same
failure; the words the loop sends back are part of the prompt, worth testing like any other part
of it. A headless mode could also drop the app sections, for about 8,000 tokens a call.

For **model builders**, the cut-offs are the interesting case. When agy resent the same
conversation, Gemini went back into the same long thought, and under the tight budget it moved its
budget from thinking to writing only when told to. Whether a model can notice its own failed attempt without
being told is the open question these runs raise. The empty responses are a different matter:
they look like refusals before generation, and for them any change to the request was enough, so
the recovery turn's wording was not tested there.

For **benchmark makers**, a loop policy only shows its worth where it fires, and at default
settings that is a few calls in a hundred at most, so an ablation that counts only scores over a
few runs will call the loop irrelevant. Report how often each policy fired.

So, back to the question. In these runs, Gemini did not rely on the manual and the tool list sent
on every call: it writes its own shell commands, so the multi-agent tools went unused and the app
manual made no difference we could detect, and it measures images in code, so its view of its own
renders was a backup. What it could not do was get out of a failed response on its own. The
recovery turn, one sentence that changes the next request, was the only removal that cost score.
It is rarely needed, but on the two tasks where responses failed in both arms it decided whether a
session survived.

## Further reading

- [The companion repo](https://github.com/bzantium/agy-harness-ablation#reproduce): every run's
  trace, the checks behind each number and the commands to rerun them (the agent runs need agy,
  Docker and a Gemini API key; the tables and figures rebuild on a CPU)
- [Antigravity](https://antigravity.google/), Google's agent and the CLI tested here
- [Gemini thinking](https://ai.google.dev/gemini-api/docs/thinking): thinking levels and output limits
- [SlopCodeBench](https://arxiv.org/abs/2603.24755), the multi-checkpoint coding problems
- [Terminal-Bench](https://github.com/harbor-framework/terminal-bench), the terminal tasks
- [ChartMimic](https://github.com/ChartMimic/ChartMimic), the chart-to-code benchmark behind the chart pilot
- [HarnessTax](https://arxiv.org/abs/2612.05657), component ablations of Claude Code, Codex and Pi
