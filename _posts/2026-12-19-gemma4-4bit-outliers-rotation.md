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

It lives in a few input channels whose activations are far larger than the rest. That pointed to
a direct fix, keep the weights that meet those channels exact, and under plain rounding it beat
the generic fixes. The textbook answer to outliers, a Hadamard rotation that spreads them out, did
surprisingly little on its own: a sliver better for int4, worse for MXFP4. Then I put GPTQ
underneath, and the same rotation became the fix that keeps the model's predictions closest to the
original in both formats, though on a benchmark the 4-bit fixes mostly land within noise of each other.
The cause I had found is what explains that turn.

> **TL;DR: where Gemma 4 12B loses its 4-bit points, and what brings it closest back**
> - **The cause:** a few input channels carry activations tens to thousands of times the median,
>   and rounding error on the weights that meet them dominates each layer's error.
> - **Without GPTQ, aim at the cause.** Keeping the weight rows of the loudest 0.5% of input
>   channels exact beats AWQ and rotation.
> - **With GPTQ, rotate first.** Rotation plus GPTQ keeps the model closest to bf16 in both formats,
>   roughly halving int4's KL against GPTQ alone. On MMLU-Pro the 4-bit fixes are mostly within noise of
>   each other (AWQ is slightly ahead on int4).
> - **Why:** rotation spreads each loud channel over many rows, and only GPTQ can then absorb the
>   error in those rows.

## Two formats you can't change, six and five points lost

int4 group 128 is what GPU int4 kernels and the GPTQ/AWQ checkpoint ecosystem expect. Each block
of 128 weights along the input dimension shares a bf16 scale and a 4-bit zero point, so it costs
4 + (16 + 4)/128 = 4.156 bits per weight (the first post quoted the symmetric version, 4.125).
MXFP4 is the OCP format gpt-oss ships its expert weights in: 32 weights share one power-of-two
scale, 4.25 bits. If you serve on hardware or kernels built for one of them, the format is not
yours to change. What you can change is how the weights get onto it.

The measurement is the first post's ([how it was measured](/posts/gemma4-4bit-formats/#measuring-a-model-that-doesnt-fit)):
the KL divergence from the bf16 model's next-token distribution on chat windows (settings are
picked on 16 windows and scored on 48 others), and MMLU-Pro on 2,500 questions. KL decides the comparisons here, because MMLU-Pro at 2,500
questions cannot resolve gaps under about 1.5 points, and most of the fixes below differ by about
one. (A difference is "resolved" when its 95% paired bootstrap interval excludes zero.) Plain round-to-nearest (RTN) costs about six MMLU-Pro points for int4 group 128 and five for
MXFP4 (51.9 and 52.8 against 57.9), at KL 0.181 and 0.165. Every fix
below that needs data calibrates on 128 windows of 2,048 tokens from C4, a web-text corpus that
shares one 13-gram with the chat windows and none with MMLU-Pro. Everything ran on one Colab TPU
v5e-1 (15.75 GiB of HBM, 47 GB of host memory), with the bf16 weights on the host streamed to the chip
one layer at a time.

## Where the points go: the key and value projections

My first guess came from per-type sensitivity runs I did alongside the first post: the attention projections
carry more of the loss than their size suggests. To test that as a localization claim, I restored
parts of the RTN model to bf16 and watched the KL. If the loss lives in a few places, restoring
them should buy back several times their share of the bytes; random tensors at the same bytes are
the control.

<span class="only-light"><img src="/img/posts/20261215/p2_restore.png" alt="Recovery of the RTN KL per unit of bytes restored to bf16. All key and value projections: 6.2x (int4 group 128) and 4.3x (MXFP4); all o: 2.7x and 2.4x; all q and all down about 1x or less; the worst 2% of tensors by local error 6.2x and 3.1x; random 2% picks 0.5x and 0.8x (mean of 3 seeds)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_restore-dark.png" alt="Recovery of the RTN KL per unit of bytes restored to bf16. All key and value projections: 6.2x (int4 group 128) and 4.3x (MXFP4); all o: 2.7x and 2.4x; all q and all down about 1x or less; the worst 2% of tensors by local error 6.2x and 3.1x; random 2% picks 0.5x and 0.8x (mean of 3 seeds)." loading="lazy"></span>

The clearest place is a tensor type. Restoring every key and value projection (5.9% of the
linear weights) recovers 37% of the int4 KL and 25% of MXFP4's, about six and four times their
byte share. The attention output projection (o) recovers about 2.5 times its share. down_proj, a
quarter of the weights, recovers its share and no more.

One detour is worth keeping. I had first ranked the tensors by local error (quantize one tensor,
measure its own output error), and by that measure the query projection looked like the biggest
culprit. Restoring it end to end bought back no more than its share of the bytes. Local error is a good way to find
candidates, but the map above comes from restoring tensors end to end.

## Why there: a few input channels with huge activations

A block of 128 weights shares one scale, set by its largest weight. That alone is fine. The
trouble starts when the input feeding those weights is uneven. In Gemma 4 a handful of input
channels carry much larger activations than the rest: in the median tensor the largest channel's
mean magnitude is 44 times the median channel's, and in the worst tensors 884 to 3,473 times. The
rounding error on the weights that meet those channels gets multiplied by a large number, and it
dominates the layer's output error.

