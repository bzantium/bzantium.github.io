---
title: "RL Made Gemma 4 a Gadget Specialist, Not Yet a Physicist"
subtitle: "Gemma 4 26B-A4B designs Kinetix physics gadgets in two turns, trained with SFT then GRPO in Tunix on one Cloud TPU v6e-8, and tested on tasks it never saw."
description: "RL against a physics simulator lifted Gemma 4 26B from 10% to 74% on new gadget tasks of the kinds it practiced, and only from 11% to 18% on a new kind."
date: 2026-12-31 09:00:00 +0900
image: /img/posts/20261231/cover.png
thumb: /img/posts/20261231/thumb.jpg
image_alt: "A small clay robot in a leather pilot cap and goggles grips the steering wheel of a green box car on orange wheels that has crossed a red strip and stopped at a blue wall. It squints over the wall at a contraption it has never seen: a green block on a gray pedestal, an orange ball under a green plank and a small blue tile. AI-generated image (Gemini)."
tags: [Gemma, TPU, Tunix, Reinforcement Learning]
---
Most reinforcement learning on language models today grades text with text. The model writes an
answer, and a string match or a unit test says whether it is right. That recipe, often called
RLVR (RL with verifiable rewards), is how open models learned to do math and write code that
passes tests. I wanted to know whether it still holds when the grader is a physics engine. A
language model can tell you why a ball rolls down a ramp. Can it build the ramp?

