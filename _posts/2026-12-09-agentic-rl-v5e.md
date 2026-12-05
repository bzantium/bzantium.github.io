---
title: "Poor Man's Agentic RL: Gemma 4 on One 16 GB TPU Chip"
subtitle: "Google's Tunix + Gemma 4 Plane Strike recipe, moved from a TPU v6e-8 to a single v5e"
description: "The multi-turn GRPO recipe Google ran on eight v6e chips, on one 16 GB v5e: held-out win rate 28% for the base model, 91% after 100 steps."
date: 2026-12-09 15:00:00 +0900
image: /img/posts/20261209/cover.png
image_alt: "A cardboard TPU chip with TPU written in marker, taped down at two corners and with a coin taped on as a heat sink, the Plane Strike board doodled on it; an orange paper plane takes off from one of the board's hits along a dashed path, on squared paper"
tags: [TPU, JAX, Tunix, Reinforcement Learning]
---
In November, Google published a recipe that teaches Gemma 4 E2B to play a game with reinforcement
learning: [multi-turn agentic RL with Tunix](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/),
Google's JAX library for post-training. The model plays Plane Strike, a small Battleship-like game,
one strike per turn, and learns from whole games with GRPO. The run used a TPU v6e-8: eight chips
with 32 GB of memory each.

I wanted to know how much of that hardware the recipe really needs. So I moved it to a single TPU
chip on a Colab runtime, and not a v6e: one v5e, a generation older, with 16 GB of HBM, half the
memory of each chip the recipe ran on. The recipe as published doesn't even load
there, and the obvious ways around that each ran into a new wall. This post follows them in the
order I hit them, until the same game and reward trained for 100 steps on one chip: on 128
held-out games, the base model wins 28.1% and the trained adapter 91.4%.

> **TL;DR: the Plane Strike recipe on one TPU v5e chip (15.75 GiB of HBM)**
> - **LoRA on a frozen bf16 base** instead of a full fp32 fine-tune.
> - **Keep the frozen base out of the train step's outputs**, or the step quietly copies the model.
> - **Don't move weights between trainer and rollout engine; share one copy.** Swapping them
>   through host memory ran the host out of RAM. The whole run peaked at 14.43 of 15.75 GiB.
> - **Keep the adapter's optimizer in fp32.** In bf16, Adam's small updates to LoRA's A matrices
>   round to zero.
> - **Result:** held-out win rate from 28% to 91%, about five minutes per step.

## A game, a recipe and 52 GiB

Plane Strike hides an 8-cell plane on a 6 x 6 board. Each turn the model names one cell and hears
"hit" or "miss"; it wins if it finds all eight cells within 23 strikes. A game is one long
conversation, and the model's own replies in it can reach 11,776 tokens.

The recipe trains on 8 boards per step with 8 games each. The 8 games of a board form a GRPO group:
each game's reward is compared with the average of the other games in its group, and the model is
pushed toward the better games. So each step has two phases. In the rollout, an inference engine
(vLLM, in the recipe) plays 64 games. In the update, the trainer computes the loss over every token
the model wrote and takes one optimizer step. Both phases need the model's weights.

The recipe fine-tunes all of Gemma 4 E2B's 4.65B text parameters in fp32 with Adam. The weights are
17.31 GiB, and with Adam's two moments 51.94 GiB, before any gradients or activations, against
15.75 GiB on a v5e chip. The fp32 weights alone do not load: the attempt stopped at 15.69 GiB.

<span class="only-light"><img src="/img/posts/20261209/memory.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/memory-dark.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span>

The chart is the map for the rest of the post: each section below takes one bar off.

Everything here ran on Colab TPU v5e-1 runtimes (15.75 GiB of HBM, 47 GiB of host RAM) with the
recipe's game, reward and GRPO settings, on Tunix with the changes below and a few smaller patches
(all in the repo). The training run is one run, resumed three times from checkpoints. Every number,
with the run it came from, is in the repo's [results](https://github.com/bzantium/agentic-rl-v5e/blob/main/docs/results.md).