<span class="only-light"><img src="/img/posts/20261215/p2_mechanism.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry by far the largest shares of the output error." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_mechanism-dark.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry by far the largest shares of the output error." loading="lazy"></span>

To check that it is the activations and not the weights, I protected the same number of weights
in two ways on every tensor: the rows that meet the loudest 1% of input channels, or the blocks
with the largest weights. Protecting the loud-channel rows removed over half of the local error in
both formats; protecting the largest weights removed a tenth to a sixth. Large weights are not the
problem; large activations are, and MXFP4 adds the rounding of its power-of-two scale on top. Why
the loss per byte then lands on the key and value projections rather than on down_proj, whose
inputs are the most uneven, I did not pin down.

## Aim at the channels, and it beats the generic fixes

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
same budget of knobs, picked on the 16 pick windows.

| fix, RTN underneath | int4 group 128 | MXFP4 |
|---|---:|---:|
| RTN alone | 0.181 | 0.165 |
| keep the most sensitive whole tensors in bf16, same bits (interpolated) | 0.175 | 0.163 |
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
rows for the top 1%, the middle size, which costs a little more than the format's bits). So does the rotation: rotate the weights, rotate the Hessian to match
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
before the MXFP4 run, and I expected the opposite there, since rotation alone had made MXFP4 worse.

MMLU-Pro tells the other half with equal weight: every GPTQ row beats RTN, but among the 4-bit
fixes the scores are within noise of each other. The rotation's gain over GPTQ is not resolved,
the MXFP4 targeted stack sits a little above the rotation without a resolved lead, and among these rows the only
resolved lead is AWQ's over plain GPTQ and over the re-quantized QAT checkpoint. So what the
rotation buys is a model closer to the original, not a measurably better score.

## Why GPTQ changes what the rotation does

Picture one block of weights fed by a few loud channels. GPTQ rounds the block one row at a time
and pushes each row's rounding error onto the rows not yet rounded, so the errors cancel in the
output. With a few loud channels, almost all of the output error comes from the few rows that meet
them, and there is little room left to cancel it there. Rotation mixes every channel in the block
with every other, so each loud channel is spread over many rows, and GPTQ can absorb its error
across all of them. Rotation alone does none of that cancelling; it only changes which weights get
rounded, which for int4 is a small net gain and for MXFP4 a loss.

I checked that picture per tensor, on a quarter of the layers: with GPTQ, the rotation lowers the
local error on almost every tensor, and the gain grows with how uneven the tensor's inputs are.

<span class="only-light"><img src="/img/posts/20261215/p2_rotation.png" alt="For each of 72 tensors per format (12 of 48 layers), GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: the rotation lowers the error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the gain grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261215/p2_rotation-dark.png" alt="For each of 72 tensors per format (12 of 48 layers), GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: the rotation lowers the error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the gain grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span>

Without GPTQ the rotation's effect does not grow with the outliers (for MXFP4 it shrinks). This is a reading of local
errors, not a trace through the model, but it agrees with the end-to-end rows.
([BRQ](https://arxiv.org/abs/2511.04214) pairs block-wise rotation with GPTQ to rescue MXFP4, in
a setting that also quantizes activations, which this post does not.)

## What the diagnosis bought

The diagnosis did not pick the fix that ended up closest to the original model; it explained it.
Aimed straight at the loud channels, the targeted fix beats every generic one as long as the
weights are rounded independently. Once GPTQ cancels rounding error across rows, the generic
rotation comes out closest on KL, because it turns a few loud channels into many quiet ones.

- **If you quantize Gemma 4 with GPTQ and want the model closest to the original, rotate first.**
  It costs no stored bits and roughly halves int4's KL. On MMLU-Pro it is within noise of the other
  fixes, and AWQ scores slightly higher on int4. Without GPTQ it barely helps int4 and hurts MXFP4.
- **If you can't run GPTQ, keep the outlier rows exact.** The top 0.5% of input channels per
  tensor costs 0.06 bits and comes closer to bf16 than AWQ or rotation.
- **On a TPU, run GPTQ's math at full precision.** The default float32 matmul runs as bf16 passes,
  enough to turn the rotated Hessian indefinite and the whole run into NaN.

Rotation plus GPTQ is known; what this post adds is the chain on one model, on one TPU v5e in
JAX: where Gemma 4 12B loses its 4-bit points, why, and why the rotation needs GPTQ to pay off.

Rotation plus GPTQ keeps every weight in 4 bits, but it is not free at serving time: the
rotation's transpose has to be applied to the activations at every decode step, and the first post
found int4 group 128 only a little faster than bf16 as XLA compiles it. What a hand-written kernel
wins back, and what the online rotation costs on top, is the next post's question.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#part-2-outliers-gptq-and-rotation).

## Further reading

- [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323)
- [AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration](https://arxiv.org/abs/2306.00978)
- [QuIP: 2-Bit Quantization of Large Language Models With Guarantees](https://arxiv.org/abs/2307.13304)
- [QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs](https://arxiv.org/abs/2404.00456)
- [Bridging the Gap Between Promise and Performance for Microscaling FP4 Quantization](https://arxiv.org/abs/2509.23202) (MR-GPTQ)
