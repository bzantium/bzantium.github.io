---
title: "Taking Apart Google's Agent Harness: What Actually Carries Gemini"
subtitle: "agy 1.6.4 with gemini-4-neon, one part removed at a time: the IDE-oriented prompt and multi-agent tools, the recovery turn after a cut-off, the thinking level, and the agent's view of its own renders"
description: "Removing agy's long prompt and multi-agent tools changed no coding score or chart similarity we could detect. Under a tight output budget, its recovery from cut-off thinking is what counted."
date: 2027-01-12 09:00:00 +0900
image: /img/posts/20270112/cover.png
thumb: /img/posts/20270112/thumb.jpg
image_alt: "A small stationary engine runs on a green workbench, its flywheel and cylinder drawn in grey iron with only the flyball governor on top in orange, while two thick manuals and a few spare gears sit set aside at the other end of the bench."
tags: [Gemini, AI Agent, Benchmark]
---
Every time the Antigravity CLI (`agy`), Google's own terminal agent, calls Gemini, it sends the
same large package: a system prompt of 15,102 characters, fifteen tool declarations worth 33,632
characters, and a set of rules for what to do when a call goes wrong. Yet on the coding problems I
gave it, Gemini opened every session the same plain way, with a shell command. It is fair to ask
how much of that package the model actually needs.

This post follows up on [the previous one](/posts/gemini-harness-anatomy/), where I ran one
Gemini model inside three harnesses. The harness barely moved what passed; the loop around the
model decided which runs survived. That result left me wanting to know which parts of a harness
hold the model up and which are just carried along, and agy is the place to ask, because it is
the harness Google ships for its own model. So I took it apart: with Google's `gemini-4-neon` model at
thinking level high, I removed one part at a time and measured what each removal did to Gemini's results,
its cost, and its behaviour.

The post goes through the parts one at a time: the prompt and tools, the loop's policy for
cut-off responses, the thinking level, and the agent's view of its own work. Each part gets what removing it did, then why, from the transcripts where they can say.

**Key takeaways**

- **Most of the package can go.** Cutting agy's system prompt to a fifth, shortening its
  tool descriptions and removing its six multi-agent tools changed no coding score or chart SSIM we
  could detect (ChartMimic's own code score stayed inconclusive), and cut the first call to about a third of its prompt tokens. The full harness never called those tools once.
- **The loop carries the model when the budget is tight.** At agy's default output cap no call in
  our runs was cut off. At an 8,000-token cap, dropping agy's recovery turn (the one sentence it sends after a cut-off,
  asking for shorter reasoning) cut the share of hidden tests passed from 0.57 to 0.30. With it,
  the next call spent less of the budget thinking and more of it writing.
- **High thinking showed no gain we could see on these problems,** at about four times the cost
  of low per run, though the interval is wide.
- **Gemini gets the spec from pixels, not from looks.** It does look at its own renders, but
  before its first draft it has already turned the target into numbers in code. When agy refused
  every look at its own renders, its charts' SSIM could not be told apart from the full harness's;
  ChartMimic's own code score stayed inconclusive.

## What agy sends, and how I took it apart

Most of agy's system prompt describes an agent living inside an app: seven sections on artifacts,
slash commands, messaging, subagents, skills, CLI overrides and the transcript add up to 11,870 of
its 15,102 characters. The tools include a shell (`run_command`), file reads and edits, and six
multi-agent tools (subagents, a swarm of workers, workflows, messages between agents). Images and
PDFs come back as media inside tool results, so Gemini sees them natively. Around all this sits
the loop: rate-limit and 503 errors are resent, a 500 ends the run, and a response cut off at the
output cap (65,536 tokens by default) is answered with a recovery turn that tells the model what
happened and asks it to keep its reasoning shorter.

Each experiment compares a **full** run of agy, untouched, with an **arm**: the same tasks with
one part removed. Some parts could be removed by refusing tool calls (a look at an image), which
agy's own hooks can do on its normal sign-in setup. The rest meant changing the request itself (a
prompt section, a tool, the recovery turn), so for those agy ran on an API key through a local
proxy that rewrote every request. Each arm is compared only with a full run on the same setup.

The work came from two task families. Four
[SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) problems, each run for its first
three checkpoints in one workspace so that the agent extends its own code as the spec changes,
were scored by the share of hidden tests passed (a checkpoint is one session on one version of
the spec). Ten
[ChartMimic](https://github.com/ChartMimic/ChartMimic) charts, each a target image to reproduce in
matplotlib, were scored two ways: by the structural similarity (SSIM, 0 to 1) of the two rendered
images, and by ChartMimic's own code score, the mean of four F1 scores (text, chart type, colour,
layout) traced from the code. SSIM is mine and is the only one of the two that sees where the data
lands; the code score is the benchmark's own, and it is noisier on so few charts.

