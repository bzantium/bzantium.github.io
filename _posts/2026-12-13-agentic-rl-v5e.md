---
title: "Poor Man's Agentic RL: Gemma 4 on One 16 GB TPU Chip"
subtitle: "Google's Tunix + Gemma 4 Plane Strike recipe ran on eight v6e chips. All I could get was one v5e on Colab Pro."
description: "Google's agentic RL recipe ran on eight TPU v6e chips. On one 16 GB v5e from Colab Pro, the held-out win rate went from 28% to 91% in 100 steps."
date: 2026-12-13 09:00:00 +0900
image: /img/posts/20261209/cover.png
thumb: /img/posts/20261209/thumb.jpg
image_alt: "A cardboard TPU chip with TPU written in marker, taped down at two corners and with a coin taped on as a heat sink, the Plane Strike board doodled on it; an orange paper plane takes off from one of the board's hits along a dashed path, on a green cutting mat with a ruler edge"
tags: [TPU, JAX, Tunix, Reinforcement Learning]
---
In November, Google published a recipe that teaches Gemma 4 E2B to play a game with reinforcement
learning: [multi-turn agentic RL with Tunix](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/),
Google's JAX library for post-training. The model plays Plane Strike, a small Battleship-like game,
and learns from whole games with GRPO. The run used a TPU v6e-8: eight chips with 32 GB of memory
each, 256 GB in all.

I read it and wanted to reproduce it myself. Renting a v6e-8 on Google Cloud was too expensive for
a side project. All I had was a Colab Pro subscription, the kind anyone can buy. Colab Pro lists
v6e runtimes too, but whenever I tried, I never got one. So I settled on what I could get: a single
v5e chip, a generation older, with 16 GB of memory. The recipe had 256 GB to work with. I had 16,
and the model wouldn't even load. (16 GB is the chip's rated size; JAX reports it as 15.75 GiB, and
from here on every measured memory number is in GiB.)

This post follows the walls in the order I hit them, and
what got me past each one, until the same game and reward trained for 100 steps on that one chip
and the model clearly learned to play.

> **TL;DR: the Plane Strike recipe on one 16 GB TPU v5e chip**
> - **Train a small LoRA adapter on a frozen, half-precision (bf16) model** instead of fine-tuning
>   every weight in full precision.
> - **Make sure the training step doesn't copy the frozen model.** A common way of writing it
>   quietly does, and that copy alone overflows the chip.
> - **Let training and game play share one copy of the weights** instead of swapping copies through
>   the host's RAM, which ran out. The whole run peaked at 14.43 of the chip's 15.75 GiB.
> - **Keep the adapter's optimizer in full precision (fp32).** In bf16 the small updates round to
>   zero and nothing is learned.
> - **Result:** on 128 games it never trained on, the win rate went from 28.1% for the base model to
>   91.4% for the trained adapter, at about five minutes per training step.

## 256 GB in the recipe, 16 on my chip

Plane Strike hides an 8-cell plane on a 6 x 6 board. The model plays in thinking mode: each turn it
reasons, then calls a strike tool on one cell and hears "hit" or "miss". It wins if it finds all
eight cells within 23 strikes. A game is one long conversation, and the model's own replies in it
can reach 11,776 tokens.

The recipe trains on 8 boards per step with 8 games each. The 8 games of a board form a GRPO group:
each game's reward is compared with the average of the other games in its group, and the model is
pushed toward the better games. So each step has two phases. In the rollout, an inference engine
(vLLM, in the recipe) plays 64 games. In the update, the trainer computes the loss over every token
the model wrote and takes one optimizer step. Both phases need the model's weights.

The recipe fine-tunes all of Gemma 4 E2B's 4.65B text parameters in fp32 with Adam. The weights are
17.31 GiB, and with Adam's two moments 51.94 GiB, before any gradients or activations. My chip has
15.75 GiB of HBM, its own fast memory. I tried loading the fp32 weights anyway, and the load stopped at 15.69 GiB.

<span class="only-light"><img src="/img/posts/20261209/memory.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/memory-dark.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span>

Everything kept the recipe's game, reward and GRPO settings. How each number was measured, and the
run it came from, is in the repo's [results](https://github.com/bzantium/agentic-rl-v5e/blob/main/docs/results.md).

## LoRA fit the model, then vLLM had nowhere to go

The first change was the standard one. I froze the model in bf16 (8.66 GiB) and trained a LoRA
adapter of rank 16 on it: 23.8M parameters, 0.14 GiB with their optimizer state. The model fit.

