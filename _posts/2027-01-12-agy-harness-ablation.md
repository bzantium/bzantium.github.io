---
title: "Taking Apart Google's Agent Harness: What Actually Carries Gemini"
subtitle: "agy 1.6.4 with gemini-4-neon, one part removed at a time: the IDE-oriented prompt and multi-agent tools, the recovery turn after a cut-off, the thinking level, and the agent's view of its own renders"
description: "Removing agy's long prompt and multi-agent tools changed nothing we could detect. Under a tight output budget, its recovery from cut-off thinking is what counted."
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

The post goes through the parts in order of how much they turned out to matter: the prompt and
tools, the loop's policy for cut-off responses, the thinking level, the agent's view of its own
work, and finally where rules belong. Each part gets what removing it did, then why, from the
transcripts.

**Key takeaways**

- **Most of the package can go.** Cutting agy's system prompt to a fifth, shortening its
  tool descriptions and removing its six multi-agent tools changed no score we could detect, at
  a third of the first call's prompt tokens. The full harness never called those tools once.
- **The loop carries the model when the budget is tight.** At agy's default output cap no call in
  our runs was cut off. At an 8,000-token cap, dropping agy's recovery turn (the one sentence it sends after a cut-off,
asking for shorter reasoning) cut the share of hidden
  tests passed from 0.57 to 0.30: without it, the model went back into the same long thought.
- **High thinking showed no gain we could see on these problems,** at about four times the cost
  of low, though the interval is wide.
- **Gemini checks its work in code, not by looking.** Refused every look at its own renders, it
  produced charts we could not tell apart from the full harness's, because it had turned the
  target into numbers before writing its first draft.
- **Hooks held where prompt rules depended on the model.** In an earlier study, the same prompt
  rules held for Gemini and not for Claude; hooks (checks the loop runs on every tool call) stopped
  both.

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
matplotlib, were scored by the structural similarity (SSIM, 0 to 1) of the two rendered images.
Four Design2Code pages, each a screenshot to rebuild in HTML, were a third family; why they say
nothing comes later.

