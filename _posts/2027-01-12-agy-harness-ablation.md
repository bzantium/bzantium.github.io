---
title: "Taking Apart Google's Agent Harness: Gemini Needs the Loop, Not the Manual"
subtitle: "agy 1.6.4 with gemini-4-neon on long coding sessions, one part removed at a time: the IDE manual and multi-agent tools, the recovery turn after a failed response, the thinking level, context management, and the agent's view of its own renders"
description: "Cutting agy's IDE manual and multi-agent tools changed no score we could detect. Stripping its one-sentence reply to a failed response ended every affected session in an error."
date: 2027-01-12 09:00:00 +0900
image: /img/posts/20270112/cover.png
thumb: /img/posts/20270112/thumb.jpg
image_alt: "A small stationary engine runs on a green workbench, its flywheel and cylinder drawn in grey iron with only the flyball governor on top in orange, while two thick manuals and a few spare gears sit set aside at the other end of the bench."
tags: [Gemini, AI Agent, Benchmark]
---
Every time the Antigravity CLI (`agy`), Google's own terminal agent, calls Gemini, it sends the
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
- **The loop carries Gemini when a response fails.** Failed responses were rare at default
  settings, and agy answered each one with a short recovery turn. With that turn stripped, so that
  agy resent the identical request, every session on the two Terminal-Bench tasks where responses
  failed ended in an error: 6 of 6, against none of the 6 full-harness sessions on those tasks.
- **Low thinking was enough here.** On the same SlopCodeBench problems, low thinking scored the
  same as agy's default high (a difference of -0.002), at about a quarter of the cost.
- **The rest of the machinery mostly stayed idle.** History compaction never fired, output
  trimming fired in a few sessions, and Gemini's view of its own chart renders was a backup: it
  reads the target's pixels in code before it draws anything.

## What agy sends, and how I took it apart

agy's system prompt is mostly a manual for an app: seven sections on artifacts, slash commands,
messaging, subagents, skills, CLI overrides and the transcript make up about 12,000 of its 15,000
characters. The tools include a shell (`run_command`), file reads and edits, and six multi-agent
tools (subagents, a swarm of workers, workflows, messages between agents). Around the model sits
the loop. Rate-limit and 503 errors are resent; a 500 ends the run. A response that fails (cut off
at the output cap of 65,536 tokens, blocked, or empty) is discarded and answered with a
**recovery turn**, a short user turn that tells the model its attempt failed. After a cut-off it
reads:

```text
Error: A response attempt was discarded because its combined reasoning and output exceeded the output token limit
Please keep your reasoning and response shorter
Retries remaining: 3
```

agy also manages context: it cuts command output above about 10 KB from the middle, leaving a
pointer to the full file, and summarizes the history once the prompt passes 512K tokens.

Each experiment compares a **full** run of agy, untouched, with an **arm**: the same tasks with one
part removed. Parts that live in the request (a prompt section, a tool, the recovery turn) were
removed by running agy on an API key through a local proxy that rewrote every request. The
thinking level and the view of its own images were changed on agy's normal sign-in setup, the
latter through agy's hooks, scripts it runs before each tool call that can refuse the call. Each
arm is compared only with a full run on the same setup.