The rollout didn't. The recipe plays its games in vLLM, and vLLM loads its own copy of the weights.
With the trainer holding its 8.66 GiB, vLLM's weight load stopped partway through the model with about
0.02 GiB left. Tunix has a flag that offloads the trainer's model to host memory for exactly this
situation. I turned it on, and the load failed at the same tensor: the flag's code skips vLLM
rollouts (a TODO in `rl_cluster.py`).

## Taking turns, and a copy I never asked for

So I made the two take turns. During the rollout, the trainer's frozen base waits in host memory
and vLLM has the chip; for the update, vLLM's weights go to the host and the base comes back. In a
two-game test the switch worked and took 6.3 s.

The first update crashed. JAX compiles each training step with XLA, its compiler, and XLA plans
some scratch memory for the step, called temporaries. This step wanted more temporaries than the
whole chip holds.

I had seen that before. That morning, before trying vLLM at all, I had measured a LoRA training
step on its own, written the usual way in Flax NNX: one `nnx.jit` call that compiles the step over
the whole model. It needed 18.8 GiB of temporaries on top of the 8.8 GiB of model and adapter it
already held: 27.6 GiB, the chart's second bar. The clue was that the temporaries barely changed
between 2,048 and 11,776 tokens. Activations grow with the sequence, so this was something else.
`nnx.jit` hands every part of the model back as an output of the step, the frozen part included, so
the step wrote the 8.66 GiB frozen base into fresh memory, next to the copy it already had.

The quick fix was donation: marking the model as donated tells XLA it may reuse the input's memory
for the output instead of allocating new memory. With it, the step at 2,048 tokens needed 3.25 GiB
of temporaries.

## Three runtimes in an hour, then the host ran out

Within an hour of that fix, while the next probes ran, my Colab runtime disappeared. So did the next
two, each about half an hour after I got it: three runtimes lost in a little over an hour, each
taking the installed environment and any logs I hadn't copied off. Part of this was Colab itself,
and I never solved that part: I kept a cell running in case idle runtimes were being reclaimed, and
when a runtime was gone I asked for a new one until I got it.

The third loss was different. It happened about 25 seconds after the trainer loaded its model, so
on the next runtime I added a guard script that watches the host's RAM and kills the trainer before
the operating system runs out. The next two-game test reached the first switch, and the guard fired.
At that moment the host's 47 GiB held a copy of the model files that I kept in RAM so restarts load
fast, the parked frozen base, vLLM's weights on their way out, and everything else the trainer had
allocated. Free memory fell to 142 MiB before the guard killed the trainer. The runtime survived.
That is very likely what took the third one.

I could have freed the copy of the model files and tried again. But the guard had shown what the
real problem was: every switch put another full copy of the weights in host memory.

## Stop moving the weights

The trainer and vLLM were holding the same weights anyway. So instead of moving them, I made the trainer and the rollout engine use the
same arrays. The game, the reward and the GRPO settings stay
the recipe's; only the engine that plays the games changes.