So I gave [Gemma 4 26B-A4B](https://huggingface.co/google/gemma-4-26B-A4B-it), a
mixture-of-experts model with about 4B active parameters, a set of small physics puzzles in
[Kinetix](https://arxiv.org/abs/2410.23208), a 2D physics simulator written in JAX. Each puzzle
describes a scene in words: a green ball on a shelf, a blue tile on the floor, a budget of parts.
The model answers with a gadget written as JSON. Kinetix runs it for ten seconds and says whether
the green object reached the blue one. If it missed, the model sees what happened and gets one more
try. Kinetix is usually a benchmark for RL agents that act in the scene step by step; here it only
grades a design the model writes in one go, the way a unit test grades a function. I trained with
supervised fine-tuning (SFT) and then GRPO in [Tunix](https://github.com/google/tunix), Google's
JAX post-training library, on one Cloud TPU v6e-8: eight chips, where my
[last RL post](/posts/agentic-rl-v5e/) had one.

It worked, on one kind of task. On new tasks from the gadget families it practiced, success went
from 10% to 74% in two tries, and even its first try, made without thinking, beat that of Gemini
3.8 Flash, which thinks. On a family of
gadgets it never practiced, it went from 11% to 18%, while Flash's first try solved 62%. The rest
of this post follows the training in the order it happened and then asks what the model actually
learned.

**Key takeaways**

- A physics simulator can stand in for a unit test: after SFT, the same GRPO recipe that trains
  math and code lifted held-out success on practiced gadget families from 36% to 74% in 50 steps.
- Test at two distances. New tasks from familiar families showed a large gain; a new family showed
  a small one, and only the second number says how much physics the model learned.
- Watch the share of groups whose samples all score the same. It tells you the training set is
  used up: here it reached 89% by step 50, and 50 more steps on the same tasks lowered held-out
  success from 74% to 62%.
- Compare a second try with feedback against a fresh first try. Here, on practiced tasks, the
  feedback was worth no more than a fresh sample.

## A gadget is a JSON file, a goal is a touch

There are 20 hand-made tasks in four families. In family A a ball falls from the ceiling and must
land on a blue tile, so the model builds ramps. In family B the model builds a vehicle around a
green box and drives it into a blue wall. In family C a green block or ball rests in place and must
be knocked or pushed onto blue. In family D the model uses motors and thrusters to lift or launch
something. Each task comes in several variants with the objects moved a little.

A prompt lists the scene objects with their positions and sizes, the goal and the parts budget. The
answer is one JSON design: boxes and balls with positions and angles, joints (optionally with a
motor), and thrusters. Here is a real one from the trained model, on a family C task it never saw:

```text
Goal: A tall green block stands on a gray pedestal. Knock it over to the left so it lands on the
blue tile.
Scene objects:
- id "pedestal": gray fixed box at x=2.93, y=0.9, w=0.6, h=1.0
- id "tower": GREEN movable box at x=2.93, y=2.0, w=0.2, h=1.2
- id "goal": BLUE fixed box at x=1.41, y=0.45, w=1.76, h=0.1
You may add at most 3 boxes, 2 balls, 1 joints and 0 thrusters.
```

```text
I will drop a heavy ball from the upper right onto the right side of the green tower to knock it
over to the left.
{"parts": [{"id": "rock1", "shape": "ball", "x": 3.4, "y": 3.6, "r": 0.22, "fixed": false}],
 "joints": [], "thrusters": []}
```

The ball missed the tower, and the simulator's reply became the second user turn:

```text
The simulator ran your design for 10 seconds and the goal was NOT reached. The green object
"tower" started at x=2.93, y=2.0 and ended at x=2.93, y=2.0. Its centre came within 2.17 of the
blue goal's centre (it started 2.17 away). Change the design so the goal is reached.
```

<span class="only-light"><img src="/img/posts/20261231/loop.png" alt="Diagram: the task prompt goes to Gemma, which writes a JSON design; Kinetix simulates it for 10 seconds; on a miss, the feedback text goes back and Gemma writes a second design; touching the goal ends the episode with reward 1." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261231/loop-dark.png" alt="Diagram: the task prompt goes to Gemma, which writes a JSON design; Kinetix simulates it for 10 seconds; on a miss, the feedback text goes back and Gemma writes a second design; touching the goal ends the episode with reward 1." loading="lazy"></span>

The reward is the final answer's: 1 if the green object touched blue before touching red, 0.1 plus
up to 0.4 for how close it came if the design ran but missed, 0.02 if the design could not be
built, and 0 if there was no JSON at all.

The test set sits at two distances from training. The near one is three whole tasks held out from
the practiced families (A5, B4 and D3, all nine variants each): new scenes, familiar kinds of
gadget. B4 is the closest: its text is a training task's (B1) plus a red strip on the floor. The
far one is all of family C, five tasks with nine variants each (45 goals), a kind of gadget never
trained on. No held-out task appears
in any training data. Every number below is success over 8 samples per goal, up to
two tries each, 216 episodes on the near tasks and 360 on family C.

Out of the box, Gemma solved 10% of the near tasks and 11% of family C. Google's Gemini 3.8 Flash,
which I also use as a teacher below, solved 29% and 62% with a single try, its thinking turned on. So family C is
not hard in itself: a model that knows some mechanics finds most of it easy.

## Copying the teacher did not reach the new family

The first move was the usual one: show Gemma good answers. I collected 1,688 designs that worked
on the training tasks, 721 of them Flash's own answers and 967 found by random and evolutionary
search in the simulator, and fine-tuned LoRA adapters on attention and the dense MLP layers.

On the near tasks, SFT more than tripled success, from 10% to 36%. Part of that is format: the
share of first answers the simulator could run went from 55% to 75%. But success among the designs
that ran rose too, from 13% to 33%, so the model also learned what works for these families.

Family C did not move with it. Two-try success went from 11% to 6%, and first-try success stayed
near 4%. With only five tasks in the family that drop is within noise, but one change is clear:
before SFT, the second try on family C did better than a fresh first try would have, and after SFT
it did not. Copying answers for ramps, vehicles and launchers taught the model those gadgets and,
as far as these numbers can tell, nothing about knocking things over.

SFT left a useful situation behind, though. On the near tasks, at least one of 8 samples solved 96%
of the goals, while a single sample solved only 36%. The model could already find a working design;
it just rarely found it first. That is the case GRPO is built for.

## Fifty steps from 36% to 74%

GRPO samples a group of answers for each prompt, scores them, and pushes the model toward the
answers that scored above their group's average. In Tunix the two-turn episode is an agentic
environment: the policy writes a design, and the environment sends it to Kinetix and returns
either the feedback as the next user turn or, on the last turn, the reward. Each step took 8
training goals and 8 episodes per goal, from 87 training goals in families A, B and D. I kept the
SFT adapters and added LoRA to the routed experts as well (the mixture-of-experts layers), with no
KL penalty, a learning rate of 3e-5, and a slightly looser upper clip on the policy ratio (0.28
instead of 0.2), one of the changes [DAPO](https://arxiv.org/abs/2503.14476) made to GRPO.

<span class="only-light"><img src="/img/posts/20261231/journey.png" alt="Line chart of held-out success in two turns. Near tasks: base 10%, SFT 36%, GRPO step 50 74%, step 100 62%, GRPO-2 70 to 76%. New family C: 11%, 6%, 18%, step 100 10%, GRPO-2 21 to 30%. Gemini Flash's first try is 29% on the near tasks and 62% on family C." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261231/journey-dark.png" alt="Line chart of held-out success in two turns. Near tasks: base 10%, SFT 36%, GRPO step 50 74%, step 100 62%, GRPO-2 70 to 76%. New family C: 11%, 6%, 18%, step 100 10%, GRPO-2 21 to 30%. Gemini Flash's first try is 29% on the near tasks and 62% on family C." loading="lazy"></span>

Fifty steps doubled the near tasks, from 36% to 74%. The gain is broad: A5 (ramps) went to 93%,
and B4 (a vehicle that must not touch a red strip) and D3 (launch a ball onto a high tile) to about
65% each. Resampling the 27 goals (a bootstrap) puts the standard error at 3.5 points.

The first thing to rule out was format. If GRPO had only taught the model to write JSON the
simulator accepts, success would rise while success among valid designs stayed flat. Valid first
answers did reach 99.5%, but success among them also went from 33% to 53%. The model's designs got
physically better on these tasks, not only tidier.

The second was a comparison with the teacher. On the first try alone, Gemma now solved 53% of the
near tasks and Flash 29%. Flash spends about 2,800 thinking tokens per answer and Gemma none, so
this is not a claim that Gemma reasons better. Part of the lead came before RL: on B4, the task
closest to training, the search-found vehicles in the SFT data had already put Gemma's first try
far ahead of Flash's. GRPO's own first-try gains came on the ramps of A5 (31% to 89%) and the
launchers of D3 (10% to 35%).

What GRPO changed is mostly how often the first sample works. Every near goal it solved had
already been solved at least once by the 32 earlier samples per goal (8 each from the base model
and three SFT checkpoints), and the share of single samples that worked doubled. That is the pattern
[Yue et al.](https://arxiv.org/abs/2504.13837) report for math and code: RL sharpens what the
model can already reach. Here the earlier samples already covered every near goal, so this test
could not have shown more than that.

## The training set ran out of signal

A GRPO group whose 8 samples all get the same reward has no advantage to learn from. In the first
ten steps, 10% of groups were like that. By steps 50 to 59, 89% were, and the model solved 97% of
its training episodes. The training set was used up.

<span class="only-light"><img src="/img/posts/20261231/signal.png" alt="Line chart: the share of GRPO groups with all-equal rewards rises from 10% in the first ten steps to 89% by steps 50-59; GRPO-2 on harder goals starts at 24% and reaches 71%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261231/signal-dark.png" alt="Line chart: the share of GRPO groups with all-equal rewards rises from 10% in the first ten steps to 89% by steps 50-59; GRPO-2 on harder goals starts at 24% and reaches 71%." loading="lazy"></span>

The run went on to step 100, and the near tasks fell to 62%. The average hides a trade: B4 rose
to 99% while D3 collapsed from 65% to 18%. It is not that family D stopped being trained: most of
the few groups that still had a spread came from family D's training goals. With one seed and three
near tasks I can't say why D3 fell, only that more steps on a used-up training set did not help.

The fix I tried was harder data. A second run (GRPO-2) started from step 50 on 61 harder training
goals, with another of DAPO's changes, dynamic sampling: a goal whose 8 rewards all tied sat out
the next four batches.
The share of tied groups started at 24% instead of 89%, but it passed 70% again within 60 steps:
harder data delayed the saturation without stopping it. The near tasks stayed between 70% and 76%,
and D3 fell again, this time while signal was still plentiful.

Which checkpoint to report is a choice, so I fixed a rule: judge on the near tasks only, and keep
the earliest checkpoint unless a later one is more than about 3 points better. I wrote it five
minutes after seeing step 50's evaluation and before any later one. Step 50 won, since GRPO-2's
best (76%) is under the margin. The rule ignores family C, where GRPO-2's step 30 did better than
the pick, 30% against 18%.

## A new family, and what a second look is worth

On family C, the picked checkpoint went from 11% to 18%. Gemma's first try solved 7% where
Flash's solved 62%. The gain is uneven: two of the three tasks that topple a block (C1 and C4)
moved, while the two that need a ball or box taken off a high shelf (C3 and C5) stayed near zero.

<span class="only-light"><img src="/img/posts/20261231/per_task.png" alt="Grouped bars per held-out task. GRPO step 50 reaches 93, 64 and 65% on A5, B4 and D3, above Gemini Flash's first try; on family C it reaches 24, 19, 1, 46 and 0%, below Flash's 39 to 79%." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261231/per_task-dark.png" alt="Grouped bars per held-out task. GRPO step 50 reaches 93, 64 and 65% on A5, B4 and D3, above Gemini Flash's first try; on family C it reaches 24, 19, 1, 46 and 0%, below Flash's 39 to 79%." loading="lazy"></span>

On family C, RL taught the model to write designs that run and to use a second try, not to design
better first tries. First tries gained 3 points, and all of it is format: almost every first answer
now ran (97.5%, up from 35%), but success among those did not rise. The other 4 points came from
second tries, below. Of the 26 C goals the picked checkpoint solved at least once in 8 samples, only
one had never been solved by the pre-RL samples. GRPO-2 did better, 21% to 30% with four new goals, at the cost to D3 noted
above; I can't tell whether the harder goals or the dynamic sampling made the difference.

<span class="only-light"><img src="/img/posts/20261231/rollouts.png" alt="Simulation frames of two real episodes from the picked checkpoint. On held-out task B4 the model's two motor wheels carry the green box over the red strip into the blue wall. On new-family task C3 the model adds a fixed ramp below the shelf, but the green ball never leaves the shelf." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261231/rollouts-dark.png" alt="Simulation frames of two real episodes from the picked checkpoint. On held-out task B4 the model's two motor wheels carry the green box over the red strip into the blue wall. On new-family task C3 the model adds a fixed ramp below the shelf, but the green ball never leaves the shelf." loading="lazy"></span>

Two tries beat one, but is that the feedback or just a second sample? A fair test compares the
second try with a fresh first try, which the 8 samples per goal let me compute. On the near tasks,
at the picked checkpoint, the feedback was worth no more than a fresh try. On family C it was worth
3 to 5 points more for the base model and at GRPO steps 50 and 100, and nothing after SFT. What the
feedback fixed changed, though. The base model's extra wins mostly repaired designs the simulator
had rejected; at the picked checkpoint every one followed a design that ran and missed, so there
the model used the report of what its gadget did.

## Eight simulators on one host

The slow part of a GRPO step was the simulator on the host's CPUs, not the TPU. Each step rolls
out 64 episodes, each with up to two ten-second simulations, while the training update itself took
about 30 seconds. Running eight simulator processes on the VM instead of one cut a warm step from
about 70 seconds to 46-62, with identical rewards. Together with an evaluation path that skips the
training update, it also cut a held-out evaluation to about half.

## A specialist, so far

The recipe that trains math and code transferred to a physics grader with almost no changes. The
model writes text, the simulator scores it, and 50 GRPO steps took Gemma 4 from 36% to 74% on new
tasks of the kinds it practiced. What I would carry to the next project is less that number than
the checks in the takeaways, which are what told the specialist apart from the physicist.

What is left:

- **One RL seed.** The picked run is one GRPO seed. GRPO-2's checkpoints, which continue from it
  and so are not independent, landed at 72%, 76% and 70% at steps 30, 50 and 60, and the 3.5-point
  standard error is within-task noise over three tasks, so another seed could land several points
  away.
- **Three near tasks.** The near test set is nine variants each of three tasks, and per-task swings
  between checkpoints reached 30 to 50 points.
- **No thinking for Gemma.** Flash thought before answering and Gemma did not; Flash also had no
  second try here.

So, can it build the ramp? On the kinds of gadgets it practiced, yes, three times in four. On a
kind it never practiced, it mostly cannot: RL mostly
made it solve more often the goals it could already solve. What transfer I saw came from a second
run on harder goals, at one of its checkpoints, and cost it D3. Fifty steps against a simulator made Gemma a gadget
specialist. It is not yet a physicist.

The code, the run outputs and the commands to rebuild every table and figure are in
[the repo](https://github.com/bzantium/gemma4-gadget-grpo#reproduce).

## Further reading

- [Kinetix: Investigating the Training of General Agents through Open-Ended Physics-Based Control Tasks](https://arxiv.org/abs/2410.23208) (Matthews et al., ICLR 2025)
- [DeepSeekMath](https://arxiv.org/abs/2402.03300), where GRPO was introduced
- [DAPO](https://arxiv.org/abs/2503.14476): the looser upper clip and dynamic sampling
- [SFT Memorizes, RL Generalizes](https://arxiv.org/abs/2501.17161) (Chu et al., 2025)
- [Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?](https://arxiv.org/abs/2504.13837) (Yue et al., 2025)
- [Tunix](https://github.com/google/tunix), JAX post-training for LLMs
