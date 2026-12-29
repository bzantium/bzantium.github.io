---
title: "A Few Loud Channels: Why Rotation Alone Isn't Enough for 4-bit Gemma 4"
subtitle: "Holding int4 group 128 and MXFP4 fixed on Gemma 4 12B: where the 4-bit loss sits, why, and which fix brings the model closest back, on one TPU v5e"
description: "On Gemma 4 12B, a few loud input channels cause most 4-bit error. Rotation alone barely helps; with GPTQ it keeps the model closest to bf16."
date: 2026-12-19 09:00:00 +0900
image: /img/posts/20261215/cover.png
thumb: /img/posts/20261215/thumb.jpg
image_alt: "A sheet of handmade washi paper on a pale wood table, marked with a regular grid of small ink dots; in two columns every dot has bled into a large ragged blot, while all the other dots stay small. AI-generated photo; ink drawn in code."
tags: [TPU, JAX, Quantization, Gemma]
---
In [the first post](/posts/gemma4-4bit-formats/) I changed the 4-bit format around a fixed model,
Gemma 4 12B-it, and no format closed the gap to bf16. The model was losing quality somewhere
inside, and the format sweep could not say where. So this time I held the format fixed, picking
the two coarse 4-bit formats that hardware and kernels already ship, int4 with groups of 128 and
MXFP4, and went looking for the place the loss lives.

That turns the question around. If the 4-bit grid is not mine to change, which parts of the model
lose the points, and what wins them back without touching the grid? I took it one step at a time, in the
order the answers came: where the loss sits, why it sits there, a fix aimed at that cause against
the generic ones, and then the same fixes with GPTQ underneath.

## Two formats you can't change

int4 group 128 is what GPU int4 kernels and the GPTQ/AWQ checkpoint ecosystem expect. Each block
of 128 weights along the input dimension shares a bf16 scale and a 4-bit zero point, so it costs
4 + (16 + 4)/128 = 4.156 bits per weight (the first post quoted the symmetric version, 4.125).
MXFP4 is the OCP format gpt-oss ships its expert weights in: 32 weights share one power-of-two
scale, 4.25 bits. If you serve on hardware or kernels built for one of them, the format is not
yours to change. What you can change is how the weights get onto it.

The measurement is the first post's ([how it was measured](/posts/gemma4-4bit-formats/#how-quality-was-measured)):
the KL divergence from the bf16 model's next-token distribution on chat windows (settings are
picked on 16 windows and scored on 48 others), and MMLU-Pro on 2,500 questions. KL decides the comparisons here, because MMLU-Pro at 2,500
questions cannot resolve gaps under about 1.5 points, and most of the fixes below differ by about
one. (A difference is "resolved" when its 95% paired bootstrap interval excludes zero.)

Plain round-to-nearest (RTN) costs about six MMLU-Pro points for int4 group 128 and five for
MXFP4 (51.9 and 52.8 against 57.9), at KL 0.181 and 0.165. Every fix below that needs data
calibrates on 128 windows of 2,048 tokens from C4, a web-text corpus with no overlap with MMLU-Pro
and almost none with the chat windows. Everything ran on one Colab TPU v5e-1, with the bf16 weights
on the host streamed to the chip one layer at a time. Throughout, a weight row means the weights
fed by one input channel.

## Where the points go: the key and value projections

My first guess came from per-type sensitivity runs I did alongside the first post: the attention projections
carry more of the loss than their size suggests. To test that as a localization claim, I restored
parts of the RTN model to bf16 and watched the KL. If the loss lives in a few places, restoring
them should buy back several times their share of the bytes; random tensors at the same bytes are
the control. In the chart, each bar is one set of tensors restored to bf16, and its height is the
share of the RTN KL it wins back divided by its share of the bytes, so the dotted 1x line means
"no better than its size". The worst 2% are the tensors with the largest local error; the random
2% bar is the mean of three random picks of the same size.

<span class="only-light"><img src="/img/posts/20261215/p2_restore.png" alt="Restoring the key and value projections to bf16 wins back about six times their share of the bytes for int4 group 128 and four times for MXFP4, the attention output projection about two and a half times, and the query and down projections no more than their size; random tensors of the same size win back less than their share." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_restore-dark.png" alt="Restoring the key and value projections to bf16 wins back about six times their share of the bytes for int4 group 128 and four times for MXFP4, the attention output projection about two and a half times, and the query and down projections no more than their size; random tensors of the same size win back less than their share." loading="lazy"></span>