Tunix has its own inference engine, `vanilla_v2`, with continuous batching and a paged KV cache,
and its model runner already accepts adapter-only weight updates. Tunix still gave that engine its own
copy of a LoRA model's weights, because in general the engine runs on other chips. On one chip
there is nothing to copy, so I changed that decision to
[share them when both sit on the same chip](https://github.com/bzantium/agentic-rl-v5e/blob/main/patches/tunix/0003-rl_cluster-share-a-LoRA-actor-s-weights-with-a-coloc.patch).
The engine then runs the trainer's own frozen weights with the adapter applied in the forward pass.
Nothing is merged, and nothing moves when a step goes from rollout to update.

Sharing meant the donation fix had to go. The rollout engine and the trainer now hold the same
arrays. Donating them lets XLA reuse their memory, so the engine would lose its weights. So I split
the model into the adapter and the base, took the gradient over the adapter only, and passed the
base in as an input the step never returns. No copy, no donation: the step needs the same 3.25 GiB
of temporaries at 2,048 tokens as the donated one, and 4.77 GiB at 11,776, which with the model
and adapter is the chart's third bar. In Tunix this is
[a small change to the PEFT trainer's jitted step](https://github.com/bzantium/agentic-rl-v5e/blob/main/patches/tunix/0002-peft_trainer-jit-LoRA-steps-with-the-frozen-base-as-.patch).

The first full step still didn't run. Tunix's engine failed on its first step on the v5e, inside
the logging of an attention kernel; a small patch fixed that. Then the first update at the recipe's
size ran out of memory again, because Tunix trains on a whole group of 8 games at once. I changed it
to train one game at a time and accumulate the gradients over all 64. With that, the model and the engine with its 5 GiB KV cache took 14.07 GiB, and the whole run, training
and rollout together, peaked at 14.43 GiB. I have since filed versions of the
Tunix fixes upstream, as google/tunix
[#3601](https://github.com/google/tunix/pull/3601) to [#3605](https://github.com/google/tunix/pull/3605).

## Ten steps that went nowhere

Everything fit. The first real training run, with a bf16 adapter, used the recipe script's default
learning rate, 3e-6. Its step 0, before any update, won 25% of its games, and its first ten steps
averaged 21.6%. Nothing was being learned.

The adapter's checkpoints showed why. A LoRA adapter is two small matrices per layer, A and B.
Between steps 5 and 10, the A matrices changed by about two hundred-thousandths of their size (a
change with norm 0.0016 against a norm of 78.0). They had in effect not moved. The B matrices start
at zero, so they were still tiny, and they did move: a change of 0.019, almost half of their size
(0.029 growing to 0.042). That contrast was the clue, because only very small numbers can take very
small steps in bf16.

The LoRA library gives the adapter the dtype of the layer it wraps, so a bf16 base gets a bf16
adapter. An Adam step changes each weight by about the learning rate, 3e-6 here. The entries of A
are around 1e-2, where neighboring bf16 values are about 6e-5 apart, so almost every update rounded
back to the old value. The recipe's code keeps its model in fp32 with a comment saying just that:
bf16 would round small Adam updates away. Moving to a bf16 base had quietly dropped it.

The fix keeps an fp32 master copy of the adapter and fp32 Adam moments in the optimizer state. Each
update runs on the fp32 copy and writes its bf16 rounding into the model, so the forward pass and
the shared rollout engine stay in bf16. The fp32 copy and fp32 moments (in place of bf16 ones)
added 0.18 GiB of HBM. When I restarted with the fix, I
also raised the learning rate to 3e-5, ten times the script's default, for the first 40 steps and
then let it decay, so the two changes were not tested apart. This time it moved: in the fixed run, steps 10-19
won 40.2% of their games, against 23.0% for its steps 0-9.

## 83% in training, 91% on games it never saw

<span class="only-light"><img src="/img/posts/20261209/curve.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/curve-dark.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span>

The first thing the model learned was the rules: invalid strikes per game fell by more than four fifths within 20
steps. Games got shorter too, as more of them ended with all eight cells found.

Google's run went further. Its post reports about 95% after 100 steps, with a full fp32 fine-tune
on the v6e-8. Both training curves started in the low 20s. (Google's text gives its base model
9.4%, but that is a separate 32-game test, not the start of its curve.)

A training win rate is measured on the games the model is learning from. So the last check uses
the recipe's evaluation seeds, which training never used: 32 boards, 4 games each, at the training
temperature of 0.7, once with the base model and once with the step-100 adapter. These are new
games, though not new plane positions: the game only has 45 layouts, and training saw them all.

<span class="only-light"><img src="/img/posts/20261209/heldout.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/heldout-dark.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span>

It also almost stopped making invalid strikes,
and its games were shorter. For one chip and a 23.8M-parameter adapter on a frozen model, that is a
result I am happy with.

## Ten hours, three restarts, and the last compute units

Once compiled, a training step took about five minutes (median 310 s): about ten hours of steps,
compiles included. They did not run in one go. I stopped and resumed the run twice by plan, at steps
5 and 63. Then, in step 95, the runtime disappeared. It had been up for about a day, the first half
of it spent on the probes and on the failed bf16 run, and the run moved to a new runtime from its
step-90 checkpoint. The held-out test ran on that last runtime. A
few hours later it was gone too, and the subscription's compute units were used up.

## One chip, most of the way

What I would tell myself before starting:

- **When a LoRA step runs out of memory, look for a weight-sized temporary.** If the temporaries
  don't grow with sequence length, the step is copying the model, not storing activations.
- **On a small accelerator, share one set of weights between trainer and rollout engine.** The
  adapter can be applied in the forward pass, so nothing has to move through host memory.
- **Give a low-precision adapter a high-precision optimizer, and check that it moves.** A flat run
  can be an adapter whose updates round to zero.

The recipe had 256 GB to work with. I had 16, and at first the model wouldn't even load. In the
end the whole run peaked at 14.43 of the chip's 15.75 GiB, and on games it never trained on, the
win rate went from 28.1% to 91.4%. One chip, a Colab Pro subscription and a few patches got most of
the way to what the recipe did on eight.

The code, the Tunix patches and the commands to rerun every number are in
[the repo](https://github.com/bzantium/agentic-rl-v5e#reproduce).

## Further reading

- [Multi-turn agentic RL with Tunix and Gemma 4 on Google TPUs](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/), the recipe this post starts from
- [windmaple/planestrike-gemma4-rl](https://github.com/windmaple/planestrike-gemma4-rl), the recipe's code
- [Tunix documentation](https://tunix.readthedocs.io/)
- [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
