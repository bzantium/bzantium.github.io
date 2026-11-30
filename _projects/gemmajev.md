---
title: GemmaJev
slug: gemmajev
description: Jev-style game agents built on Gemma 3 270M, trained with Tunix and run on a Mac with MLX.
related:
  - { label: "Building a Jev-style Model with Gemma and Tunix", url: "https://github.com/bzantium/gemmajev#talk", note: "DevFest Surabaya 2026" }
  - { label: "gemma-3-270m-jev on Hugging Face", url: "https://huggingface.co/bzantium/gemma-3-270m-jev", note: "Transformers" }
  - { label: "gemma-3-270m-jev-mlx on Hugging Face", url: "https://huggingface.co/bzantium/gemma-3-270m-jev-mlx", note: "MLX" }
---

GemmaJev gives an agent fast judgment with a small model. The idea comes from Jev, TypeSafe's System One model: instead of generating text, the model scores the few answers it is offered and returns a probability for each. GemmaJev builds that interface on Gemma 3 270M and plays two games from [NanoJev](https://github.com/TianyuCodings/NanoJev), Doom and a maze. It is the companion code for my DevFest Surabaya 2026 talk. It uses supervised training, not TypeSafe's method, and does not reproduce Jev's architecture.

## The interface

You send a state, a question and the possible answers. The model never writes an answer; it only scores the ones you give it, so it cannot invent an action.

| Task | Questions per state | Answers |
| --- | ---: | --- |
| Maze movement | 1 | north, east, south, west |
| Maze open or blocked | 4, one per neighboring cell | true, false |
| Doom | 1 | left, noop, right, shoot |

Answers come back typed, as a choice or a yes/no probability, with field names supplied by Python rather than the model.

## How it works

- **One sequence per candidate.** Each answer gets its own input: the state, the question and that one answer, in Gemma's chat template. A single linear head on Gemma's last real token gives one score per candidate, and softmax turns the scores into probabilities. Padding candidates are masked, and inputs over 512 tokens are rejected rather than cut.
- **Training with Tunix.** A custom candidate loss plugs into Tunix's supervised trainer. Every run checks for finite losses, hashes its inputs, and restores the saved checkpoint to confirm identical scores.
- **Data.** Three kinds of questions: 1,322 maze movement questions labeled by an offline teacher that sees the whole map (441 from the three demo maps, 881 from 20 generated maps), 13,516 open-or-blocked questions from generated mazes, and 2,174 Doom actions from public expert play. The teacher's map is never part of the model's input.
- **The model judges, the code remembers.** In the maze, Gemma picks the direction at each junction while ordinary code keeps the map, rules out walls and backtracks.

## Results

| Validation | Before training | After training |
| --- | ---: | ---: |
| Maze direction, 196 questions | 23.0% | 70.4% |
| Doom action, 201 questions | 39.3% | 90.0% |

Before training, the model gives the same answer to every question: east in the maze, right in Doom. After training:

- **Three mazes.** The agent reaches the exit in three 50×50 mazes in 226, 131 and 200 attempts (every move it tries, counting any into walls) with no wall hits, against 756, 729 and 1,856 for an earlier checkpoint under the same controller. These three maps are part of the training data.
- **New maps.** On four maps held out from training, total attempts fell from 4,866 to 3,218, but two routes got shorter and two got longer.
- **Doom.** On a fixed case, the agent hits the target with one shot in 13 decisions and 49 game ticks.

## Running it

- **On a Mac with MLX.** One movement question takes about 35 ms on an M2 Max. The MLX export matches all 40 reference decisions, with a maximum probability difference of 0.0000068.
- **With Transformers on CPU or GPU.** The Hugging Face export also matches all 40 decisions.
- **Served with vLLM.** A vLLM pooling server keeps the trained scoring head; on an NVIDIA B300 it matches all 40 reference decisions.
- **Recorded demos.** The repository's recordings play in a browser with no model or GPU.

The code is Apache 2.0; the weights follow the Gemma terms.