The clearest place is a tensor type. The key and value projections are only 5.9% of the linear
weights, yet restoring them wins back about six times their byte share for int4 and four times for
MXFP4. The attention output projection (o) wins back about 2.5 times its share. down_proj, a
quarter of the weights, wins back its share and no more.

The worst-2% bar comes from ranking every tensor by local error (quantize one tensor, measure its
own output error), and for int4 it wins back as much per byte as k and v. But the same ranking put
the query projection at the top as a type, and restoring all query projections bought back no more
than their share of the bytes. Local error is a good way to find candidates; the map above comes
from restoring tensors end to end.

## Why there: a few input channels with huge activations

A block of 128 weights shares one scale, set by its largest weight. That alone is fine. The
trouble starts when the input feeding those weights is uneven. In Gemma 4 a handful of input
channels carry much larger activations than the rest: the largest channel's mean magnitude is 44
times the median channel's in the median tensor, and up to 3,473 times in the worst. The rounding
error on the weights that meet those channels gets multiplied by a large number, and it dominates
the layer's output error. The example below shows that arithmetic for one block: on top, the
rounding error of each weight row, about even; below, each row's share of the output error, which
is its rounding error times the activation size of the input channel it meets.

<span class="only-light"><img src="/img/posts/20261215/p2_mechanism.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry by far the largest shares of the output error." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_mechanism-dark.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry by far the largest shares of the output error." loading="lazy"></span>

To check that it is the activations and not the weights, I protected the same number of weights
in two ways on every tensor: the rows that meet the loudest 1% of input channels, or the blocks
with the largest weights. Protecting the loud-channel rows removed over half of the local error in
both formats; protecting the largest weights removed a tenth to a sixth. Large weights are a small part
of the problem; large activations are most of it, and MXFP4 adds the rounding of its power-of-two scale on top. Why
the loss per byte then lands on the key and value projections rather than on down_proj, whose
inputs are the most uneven, I did not pin down.

## A fix aimed at the loud channels

That diagnosis suggests a direct fix: store the weight rows that meet the loudest input channels
exactly, in bf16, and quantize the rest of the block without them, so their rounding error is no longer
multiplied by the loud activations. It costs bits (a kept weight takes 16 bits instead of 4), so I ran it
at three sizes, the top 0.5%, 1% and 2% of input channels per tensor. It differs from AWQ, which
also looks at activation sizes, in what it does with them: AWQ multiplies each weight row by a
searched power of its channel's activation size before rounding and divides it back out after, so
the outlier rows are still rounded on the 4-bit grid.

