---
title: "Poor Man's Agentic RL: Gemma 4 on One 16 GB TPU Chip"
subtitle: "Google's Tunix + Gemma 4 Plane Strike recipe ran on eight v6e chips. All I could get was one v5e on Colab Pro."
description: "Google's agentic RL recipe ran on eight TPU v6e chips. On one 16 GB v5e from Colab Pro, the held-out win rate went from 28% to 91% in 100 steps."
date: 2026-12-09 15:00:00 +0900
image: /img/posts/20261209/cover.png
image_alt: "A cardboard TPU chip with TPU written in marker, taped down at two corners and with a coin taped on as a heat sink, the Plane Strike board doodled on it; an orange paper plane takes off from one of the board's hits along a dashed path, on squared paper"
tags: [TPU, JAX, Tunix, Reinforcement Learning]
---
The recipe had 256 GB of TPU memory. I had 16, and the model wouldn't even load.

In November, Google published a recipe that teaches Gemma 4 E2B to play a game with reinforcement
learning: [multi-turn agentic RL with Tunix](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/),
Google's JAX library for post-training. The model plays Plane Strike, a small Battleship-like game,
and learns from whole games with GRPO. The run used a TPU v6e-8: eight chips with 32 GB of memory
each.

I read it and wanted to reproduce it myself. Renting a v6e-8 on Google Cloud was too expensive for
a side project. All I had was a Colab Pro subscription, the kind anyone can buy. Colab Pro lists
v6e runtimes too, but whenever I tried, I never got one. So I settled on what I could get: a single
v5e chip, a generation older, with 16 GB of memory.

It took a lot more than changing a flag. This post follows the walls in the order I hit them, and
what got me past each one, until the same game and reward trained for 100 steps on that one chip.
On 128 games it never trained on, the base model wins 28.1% and the trained adapter 91.4%.

> **TL;DR: the Plane Strike recipe on one TPU v5e chip (15.75 GiB of HBM)**
> - **LoRA on a frozen bf16 base** instead of a full fp32 fine-tune.
> - **Keep the frozen base out of the train step's outputs**, or the step quietly copies the model.
> - **Don't move weights between trainer and rollout engine; share one copy.** Swapping them
>   through host memory ran the host out of RAM. The whole run peaked at 14.43 of 15.75 GiB.
> - **Keep the adapter's optimizer in fp32.** In bf16, Adam's small updates to LoRA's A matrices
>   round to zero.
> - **Result:** held-out win rate from 28% to 91%, about five minutes per step, on one Colab Pro
>   runtime at a time.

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
15.75 GiB. I tried loading the fp32 weights anyway, and the load stopped at 15.69 GiB.

<span class="only-light"><img src="/img/posts/20261209/memory.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/memory-dark.png" alt="HBM per configuration against the chip's 15.75 GiB: the recipe's fp32 weights and Adam state alone take 51.94 GiB, a LoRA step written the usual NNX way 27.58, the same step with the frozen base split out 13.44, and training plus rollout on one shared copy peaked at 14.43 GiB over 100 steps." loading="lazy"></span>

I had to take those bars down one at a time.

Everything ran on Colab TPU v5e-1 runtimes (15.75 GiB of HBM, 47 GiB of host RAM) with the
recipe's game, reward and GRPO settings, on Tunix with the changes below and a few smaller patches.
The training run is one run, resumed three times from checkpoints. How each number was measured,
and the run it came from, is in the repo's [results](https://github.com/bzantium/agentic-rl-v5e/blob/main/docs/results.md).

## LoRA fit the model, then vLLM had nowhere to go

The first change was the standard one. I froze the model in bf16 (8.66 GiB) and trained a LoRA
adapter of rank 16 on it: 23.8M parameters, 0.14 GiB with their optimizer state. The model fit.

The rollout didn't. The recipe plays its games in vLLM, and vLLM loads its own copy of the weights.
With the trainer holding 8.7 GiB, vLLM's weight load stopped partway through the model with 22 MB of
HBM left. Tunix has a flag that offloads the trainer's model to host memory for exactly this
situation. I turned it on, and the load failed at the same tensor: the flag's code skips vLLM
rollouts (a TODO in `rl_cluster.py`).

## Taking turns, and a copy I never asked for

So I made the two take turns. During the rollout, the trainer's frozen base waits in host memory
and vLLM has the chip; for the update, vLLM's weights go to the host and the base comes back. In a
two-game test the switch worked and took 6.3 s. I thought the memory problem was solved. It wasn't.