## No room for a second copy

The first change is the standard one. I froze the model in bf16 (8.66 GiB) and trained a LoRA
adapter of rank 16 on it: 23.8M parameters, 0.14 GiB with their optimizer state.

That made the model fit on the chip, and moved the problem to the rollout. The recipe plays its games in vLLM,
and vLLM loads its own copy of the weights. With the trainer holding 8.7 GiB, vLLM's weight load
stopped partway through the model with 22 MB of HBM left. Tunix has a flag that offloads the actor
to host memory for exactly this situation, but its code skips vLLM rollouts (a TODO in
`rl_cluster.py`), and the load failed at the same tensor.

## Taking turns, and a copy nobody asked for

So I made the two take turns. During the rollout, the trainer's frozen base waits in host memory
and vLLM has the chip; for the update, vLLM's weights go to the host and the base comes back. The
switch itself worked and took 6.3 s.

Then the first update of a two-game test run crashed. The train step asked XLA for about 18 GB of temporary buffers, more
than the whole chip. A LoRA train step written the usual Flax NNX way,
`nnx.jit` over the whole module, needed 18.8 GiB of temporaries on top of the 8.8 GiB it already
held (the base, the adapter and its optimizer state): the chart's second bar, 27.6 GiB. The temporaries barely changed between 2,048 and 11,776
tokens, and memory that doesn't grow with the sequence isn't activations. `nnx.jit` returns every
variable of the module as an output, so the step wrote the 8.66 GiB frozen base into fresh buffers,
next to the copy it already had.

The quick fix was to donate the module to the jitted step, which lets XLA reuse its buffers instead
of writing new ones. On the latest Tunix and vLLM, the gradient step at 2,048 tokens needed 3.25 GiB of
temporaries with the module donated, against about 18.7 GB without.

## Then the host ran out

With the copy gone, the next two-game test got through its first rollout and died at the first
switch. The host has 47 GiB, and at that moment it had to hold the model checkpoint kept in shared
memory for fast loading, the parked frozen base, vLLM's weights on their way out, and everything
else the trainer process had allocated. The process grew from 37.0 to 45.6 GB, free memory fell to 142 MiB, and a guard script
killed it before the operating system did. An earlier attempt without the guard probably also ran out
of host RAM: the whole runtime disappeared about 25 seconds after the trainer loaded.

I had a retry planned that freed the checkpoint from shared memory. Instead I stopped moving the
weights.

## Stop moving the weights

The weights were never different, only in a different place. So instead of moving them, I made the
trainer and the rollout engine use the same arrays. The game, the reward and the GRPO settings stay
the recipe's; only the engine that plays the games changes.