The tasks are long coding sessions. Ten
[SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) problems each run for four
checkpoints in one workspace, one session per checkpoint, so the agent keeps extending its own code
as the spec changes; the score is the share of hidden tests passed. Six
[Terminal-Bench](https://github.com/harbor-framework/terminal-bench) tasks, the same ones as in the
previous post, are pass or fail per run.

**How it was measured.** Every rule was fixed before the runs. On SlopCodeBench a removal counts
as "no effect we could detect at this scale" when the 95% interval of its paired difference lies
within ±0.05 of the share of tests passed; with 10 problems the intervals came out much narrower
than that. Terminal-Bench is pass or fail, so it is judged per run. The full harness scored the
same on the API-key proxy and on the sign-in setup (within 0.003), so arms on either are
comparable. A first, smaller round (4
problems, charts and web pages) is kept as a pilot; the figure's last row and the tight-budget
test below come from it. Every run's trace and the checks behind each number are in the
[repo](https://github.com/bzantium/agy-harness-ablation/blob/master/docs/results.md).

The chart below is the study in one picture: one row per removed part, its effect on the score
(share of tests passed, pass rate, or chart similarity) on the left, and on the cost of a run on
the right.

<span class="only-light"><img src="/img/posts/20270112/parts.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (interval -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass rate by 0.44 (interval -0.67 to -0.33) on the three tasks where it ran; thinking level low changes the SlopCodeBench score by -0.002 (interval -0.019 to +0.011) at 72% less cost; refusing the agent its own renders changes chart similarity by +0.01 at 11% more cost." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/parts-dark.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (interval -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass rate by 0.44 (interval -0.67 to -0.33) on the three tasks where it ran; thinking level low changes the SlopCodeBench score by -0.002 (interval -0.019 to +0.011) at 72% less cost; refusing the agent its own renders changes chart similarity by +0.01 at 11% more cost." loading="lazy"></span>

Only one row moves the score off zero, and it is the smallest part of the harness.

## The manual and the tools: an app that isn't running

The **all-lean** arm dropped the seven app sections from the system prompt (down to 3,225
characters), cut every tool description to its first sentence, and removed the six multi-agent
tools. On SlopCodeBench both arms passed 0.930 of the hidden tests; the difference was +0.001
(interval -0.004 to +0.006): a prompt about four fifths shorter, with no multi-agent tools, scored
the same, no effect we could detect at this scale. On Terminal-Bench the lean arm ran once per task, too few runs to compare
(3 of 6 passed, against 11 of 18 for the full harness, the same as agy in the previous post).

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
failed response, counted its retries the same way and gave up the same way when they ran out. I
ran it, as fixed in advance, on the three tasks where failures had fired, three times each:

<span class="only-light"><img src="/img/posts/20270112/x2_sessions.png" alt="On interleaved-vigenere and session-window-debug every run with the full harness ended normally and 4 of 6 passed; with the recovery turn stripped all 6 ended in an error and none passed. On cargo-flight-dispatch, where nothing failed in the stripped runs, no run passed in either arm." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/x2_sessions-dark.png" alt="On interleaved-vigenere and session-window-debug every run with the full harness ended normally and 4 of 6 passed; with the recovery turn stripped all 6 ended in an error and none passed. On cargo-flight-dispatch, where nothing failed in the stripped runs, no run passed in either arm." loading="lazy"></span>

On the two tasks where responses failed in both arms, every stripped session ended in an error
once agy's retries ran out, and none passed; with the full harness all six ended normally and four
passed. On the third task nothing failed in the stripped runs, so it says nothing either way; no
run passed in either arm.
Over the three tasks the pass rate fell by 0.44 (interval 0.33 to 0.67, from resampling runs; with
nine runs a side the interval moves in steps), and runs cost about a fifth
more on average, mostly the debugging task's repeated cut-offs, each paid for in full. The claim is about these two tasks at
three repeats, not about how often agy fails in general.

**Why.** An identical request tends to fail the same way. On the cipher task the very first call
came back empty in two full runs and in two stripped runs. With the full harness, the next request
carried the recovery turn and both runs went on to pass. Stripped, both got four more empty
responses to four identical requests, and their sessions were over within five calls. On the
debugging task, a cut-off at 65,536 tokens means the model thought itself out of budget; resent
the same conversation, it went back into the same long thought, four or five times in a row,
paying for each one. The recovery turn is the only thing that changes the request, and changing
the request was enough.

Under a small output cap, cut-offs become common and plain resends stall sessions. In the first
round I capped output at 8,000 tokens on 4 coding problems; without the recovery turn the share of
tests passed fell from 0.57 to 0.30 (interval for the difference 0.01 to 0.54), mostly because a
few sessions stalled at their first checkpoint and left a broken workspace behind. With that many
cut-offs, the call after each one shows what the sentence changes (this figure is from those
runs):

<span class="only-light"><img src="/img/posts/20270112/cutoff_next.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cutoff_next-dark.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span>

After a plain resend, the model spent the whole budget thinking and wrote nothing. After the
recovery turn it thought less and wrote something, so more next calls ended without another
cut-off (36% against 21%), though about two in five still ran out. Under a tight budget, naming the
problem moved the budget from thinking to writing.

How often the policy matters depends on the budget. Counting how many of the default-cap calls a
smaller cap would have cut gives a rough curve:

<span class="only-light"><img src="/img/posts/20270112/cap_curve.png" alt="Share of calls at agy's default cap whose thinking plus output would reach a smaller cap: on SlopCodeBench 11.5% at 8K, 4.4% at 16K, 1.9% at 32K and none at 65,536; on Terminal-Bench 14.6%, 8.5%, 3.8% and 1.2%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cap_curve-dark.png" alt="Share of calls at agy's default cap whose thinking plus output would reach a smaller cap: on SlopCodeBench 11.5% at 8K, 4.4% at 16K, 1.9% at 32K and none at 65,536; on Terminal-Bench 14.6%, 8.5%, 3.8% and 1.2%." loading="lazy"></span>

At agy's default only about one Terminal-Bench call in a hundred would be cut. A harness that
lowers the cap to save cost or time moves its sessions into the range where this policy decides
whether they survive.

## The thinking level: not needed on these problems

Run at thinking level low instead of high, which is what agy sends by default, the coding sessions
passed 0.924 of the tests against 0.926. The difference of -0.002 (interval -0.019 to +0.011) stays
above the -0.05 margin I set in advance, so low is non-inferior here, and a run cost 72% less. I did not
examine a mechanism for this part, and harder problems may well need the thinking.

## Context management: built in, barely used

Neither context tool mattered at these session lengths. The largest prompt was about 190K tokens,
far from the 512K at which agy summarizes history, so it never did; command output was trimmed in
8 of the study's 230 or so sessions, under the 10% bar I had set for removing a part. Longer tasks
could bring both into play.

## The view of its own work: Gemini measures instead

Gemini did not need to see its own renders, because it had already measured the target in code.
In the first round, on 10 ChartMimic charts (each a target image to reproduce in matplotlib),
agy's hooks refused every read of an image the agent had made, so it could open the target but
never its own render. Before its first draft Gemini read the target as an array anyway, about a
dozen commands a run measuring spines, bar edges and colours. Render similarity (SSIM) changed by
+0.011 (interval -0.019 to +0.042), no effect we could detect at this scale, though ChartMimic's
own code score stayed inconclusive.

## What carries Gemini in agy

So, back to the question. In these runs, what Gemini relied on in agy was not the manual and the
tool list sent on every call. Gemini writes its own shell commands, so the multi-agent tools went
unused and the app manual made no difference we could detect; it measures images in code, so its
view of its own renders was a backup. What it could not do was get out of a failure on its own: on the two Terminal-Bench tasks where
responses failed, the same request brought the same failure until agy gave up. The recovery turn,
one sentence, was the only removal that cost score at default settings. It is rarely needed, but
where it was, it decided whether a session survived.

For **harness builders**, that points at where the effort pays: the policies that decide what a
failure costs, and the exact words sent back after one. Here a retry that resent the same request reproduced the same failure; the words the loop sends
back are part of the prompt, worth testing like any other part of it. A headless mode could also
drop the app sections, for about 8,000 tokens a call.

For **model builders**, the failure cases are the interesting ones. Gemini answered identical
requests with identical failures, empty responses included, and under the tight budget it moved
its budget from thinking to writing only when told to. Whether a model can notice its own failed
attempt without being told is the open question these runs raise.

For **benchmark makers**, two cautions. A loop policy only shows its worth where it fires, and at
default settings that is a few calls in a hundred at most, so an ablation that counts only scores over
a few runs will call the loop irrelevant; report how often each policy fired. And a visual task
that hands the agent its target image does not necessarily test vision: an agent with a shell can
read the pixels, and Gemini did.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/agy-harness-ablation#reproduce). The tables and figures
rebuild from the committed runs on a CPU. Rerunning the agents needs agy, Docker for
Terminal-Bench, a Gemini API key for the prompt and loop parts (about USD 160 of API calls), and
agy signed in to a Google plan for the thinking-level part.

## Further reading

- [Antigravity](https://antigravity.google/), Google's agent and the CLI tested here
- [Gemini thinking](https://ai.google.dev/gemini-api/docs/thinking): thinking levels and output limits
- [SlopCodeBench](https://arxiv.org/abs/2603.24755), the multi-checkpoint coding problems
- [Terminal-Bench](https://github.com/harbor-framework/terminal-bench), the terminal tasks
- [ChartMimic](https://github.com/ChartMimic/ChartMimic), the chart-to-code benchmark behind the chart tasks
- [HarnessTax](https://arxiv.org/abs/2612.05657), component ablations of Claude Code, Codex and Pi