The first update crashed. The train step asked XLA for more temporary buffers than the whole chip
holds. I had seen that number before, in a probe of the step on its own: a LoRA train step written the usual Flax NNX way,
`nnx.jit` over the whole module, needed 18.8 GiB of temporaries on top of the 8.8 GiB it already
held (the chart's second bar, 27.6 GiB). The clue was that the temporaries barely changed between
2,048 and 11,776 tokens. Memory that doesn't grow with the sequence isn't activations. `nnx.jit`
returns every variable of the module as an output, so the step wrote the 8.66 GiB frozen base into
fresh buffers, next to the copy it already had.

The quick fix was to donate the module to the jitted step, which lets XLA reuse its buffers instead
of writing new ones. The gradient step at 2,048 tokens went from more temporaries than the chip
holds to 3.25 GiB.

## Three runtimes in an hour, then the host ran out

Around the same time, my runtimes started to disappear. The first one I had been using all morning
was gone by 12:35 UTC. The next lasted about half an hour, and so did the one after it: three
runtimes lost in a little over an hour, each taking the installed environment and any logs I hadn't
copied off with it.

My first guess was that Colab reclaims a runtime whose notebook looks idle while jobs run in the
background. So I kept a cell running the whole time, and copied the logs off every 90 seconds. The
third runtime died anyway, about 25 seconds after the trainer loaded its model, with the cell still
running. The idle guess was wrong. It took 23 requests over almost two hours before Colab gave me a
fourth runtime.

This time I added a guard script that watches host memory and kills the trainer before the
operating system runs out. The next two-game test got through its first rollout and reached the
first switch. The host has 47 GiB, and at that moment it held the model checkpoint kept in shared
memory for fast loading, the parked frozen base, vLLM's weights on their way out, and everything
else the trainer process had allocated. The process grew from 37.0 to 45.6 GB, free memory fell to
142 MiB, and the guard killed it. The runtime survived. That is very likely what took the third
one, which vanished right after the same trainer loaded, with no guard. The first two losses still
look like Colab reclaiming runtimes.

I had a retry planned that freed the checkpoint from shared memory. Instead I stopped moving the
weights.

## Stop moving the weights

The weights were never different, only in a different place. So instead of moving them, I made the
trainer and the rollout engine use the same arrays. The game, the reward and the GRPO settings stay
the recipe's; only the engine that plays the games changes.

Tunix has its own inference engine, `vanilla_v2`, with continuous batching and a paged KV cache,
and its model runner already accepts adapter-only weight updates. Tunix still gave a LoRA actor a
separate copy for that engine, since in general the engine runs on its own devices with its own
sharding. On one chip the actor's arrays are already where the engine needs them, so I changed that
decision to
[share them when the placement matches](https://github.com/bzantium/agentic-rl-v5e/blob/main/patches/tunix/0003-rl_cluster-share-a-LoRA-actor-s-weights-with-a-coloc.patch).
The engine then runs the trainer's own frozen weights with the adapter applied in the forward pass.
Nothing is merged, and nothing moves when a step goes from rollout to update.

Sharing broke my copy fix. Donation hands the base's buffers to XLA, so every step returns a new
base, and the engine would be left holding the old arrays, which no longer exist. So I split the model into the adapter and the base, took the
gradient over the adapter only, and passed the base in as an input that is never returned. The step
then needs 3.25 GiB of temporaries at 2,048 tokens and 4.77 GiB at 11,776, on top of 8.67 GiB of
inputs (13.44 GiB, the chart's third bar). In Tunix this is
[a small change to the PEFT trainer's jitted step](https://github.com/bzantium/agentic-rl-v5e/blob/main/patches/tunix/0002-peft_trainer-jit-LoRA-steps-with-the-frozen-base-as-.patch).

The first full step still didn't run. Tunix's engine failed on its first step on the v5e, inside
the logging of an attention kernel; a small patch fixed that. Then the first update at the recipe's
size ran out of memory again, because Tunix trains on a whole group of 8 games at once. I changed it
to train one game at a time and accumulate the gradients over all 64. With that, the model and the engine with its 5 GiB KV cache took 14.07 GiB, and the whole run, training
and rollout together, peaked at 14.43 GiB: the chart's last bar. I have since filed versions of the
Tunix fixes upstream, as google/tunix
[#3601](https://github.com/google/tunix/pull/3601) to [#3605](https://github.com/google/tunix/pull/3605).

## Ten steps that went nowhere

Everything fit. The first real training run used the recipe script's default learning rate, 3e-6,
on this bf16 setup. Step 0, before any update, won 25% of its games. The first ten steps averaged
21.6%. Nothing was being learned.

The adapter's checkpoints showed why. Between steps 5 and 10, LoRA's A matrices changed by a norm of
0.0016, against a norm of 78.0 for the matrices themselves. They had barely moved. The B matrices,
which start at zero and are still tiny, did move (0.019).

The LoRA library gives the adapter the dtype of the layer it wraps, so a bf16 base gets a bf16
adapter. An Adam step changes each weight by about the learning rate, 3e-6 here. The entries of A
are around 1e-2, where neighboring bf16 values are about 6e-5 apart, so almost every update rounded
back to the old value. The recipe's code keeps its model in fp32 with a comment saying just that:
bf16 would round small Adam updates away. Moving to a bf16 base had quietly dropped it.

The fix keeps an fp32 master copy of the adapter and fp32 Adam moments in the optimizer state. Each
update runs on the fp32 copy and writes its bf16 rounding into the model, so the forward pass and
the shared rollout engine stay in bf16. It added 0.18 GiB of HBM. When I restarted with the fix, I
also raised the learning rate to 3e-5, ten times the script's default, for the first 40 steps and
then let it decay, so the two changes were not tested apart. This time it moved: steps 10-19 won 40.2% of
their games, against 23.0% for steps 0-9.

## 83% in training, 91% on games it never saw

<span class="only-light"><img src="/img/posts/20261209/curve.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/curve-dark.png" alt="Training win rate per step over 100 steps on one v5e chip: the 10-step mean rises from 23% over steps 0-9 to 83% over steps 90-99." loading="lazy"></span>

The 10-step mean win rate rose from 23.0% over steps 0-9 to 83.0% over steps 90-99. The first thing
the model learned was the rules: invalid strikes per game fell by more than four fifths within 20
steps. Games got shorter too, as more of them ended with all eight cells found.

Google's run went further. Its post reports about 95% after 100 steps, with a full fp32 fine-tune
on the v6e-8, from a similar start (its chart begins near 21%, though its text gives the base
model 9.4%; my first ten steps averaged 23%).

A training win rate is measured on the games the model is learning from. So the last check uses
the recipe's evaluation seeds, which training never used: 32 boards, 4 games each, at the training
temperature of 0.7, once with the base model and once with the step-100 adapter. (The game only
has 45 plane layouts, all seen in training, so these are new games, not new plane positions.)

<span class="only-light"><img src="/img/posts/20261209/heldout.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261209/heldout-dark.png" alt="Held-out win rate on 128 games: base model 28.1% [21.1, 36.5], step-100 adapter 91.4% [85.3, 95.1]; the intervals do not overlap." loading="lazy"></span>

The adapter won 117 of 128 games, the base model 36. It also almost stopped making invalid strikes,
and its games were shorter. For one chip and a 23.8M-parameter adapter on a frozen model, that is a
result I am happy with.

## Ten hours, three restarts, and the last compute units

Once compiled, a training step took about five minutes (median 310 s), about ten hours in all. The
100 steps did not run in one go. I stopped and resumed the run twice by plan, at steps 5 and 63.
Then, in step 95, the runtime that had carried the run for about a day disappeared, and the run
moved to a new runtime from its step-90 checkpoint. The held-out test ran on that last runtime. A
few hours later it was gone too, and the subscription's compute units were used up.

## Eight chips are optional

What I would tell myself before starting:

- **When a LoRA step runs out of memory, look for a weight-sized temporary.** If the temporaries
  don't grow with sequence length, the step is copying the model, not storing activations.
- **On a small accelerator, share one set of weights between trainer and rollout engine.** The
  adapter can be applied in the forward pass, so nothing has to move through host memory.
- **Give a low-precision adapter a high-precision optimizer, and check that it moves.** A flat run
  can be an adapter whose updates round to zero.

When I started, a v6e-8 was too expensive and Colab would not give me even one v6e, so I settled
for a v5e. The recipe said eight chips. One chip, a Colab Pro subscription and a few patches got
most of the way there. If the hardware in a tutorial is out of reach, that is where the work starts,
not where it ends.

The code, the Tunix patches and the commands to rerun every number are in
[the repo](https://github.com/bzantium/agentic-rl-v5e#reproduce).

## Further reading

- [Multi-turn agentic RL with Tunix and Gemma 4 on Google TPUs](https://developers.googleblog.com/multi-turn-agentic-reinforcement-learning-with-tunix-and-gemma-4-on-google-tpus/), the recipe this post starts from
- [windmaple/planestrike-gemma4-rl](https://github.com/windmaple/planestrike-gemma4-rl), the recipe's code
- [Tunix documentation](https://tunix.readthedocs.io/)
- [Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