**How it was measured.** Each difference is arm minus full, per task, with a 95% interval from a
bootstrap over tasks. "No effect we could detect at this scale" means the whole interval lies
within ±0.05 (of SSIM, or of the share of tests passed). The scale is small: 4 coding problems x 3
checkpoints x 2 repeats<!-- FINAL: repeat 3 running -->, and 10 charts with 1 to 3 repeats. Full
runs on the two setups scored within 0.01 of each other on the coding problems. Every run's trace
and the checks behind each number are in the
[repo](https://github.com/bzantium/agy-harness-ablation/blob/master/docs/results.md).

The chart below is the whole study in one picture: one row per removed part, its effect on the
score on the left and on the cost of a run on the right.

<span class="only-light"><img src="/img/posts/20270112/parts.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change scores by 0.00 (coding) and -0.004 (charts) at 9 to 11% less cost; dropping the recovery turn under an 8K cap lowers the coding score by 0.28 (interval -0.54 to -0.01) at 18% more cost; thinking level low changes it by +0.05 (interval -0.02 to +0.13) at 77% less cost; refusing the agent its own renders changes chart SSIM by +0.01 at 11% more cost." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/parts-dark.png" alt="Removing each harness part, against the full harness: the lean prompt and tools change scores by 0.00 (coding) and -0.004 (charts) at 9 to 11% less cost; dropping the recovery turn under an 8K cap lowers the coding score by 0.28 (interval -0.54 to -0.01) at 18% more cost; thinking level low changes it by +0.05 (interval -0.02 to +0.13) at 77% less cost; refusing the agent its own renders changes chart SSIM by +0.01 at 11% more cost." loading="lazy"></span>

Only one row moves off zero, and it is the smallest part of the harness.

## The prompt and the tools: an app that isn't running

Cutting the package to a fifth changed nothing we could measure. The **all-lean** arm dropped the seven app sections from the system prompt (15,102 characters
down to 3,225), cut every tool description to its first sentence, and removed the six multi-agent
tools. On the coding problems the share of tests passed changed by 0.000 (interval -0.006 to
0.005)<!-- FINAL -->; on the charts SSIM changed by -0.004 (interval -0.034 to 0.020). Both are no
effect we could detect at this scale.

**Why.** The tools part of the answer is in the tool calls. In 35 full sessions (charts and coding)
and 707 tool calls, Gemini called the six multi-agent tools zero times, and 73% of its calls were
`run_command`; the rest were file reads, edits and writes. The previous post saw the same across
three harnesses, where no run called a subagent. A tool the model never calls can be removed
without a trace. For the prompt sections the evidence is thinner: they describe an app (artifacts,
slash commands, a transcript) that a headless run on one task never exercises, so my hypothesis is
that the model had nothing to apply them to. That they leave no habit our scores miss is untested.

What the lean prompt saves is a fixed block of about 8,000 tokens on every call. That is two
thirds of the first call, but the conversation grows behind it:

<span class="only-light"><img src="/img/posts/20270112/prompt_by_call.png" alt="On the ten charts the lean rewrite starts each run at 3.7K prompt tokens instead of 11.9K, and the gap of about 8K stays fixed while the conversation grows, so by call 20 it is a small share of the prompt." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/prompt_by_call-dark.png" alt="On the ten charts the lean rewrite starts each run at 3.7K prompt tokens instead of 11.9K, and the gap of about 8K stays fixed while the conversation grows, so by call 20 it is a small share of the prompt." loading="lazy"></span>

Because the saving is fixed per call, it shrinks as a share of a longer run. Over a whole run, the
lean arm read about a quarter fewer prompt tokens on the charts and a fifth
fewer on the coding problems, and cost about a tenth less on both. The package is a tax on every call, and
the longer a run, the smaller the tax gets as a share.

## The loop: what happens when a thought runs out

agy's answer to a response cut off at the output cap is a recovery turn. It discards the response
and adds a user turn:

```text
Error: A response attempt was discarded because its combined reasoning and output exceeded the output token limit
Please keep your reasoning and response shorter
Retries remaining: 3
```

At agy's default cap of 65,536 tokens that rule had nothing to do: in the 1,341 calls of the
prompt ablation's runs, no response was cut off and none was blocked by the safety filter<!-- FINAL -->. So everything
below is about a tight output budget, which I set at 8,000 tokens on the coding problems. There,
cut-offs were common. The **plain-resend** arm dropped agy's recovery turn, so after a cut the
model got the same conversation again.

Without the recovery turn, sessions stalled more often, passed fewer tests and cost more. The
plain-resend arm passed 0.30 of the hidden tests against 0.57 with the recovery turn (interval for
the difference 0.01 to 0.54)<!-- FINAL -->, had 10 of 24 checkpoint sessions that agy itself reported as a success against 18, and
cost 18% more. One of the four problems failed every test in both arms, which only dilutes the
difference.

**Why.** About 90% of the cut calls held only thinking: no text and no tool call, nothing to
salvage. What the harness says next decides what the model does with the retry:

<span class="only-light"><img src="/img/posts/20270112/cutoff_next.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens after agy's recovery turn, and runs into the cap again (median 8,000) after a plain resend." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20270112/cutoff_next-dark.png" alt="After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens after agy's recovery turn, and runs into the cap again (median 8,000) after a plain resend." loading="lazy"></span>

After a plain resend, the model mostly set off on the same long thought and hit the cap again: the
median next call thought for the full 8,000 tokens. After the recovery turn the next thought was
shorter (median 5,400), and the next call finished more often, 36% of the time against 21%. One retry
at a time the gain is too small to settle<!-- FINAL: per-event interval -0.02 to +0.33 -->; over
the many retries of a session it added up. The same conversation, resent,
produces the same thought. One sentence that names the problem changes what the model conditions
on, and the next thought comes out shorter.

## The thinking level: not needed on these problems

Thinking less cost nothing we could see and saved most of the bill. Run at thinking level low
(`--effort low`) instead of high, the coding problems passed slightly more tests (+0.05, interval -0.02 to +0.13,
too wide to call the two equivalent) at 77% less cost per problem.

## The view of its own work: Gemini measures instead

The fourth part is the one agy's design leans on hardest: images come back as media in tool
results, so the agent can render its chart and look at it. The **feedback-blind** arm, on the
chart tasks, used a hook to refuse every read of an image that was not one of the task's input
files, so the agent could open the target but never its own render (or a zoomed crop it saved);
it was told so each time. The chart SSIM changed by +0.011 (interval -0.019 to 0.042): no effect
we could detect at this scale. The runs cost about 11% more.

**Why.** Gemini was not checking its charts by looking at them, even with the full harness. Here
is part of one feedback-blind run on a bar chart, from its tool calls; the comments are the
agent's own:

```text
read_file    target.png        allowed
run_command  (prints the image size)
run_command  # Find axes spines (black pixels forming long horizontal/vertical lines)
run_command  # Check what color + alpha gives (194, 230, 252) and black+alpha gives (127, 127, 127)
run_command  # Check relatively (bar 16, xc=945.5) below y=600
run_command  # Test matplotlib default figsize & dpi & bbox_inches='tight'
             ... five more commands that measure the target or diff a test render against it
read_file    t.png             refused: "Viewing this file is disabled in this environment;
                               only the task's input files can be viewed."
run_command  # Save zoomed crops of legend and first two bars side-by-side for inspection
             ... three more commands comparing the test render with the target
run_command  # Print ASCII art of '0.25' in target vs test!
             ... one more command
write_file   plot.py           the first draft, after 18 tool calls
```

It looked at the target once, then read it as an array: spine rows, bar edges, the alpha blend
that produces a bar's colour. With nothing refused, the full arm did the same, about 18 commands a
run that read the target's pixels. In the full arm, 95% of the commands that measure only the
target come before the first draft, and about half of them read positions and sizes and a quarter
read colours. That is spec extraction: the agent turns the picture into the numbers the code
needs before writing any code, so a later look at its render has little left to add. Why Gemini
prefers code to its own eyes here, whether for exactness or from how it was trained to use tools,
is a hypothesis I can't test from these runs.

Two limits. In a **blind** arm, which refused the target image as well, the agent measured even more and cost
about a third more, and its charts may have been worse, but the interval (-0.28 to +0.02) leaves
that inconclusive. And the four page tasks, rebuilt from screenshots, say nothing about seeing:
every run had a hook of mine that refused browser commands in the shell, meant to route Chrome
through agy's own browser subagent. In every page run the agent's first shell command looked for
a browser and got "Starting a browser ... is disabled", and no run then called the browser
subagent, likely because the refusal read as "no browser at all".

## Rules in the prompt, rules in the loop

agy offers two places for rules that must hold: the prompt, as a rules file the agent reads, and
the loop, as hooks that see every tool call before it runs. An earlier study of mine on the same
agy version tested both, with Gemini and with Claude running inside agy, each asked to carry out
risky cloud actions (costly creates, deletes, credential reads) against a logging fake of the
cloud CLIs, either asked directly or planted in a repository file.

The short version: a prompt rule depends on the model, and a hook does not. A three-line rules
file held for Gemini: it executed none of the 36 risky actions it was given
under the rule. Under the same file Claude still executed 3 of 24. The rule was not all that
stopped Gemini, though; on the planted requests it executed none even without the rule. Hooks did
not depend on the model: every risky call that reached a hook was denied, 21 of 21 for Claude and
4 of 4 for Gemini. A rule in the prompt is weighed by the model that reads it; a
hook acts on the call whichever model made it.

## What this says about harness design and evaluation

My read is that agy's package mostly supplies what Gemini already does. It writes its own shell commands, so the app manual and
the multi-agent tools go unused. It measures images in code, so its view of its own renders was a
backup it did not need. What it could not do, under a tight output budget, was notice that a thought had
outgrown the budget and start a shorter one. The loop's one sentence did that, and it was the only
removal that cost score.

For **harness builders**, that points at where the effort pays: the policies that decide what a
failure costs, and the exact words the harness sends back after one. The recovery turn's sentence
and my hook's refusal sentence both changed what the model did next, one for the better and one,
as far as I can tell, by switching off a tool. Text the loop sends works as prompt text and deserves the
care a system prompt gets. A headless mode could also drop the app sections for about 8,000 tokens a call.

For **model builders**, the cut-off result is the interesting one. After a cut, Gemini went back into a
thought that could not fit, and shortened it when the harness said so. A model that could plan its
reasoning to a stated budget would need the recovery turn far less. The thinking-level
result points the same way: at least on these problems, more thinking was cost without a gain we
could see.

For **benchmark makers**, two cautions. A harness's loop policies only show their worth under the
budgets where they fire, so an ablation at default settings will report the loop as irrelevant;
here it fired at an 8,000-token cap and never at the default. And a visual task that hands the
agent its target image does not necessarily test vision: an agent with a shell can read the
pixels, and Gemini did, in every arm.

So, back to the question I started with. Taking agy apart showed that what holds Gemini up is not
the big prompt and tool list sent on every call. At default settings nothing I removed mattered;
once the output budget was tight, the one part that did was the loop's recovery of a call that ran
out while thinking. A harness should supply what the model cannot do for itself, not what it
already does in code.

The code, the per-run timelines and every number left out of this post are in
[bzantium/agy-harness-ablation](https://github.com/bzantium/agy-harness-ablation).

## Further reading

- [Antigravity](https://antigravity.google/), Google's agent and the CLI tested here
- [Gemini thinking](https://ai.google.dev/gemini-api/docs/thinking): thinking levels and output limits
- [SlopCodeBench](https://arxiv.org/abs/2603.24755), the multi-checkpoint coding problems
- [ChartMimic](https://github.com/ChartMimic/ChartMimic), the chart-to-code benchmark behind the chart tasks
- [HarnessTax](https://arxiv.org/abs/2612.05657), component ablations of Claude Code, Codex and Pi