Before running it I wrote down the order I expected: the targeted fix, then Hadamard rotation,
then AWQ, then keeping whole tensors in bf16. The rotation (a block Hadamard matrix applied to the
weights along the input dimension, in blocks of 256 to 1,024 channels, and its transpose to the
activations at run time) is the generic answer to outliers, established by [QuIP](https://arxiv.org/abs/2307.13304),
[QuaRot](https://arxiv.org/abs/2404.00456) and [SpinQuant](https://arxiv.org/abs/2405.16406): it
mixes every channel in a block with every other, so no single one stands out. Each fix got the
same number of settings to tune, picked on the 16 pick windows.

| fix, RTN underneath | int4 group 128 | MXFP4 |
|---|---:|---:|
| RTN alone | 0.181 | 0.165 |
| keep the most sensitive whole tensors in bf16, same bits (interpolated between sizes) | 0.175 | 0.163 |
| Hadamard rotation (MXFP4: attention inputs only, its best setting) | 0.171 | 0.226 |
| AWQ | 0.098 | 0.126 |
| exact rows, top 0.5% of channels (+0.06 bits) | **0.077** | **0.110** |

The table uses the smallest size, the one closest to equal bits. Under RTN the targeted fix beats
AWQ and rotation in both formats with resolved paired differences, and it beats keeping whole
tensors in bf16 at the same bits by a wide margin. The rotation, the one I had predicted second, helps int4
only a sliver and makes MXFP4 worse, even in its best setting on the pick windows.
On MMLU-Pro, AWQ scores highest of the rows I ran there, within noise of the exact-rows fix at 1%.

## With GPTQ underneath, the order changes

The table leaves out the baseline most people actually use. GPTQ quantizes a tensor one input row
at a time and, after each row, adjusts the rows not yet quantized to cancel the error it just made,
using the inverse of the inputs' second-moment matrix (the Hessian H = 2XᵀX/n). On this model it
halves int4's RTN error by itself: KL 0.087 for int4 group 128 and 0.101 for MXFP4, MMLU-Pro 55.2
and 54.6.

Two TPU walls stood in the way of these GPTQ rows. GPTQ on a 12B model did not fit this machine until the large
factorizations moved to the host CPU and the store was packed to 4 bits. And the first GPTQ plus
rotation run came out NaN: a TPU runs float32 matmuls as bf16 passes by default, which left the
rotated Hessian indefinite, so every GPTQ and AWQ row here was rerun with the quantization
math at full precision (`precision=HIGHEST`).

Then the obvious question: do the fixes stack with GPTQ? The targeted fix stacks (GPTQ plus exact
rows for the top 1%, the middle size, chosen as the stack before the runs; it costs a little more
than the format's bits). So does the rotation: rotate the weights, rotate the Hessian to match
(RᵀHR), and run GPTQ in the rotated basis. That pairing is not mine. QuIP introduced rotation
before GPTQ-style rounding, QuaRot made it a Hadamard rotation, and for MXFP4,
[MR-GPTQ](https://arxiv.org/abs/2509.23202) pairs GPTQ with block-wise Hadamard transforms. What I
wanted to know was whether it beats a fix aimed at the measured cause, in both formats, on this
model.

Here are the stacked rows. The int4 table also has Google's QAT checkpoint of this model,
built for int4 at block 32 and re-quantized here to int4 group 128 with RTN (as stored it
already sits at KL 0.027 from the base model, and that drift is part of its row):

| int4 group 128 (4.156 bits) | KL | MMLU-Pro |
|---|---:|---:|
| RTN | 0.181 | 51.92 |
| GPTQ | 0.087 | 55.16 |
| AWQ | 0.098 | 56.72 |
| Google's QAT checkpoint, re-quantized | 0.074 | 55.08 |
| GPTQ + exact rows, top 1% (4.27 bits) | 0.055 | 55.52 |
| GPTQ + Hadamard rotation | **0.046** | 56.40 |

| MXFP4 (4.25 bits) | KL | MMLU-Pro |
|---|---:|---:|
| RTN | 0.165 | 52.84 |
| GPTQ | 0.101 | 54.60 |
| AWQ | 0.126 | 54.24 |
| GPTQ + exact rows, top 1% (4.37 bits) | 0.083 | 55.56 |
| GPTQ + Hadamard rotation | **0.074** | 54.76 |

With GPTQ underneath, the rotation keeps the model closest to bf16 in both formats, at fewer bits
than the targeted fix (0.009 KL closer in each, a resolved difference). For int4 it roughly halves
GPTQ's KL and comes closer than Google's QAT checkpoint re-quantized to the same bits (at its own
block-32 grid the checkpoint does better still). I had fixed how this comparison would be decided
before the MXFP4 run (by the sign of the KL gap between the rotation and the best targeted row,
with its paired interval), and I expected the opposite there, since rotation alone had made MXFP4 worse.

MMLU-Pro tells a different story, and it deserves equal weight: every GPTQ row beats RTN, but among the 4-bit
fixes the scores are within noise of each other. The rotation's gain over GPTQ is not resolved,
the MXFP4 targeted stack sits a little above the rotation without a resolved lead, and among these rows the only
resolved lead is AWQ's over plain GPTQ and over the re-quantized QAT checkpoint. So what the
rotation buys is a model closer to the original, not a measurably better score.

## Why GPTQ changes what the rotation does

Picture one block of weights fed by a few loud channels. GPTQ rounds the block one row at a time
and pushes each row's rounding error onto the rows not yet rounded, so the errors cancel in the
output. With a few loud channels, almost all of the output error comes from the few rows that meet
them. GPTQ can only cancel an error through rows whose inputs move together with the row that
made it, and the quiet channels barely move with a loud one, so most of that error stays. Rotation mixes every channel in the block
with every other, so each loud channel is spread over many rows, and GPTQ can absorb its error
across all of them. Rotation alone does none of that cancelling; it only changes which weights get
rounded, which for int4 is a small net gain and for MXFP4 a loss.

I checked that picture per tensor, on a quarter of the layers: with GPTQ, the rotation lowers the
local error on almost every tensor, and the gain grows with how uneven the tensor's inputs are. In
the chart, each dot is one tensor. Across is how uneven its inputs are (the largest channel's mean
magnitude over the median channel's); up is GPTQ's local error divided by the error of GPTQ with
the rotation, so a dot above the dotted 1x line is a tensor the rotation helped. The rank
correlation between the two is 0.71 for int4 and 0.67 for MXFP4.

<span class="only-light"><img src="/img/posts/20261215/p2_rotation.png" alt="With GPTQ underneath, the rotation lowers the local error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the more uneven a tensor's input channels, the larger the gain (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_rotation-dark.png" alt="With GPTQ underneath, the rotation lowers the local error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the more uneven a tensor's input channels, the larger the gain (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span>

Without GPTQ the rotation's effect does not grow with the outliers (for MXFP4 it shrinks). This is a reading of local
errors, not a trace through the model, but it agrees with the end-to-end rows.
([BRQ](https://arxiv.org/abs/2511.04214) pairs block-wise rotation with GPTQ to rescue MXFP4, in
a setting that also quantizes activations, which this post does not.)

## What this says about 4-bit quantization

The diagnosis did not pick the fix that ended up closest to the original model; it explained it.
Aimed straight at the loud channels, the targeted fix beats every generic one as long as the
weights are rounded independently. Once GPTQ cancels rounding error across rows, the generic
rotation comes out closest on KL, which fits the picture of it turning a few loud channels into
many quiet ones that GPTQ can work with. The localization result did not become a fix of its own:
the fixes that worked act on every tensor's loud channels, and why the loss per byte gathers in the
key and value projections stays open.

On this model, the chain has four implications for how 4-bit weight quantization is evaluated:

- **The loss is set by the activations, not the weights.** Protecting the rows that meet the
  loudest 1% of input channels removed over half of the local error; protecting the largest weights
  removed a tenth to a sixth. A weight-only format is chosen for how it fits the weights, but what
  it loses on this model is set by the inputs those weights meet. That is why every fix that uses
  activation statistics (GPTQ, AWQ, exact rows) cut int4's RTN KL roughly in half and MXFP4's by
  a quarter to two fifths, while keeping whole tensors in bf16 at the same bits barely moved either. Under round-to-nearest, keeping just the top 0.5%
  of those rows exact (0.06 bits) came closer to bf16 than AWQ or rotation.
- **Rotation's value depends on the rounding underneath.** Alone it barely helps int4 and hurts MXFP4; with GPTQ it comes
  closest to bf16 in both formats, at no stored bits. An evaluation of rotation with round-to-nearest,
  or of GPTQ without rotation, can rank them the wrong way round.
- **Closeness to the original and task score are different targets.** On KL the rotation leads,
  by resolved margins; on MMLU-Pro the fixes are mostly within noise of each other,
  and the only resolved leads are AWQ's, on int4. A 2,500-question benchmark could not pick a
  winner among these 4-bit methods, so a claim of "best" needs to say which target it means.
- **Second-moment methods are sensitive to matmul precision.** A TPU runs float32 matmuls as bf16
  passes by default, enough to turn the rotated Hessian indefinite and a whole GPTQ run into NaN;
  GPTQ-style methods on TPU need their math at full precision.

Rotation plus GPTQ is known; what this post adds is the chain on one model, on one TPU v5e in
JAX: where Gemma 4 12B loses its 4-bit points, why, and why the rotation needs GPTQ to pay off.

Rotation plus GPTQ keeps every weight in 4 bits, but it is not free at serving time: the
rotation's transpose has to be applied to the activations at every decode step, and the first post
found int4 group 128 only a little faster than bf16 as XLA compiles it. What a hand-written kernel
wins back, and what the online rotation costs on top, is the question of [the next post](/posts/gemma4-int4-decode-kernel/).

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#part-2-outliers-gptq-and-rotation).

## Further reading

- [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323)
- [AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration](https://arxiv.org/abs/2306.00978)
- [QuIP: 2-Bit Quantization of Large Language Models With Guarantees](https://arxiv.org/abs/2307.13304)
- [QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs](https://arxiv.org/abs/2404.00456)
- [Bridging the Gap Between Promise and Performance for Microscaling FP4 Quantization](https://arxiv.org/abs/2509.23202) (MR-GPTQ)