Tunix has its own inference engine, `vanilla_v2`, with
continuous batching and a paged KV cache, and its model runner already accepts adapter-only weight
updates. Tunix still gave a LoRA actor a separate copy for that engine, since in general the
engine runs on its own devices with its own sharding. On one chip the actor's arrays are already
where the engine needs them, so I changed that decision to
[share them when the placement matches](https://github.com/bzantium/agentic-rl-v5e/blob/main/patches/tunix/0003-rl_cluster-share-a-LoRA-actor-s-weights-with-a-coloc.patch).
The engine then runs the trainer's own frozen weights with the adapter applied in the forward pass.
Nothing is merged, and nothing moves when a step goes from rollout to update.

Sharing also changed the copy fix. A donated step hands back new base arrays every time, and the
engine would be left holding the old ones. So I split the model into the adapter and the base,
took the gradient over the adapter only, and passed the base in as an input that is never
returned. The step then needs 3.25 GiB of temporaries at 2,048 tokens and 4.77 GiB at 11,776, on
top of 8.67 GiB of inputs (13.44 GiB, the chart's third bar), and takes 0.30 s and 1.99 s per
sequence. In Tunix this is
[a small change to the PEFT trainer's jitted step]({R}patches/tunix/0002-peft_trainer-jit-LoRA-steps-with-the-frozen-base-as-.patch).
The update runs one game at a time, with the gradients accumulated over all 64 before the
optimizer step.

Tunix's engine also failed on its first step on the v5e, inside the logging of an attention
kernel; a small patch fixed it. With the shared copy, the
model and the engine with its 5 GiB KV cache took 14.07 GiB, and the whole run, training and
rollout together, peaked at 14.43 GiB: the chart's last bar.

## The adapter that did not move

The first training run used the recipe script's default learning rate, 3e-6, on this bf16 setup.
After 12 steps its win rate was still about 21%. The adapter's checkpoints showed why. Between steps
5 and 10, LoRA's A matrices changed by a norm of 0.0016, against a norm of 78.0 for the matrices
themselves. The B matrices, which start at zero and are still tiny, did move (0.019).

The LoRA library gives the adapter the dtype of the layer it wraps, so a bf16 base gets a bf16
adapter. An Adam step changes each weight by about the learning rate, 3e-6 here. The entries of A
are around 1e-2, where neighboring bf16 values are about 6e-5 apart, so almost every update rounded
back to the old value. The recipe's code keeps its model in fp32 with a comment saying just that,
that bf16 would round small Adam updates away; moving to a bf16 base had quietly dropped it.

The fix keeps an fp32 master copy of the adapter and fp32 Adam moments in the optimizer state. Each
update runs on the fp32 copy and writes its bf16 rounding into the model, so the forward pass and
the shared rollout engine stay in bf16. It added 0.18 GiB of HBM. When I restarted with the fix, I
also raised the learning rate to 3e-5, ten times the script's default, for the first 40 steps and
then let it decay, so the two changes were not tested apart.

## From 23% to 83% in 100 steps

<span class="only-light"><img src="/img/posts/20261209/curve.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/curve-dark.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span>

The 10-step mean win rate rose from 23.0% over steps 0-9 to 83.0% over steps 90-99. More than two
thirds of that gain came in the first 40 steps. The first thing the model learned was the rules:
invalid strikes per game fell by more than four fifths within 20 steps. Games got shorter too, as
more of them ended with all eight cells found. Single steps scatter around the curve because each
is only 64 games.

A training win rate is measured on the games the model is learning from. So the last check uses
the recipe's evaluation seeds, which training never used: 32 boards, 4 games each, at the training
temperature of 0.7, once with the base model and once with the step-100 adapter. The board
generator only makes 45 plane layouts, and the 800 training boards covered all of them, so this
tests new games, not new plane positions.

<span class="only-light"><img src="/img/posts/20261209/heldout.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/heldout-dark.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span>

The adapter won 117 of 128 games, the base model 36. It also almost stopped making invalid strikes,
and its games were shorter.

Once compiled, a training step took about five minutes (median 310 s), about ten hours in all.
The 100 steps did not run in one go: two stops were planned, and one runtime loss moved the run to
a new runtime from its last checkpoint. Colab had already taken three runtimes in a little over an
hour while I was hitting the walls above.

## Look for the copy, share the weights, keep the optimizer in fp32

- **Look for a weight-sized temporary when a LoRA step runs out of memory.** If the temporaries
  don't grow with sequence length, the step is copying the model, not storing activations.
- **On a small accelerator, share one set of weights between trainer and rollout engine instead of
  swapping them.** The adapter can be applied in the forward pass, so the engine never needs merged
  weights, and nothing goes through host memory.
- **Give a low-precision adapter a high-precision optimizer, and check that it moves.** Compare
  the adapter's checkpoints: a bf16 A matrix rounded its updates away, and the run only looked flat.

The code, the Tunix patches and the commands to rerun every number are in
[the repo](https://github.com/bzantium/agentic-rl-v5e#reproduce).

## Further reading

- [Multi-turn agentic RL with Tunix and Gemma 4 on Google TPUs](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/), the recipe this post starts from
- [windmaple/planestrike-gemma4-rl](https://github.com/windmaple/planestrike-gemma4-rl), the recipe's code
- [Tunix documentation](https://tunix.readthedocs.io/)
- [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