**How it was measured.** Each difference is arm minus full, per task, with a 95% interval from a
bootstrap over tasks. "No effect we could detect at this scale" means the whole interval lies
within ±0.05 (of the score, the SSIM, or the share of tests passed). The scale is small: 4 coding problems x 3
checkpoints x 2 repeats for both the prompt and the cut-off experiments, and 10 charts with 1 to 3 repeats. Full
runs on the two setups scored within 0.01 of each other on the coding problems. Four web-page
tasks were also run, but a shell rule of my own refused each run's first browser command and no
run then opened a browser, so they say nothing about any part and are left out. Every run's trace
and the checks behind each number are in the
[repo](https://github.com/bzantium/agy-harness-ablation/blob/master/docs/results.md).

The chart below is the whole study in one picture: one row per removed part, its effect on the
score on the left and on the cost of a run on the right.

<span class="only-light"><img src="/img/posts/20270112/parts.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change scores by 0.00 (coding) and -0.004 (charts) at 8 to 11% less cost; dropping the recovery turn under an 8K cap lowers the coding score by 0.28 (interval -0.54 to -0.01) at 18% more cost; thinking level low changes it by +0.05 (interval -0.02 to +0.13) at 77% less cost; refusing the agent its own renders changes chart SSIM by +0.01 at 11% more cost." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/parts-dark.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change scores by 0.00 (coding) and -0.004 (charts) at 8 to 11% less cost; dropping the recovery turn under an 8K cap lowers the coding score by 0.28 (interval -0.54 to -0.01) at 18% more cost; thinking level low changes it by +0.05 (interval -0.02 to +0.13) at 77% less cost; refusing the agent its own renders changes chart SSIM by +0.01 at 11% more cost." loading="lazy"></span>

Only one row moves the score off zero, and it is the smallest part of the harness. Cost moves in
almost every row, most of all (77% less) for the thinking level.

## The prompt and the tools: an app that isn't running

Cutting the system prompt to a fifth, and the first call to about a third, changed nothing we
could measure. The **all-lean** arm dropped the seven app sections from the system prompt (15,102
characters down to 3,225), cut every tool description to its first sentence, and removed the six multi-agent
tools. On the coding problems the share of tests passed changed by 0.000 (interval -0.006 to
0.005); on the charts SSIM changed by -0.004 (interval -0.034 to 0.020). Both are no
effect we could detect at this scale. ChartMimic's code score on the charts is inconclusive (+0.01,
interval -0.065 to +0.085, one repeat).

**Why.** The tools part of the answer is in the tool calls. In 34 full sessions (charts and coding)
and 705 tool calls, Gemini called the six multi-agent tools zero times, and 73% of its calls were
`run_command`; the rest were file reads, edits and writes. The previous post saw the same across
three harnesses, where no run called a subagent. A tool the model never calls can be removed
without a trace. For the prompt sections the evidence is thinner: they describe an app (artifacts,
slash commands, a transcript) that a headless run on one task never exercises, so my hypothesis is
that the model had nothing to apply them to. That they leave no habit our scores miss is untested.

What the lean prompt saves is a fixed block of about 8,000 tokens on every call: two thirds of the
first call, but a shrinking share as the conversation grows. Over a whole run, the lean arm read
about a quarter fewer prompt tokens on both families and cost 11% (charts) and 8% (coding) less.

## The loop: what happens when a thought runs out

agy's answer to a response cut off at the output cap is a recovery turn. It discards the response
and adds a user turn:

```text
Error: A response attempt was discarded because its combined reasoning and output exceeded the output token limit
Please keep your reasoning and response shorter
Retries remaining: 3
```

At agy's default cap of 65,536 tokens that rule had nothing to do: in the 1,311 calls of the
prompt ablation's runs, no response was cut off and none was blocked by the safety filter. So everything
below is about a tight output budget, which I set at 8,000 tokens on the coding problems. There,
cut-offs were common. The **plain-resend** arm dropped agy's recovery turn, so after a cut the
model got the same conversation again. Everything else stayed: agy still discarded the cut
response, counted its retries the same way and did the same thing when they ran out, in both arms.

Without the recovery turn, sessions stalled more often, passed fewer tests and cost more. The
plain-resend arm passed 0.30 of the hidden tests against 0.57 with the recovery turn (interval for
the difference 0.01 to 0.54), had 10 of 24 checkpoint sessions that agy itself reported as a success against 18, and
cost 18% more. Those 24 sessions are not independent trials: a problem's three checkpoints share
one workspace. Most of the gap comes from three of the eight plain-resend runs, on two problems,
where the first checkpoint stalled (0 or 1 of 37 to 39 tests) and the next two inherited the
broken workspace; the recovery arm passed 35 to 39 of those tests. Of the other two problems, one
scored about the same in both arms and one failed every test in both.

**Why.** A cut call has nothing to salvage. Most cuts came while the model was still thinking
(58% of them under the recovery turn, 76% under a plain resend); the rest came mid-output, most
often a tool call cut partway through its arguments. What the harness says next decides how the
model spends the retry:

<span class="only-light"><img src="/img/posts/20270112/cutoff_next.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cutoff_next-dark.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)." loading="lazy"></span>

The same conversation, resent, leads to the same long thought; one sentence that names the
problem moves the budget from thinking to writing. After a plain resend, the median next call
thought for the full 8,000 tokens and wrote nothing. After the recovery turn the median thought
was 5,400 tokens, though about two in five next calls still thought to the cap, and the call
finished more often (36% against 21%). Per cut, the gain in finished calls is inconclusive (+0.15,
interval -0.02 to +0.33), and the cuts come from sessions in different states; at the session
level the gap is mostly the early stalls above.

## The thinking level: not needed on these problems

Thinking less cost nothing we could see and saved most of the bill. Run at thinking level low
(`--effort low`) instead of high, which is what agy sends by default, on its sign-in setup at its
default cap with 2 repeats, the coding problems passed slightly more tests (0.915 against
0.862, +0.05, interval -0.02 to +0.13, too wide to call the two equivalent) at 77% less cost per run. I did not examine a mechanism for this part.

## The view of its own work: Gemini measures instead

The fourth part is the one agy's design leans on hardest: images come back as media in tool
results, so the agent can render its chart and look at it. The **feedback-blind** arm, on the
chart tasks, used a hook to refuse every read of an image that was not one of the task's input
files, so the agent could open the target but never its own render (or a zoomed crop it saved);
it was told so each time. The chart SSIM changed by +0.011 (interval -0.019 to 0.042): no effect
we could detect at this scale. ChartMimic's code score is inconclusive (-0.068, interval -0.175
to +0.014). The runs cost about 11% more. Refusing the target image too left both inconclusive.

**Why.** With the full harness Gemini does look at images it made, about 3.5 a run, 1.9 of
them its render, and 22% of those looks are followed by an edit within three steps. But it gets the spec elsewhere.
Here is the start of one feedback-blind run on a bar chart, from its tool calls; the comments are
the agent's own:

```text
read_file    target.png        allowed
run_command  (prints the image size)
run_command  # Find axes spines (black pixels forming long horizontal/vertical lines)
run_command  # Check what color + alpha gives (194, 230, 252) and black+alpha gives (127, 127, 127)
read_file    t.png             refused
write_file   plot.py           the first draft, after 18 tool calls
```

It looked at the target once, then read it as an array: spine rows, bar edges, the alpha blend
that produces a bar's colour. With nothing refused, the full arm did the same: about 18 commands a
run read the target's pixels, 12 of them measuring the target alone and 6 comparing a render with
it. Of the 12, 95% come before the first draft, and about half read positions and sizes and a
quarter read colours. That is spec extraction: the agent turns the picture into the numbers the code
needs before writing any code, so refusing the later looks changed no SSIM we could detect. The
extra cost may come from retried looks and the extra measurements that took their place (a
hypothesis, not measured).

## A harness earns its keep where the model can't help itself

So, back to the question I started with. What holds Gemini up is not the big prompt and tool list
sent on every call; agy's package mostly supplies what Gemini already does. It writes its own shell
commands, so the app manual and the multi-agent tools go unused. It measures images in code, so its
view of its own renders was a backup it did not need. What it could not do, under a tight output
budget, was notice that a call had run out of budget and spend the next one differently. The
loop's one sentence did that, and it was the only removal that cost score. A harness should supply
what the model cannot do for itself, not what it already does in code.

For **harness builders**, that points at where the effort pays: the policies that decide what a
failure costs, and the exact words the harness sends back after one. The recovery turn's one
sentence changed how the model spent its next call; text the loop sends works as prompt text and
deserves the care a system prompt gets. A headless mode could also drop the app sections for about 8,000 tokens a call.

For **model builders**, the cut-off result is the interesting one. After a plain resend, Gemini went
back into a thought that filled the whole budget, and moved budget to writing only when the
harness said so. A model that could plan its
reasoning to a stated budget would need the recovery turn far less. The thinking-level
result points the same way: at least on these problems, more thinking was cost without a gain we
could see.

For **benchmark makers**, two cautions. A harness's loop policies only show their worth under the
budgets where they fire, so an ablation at default settings will report the loop as irrelevant;
here it fired at an 8,000-token cap and never at the default. And a visual task that hands the
agent its target image does not necessarily test vision: an agent with a shell can read the
pixels, and Gemini did, in every arm.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/agy-harness-ablation#reproduce). The tables and figures
rebuild from the committed runs on a CPU. Rerunning the agents needs agy, a Gemini API key for the
prompt and cut-off parts (about USD 126 of API calls), and agy signed in to a Google plan for the
feedback and thinking-level parts.

## Further reading

- [Antigravity](https://antigravity.google/), Google's agent and the CLI tested here
- [Gemini thinking](https://ai.google.dev/gemini-api/docs/thinking): thinking levels and output limits
- [SlopCodeBench](https://arxiv.org/abs/2603.24755), the multi-checkpoint coding problems
- [ChartMimic](https://github.com/ChartMimic/ChartMimic), the chart-to-code benchmark behind the chart tasks
- [HarnessTax](https://arxiv.org/abs/2612.05657), component ablations of Claude Code, Codex and Pi
