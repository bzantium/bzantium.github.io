---
title: "A Few Loud Channels: Why Rotation Alone Isn't Enough for 4-bit Gemma 4"
subtitle: "Holding int4 group 128 and MXFP4 fixed on Gemma 4 12B: where the 4-bit loss sits, why, and which fix wins it back, measured on one TPU v5e"
description: "On Gemma 4 12B, a few loud input channels cause most 4-bit error. Rotation alone barely helps; rotation plus GPTQ wins in int4 and MXFP4."
date: 2026-12-19 15:00:00 +0900
image: /img/posts/20261219/cover.png
image_alt: "Two rows of the same studio meter bridge: above, two of sixteen meters peak into the red while the rest sit low; below, all sixteen sit at the same level. AI-generated photo; meter lights drawn in code."
tags: [TPU, JAX, Quantization, Gemma]
---
In [the first post](/posts/gemma4-4bit-formats/) I changed the 4-bit format around a fixed model,
Gemma 4 12B-it, and measured how far each format pulls the model's predictions away from bf16 (the KL divergence
between their next-token distributions). No format closed the gap. Even the recipe shaped for a TPU v5e, int4 at block 32 with an FP8 scale,
landed at the same KL as MXFP4. That left me with a question the format sweep could not answer:
the model loses those points somewhere inside, so where, and would a fix aimed at that place win
them back?

This post holds the format fixed. I take the two coarse 4-bit formats that hardware and kernels
already ship, int4 with one scale per 128 weights (group 128, the layout GPTQ and AWQ checkpoints
use) and MXFP4 (one power-of-two scale per 32 weights), and leave them alone. On Gemma 4 12B-it,
plain round-to-nearest (RTN) into either format costs about six and five points on MMLU-Pro: 51.9
and 52.8 against 57.9 for bf16. I trace where those points go, find why, and test whether a fix
aimed at the cause beats the generic ones at the same bits. It does, and the generic rotation that
is supposed to tame outliers barely helps on its own. Then GPTQ enters, and the same rotation wins
in both formats; the cause I found is what explains it.

> **TL;DR: where Gemma 4 12B loses its 4-bit points, and what wins them back**
> - **The cause:** a few input channels carry activations tens to thousands of times larger than
>   the median channel, and rounding error on the weights that meet them dominates each layer's
>   output error. Protecting the top 1% of channels removes 56% of it for int4 group 128 and 53%
>   for MXFP4. Per byte, the key and value projections carry the most loss.
> - **Under RTN, aim at the cause.** Keeping the weight rows of the top 0.5% of input channels
>   exact (+0.06 bits) beats AWQ, Hadamard rotation and keeping whole tensors in bf16, in both
>   formats.
> - **With GPTQ, rotate.** A block Hadamard rotation plus GPTQ has the lowest KL at the format's own
>   bits in both formats: KL 0.046 for int4 group 128 (GPTQ alone 0.087) and 0.074 for MXFP4 (0.101),
>   better than GPTQ plus the targeted fix, which also costs more bits. MMLU-Pro 56.4 and 54.8
>   against 57.9 for bf16, where the 4-bit fixes are mostly within noise of each other (AWQ scores
>   slightly higher on int4, GPTQ plus the targeted fix on MXFP4).
> - **Why:** rotation alone barely helps int4 and hurts MXFP4; it helps GPTQ most on exactly the tensors
>   with the loudest channels, because it spreads them so GPTQ's error compensation can work.

## Two formats you can't change, six and five points lost

int4 group 128 is what GPU int4 kernels and the GPTQ/AWQ checkpoint ecosystem expect. Each block
of 128 weights along the input dimension shares a bf16 scale and a 4-bit zero point, so it costs
4 + (16 + 4)/128 = 4.156 bits per weight (the first post quoted the symmetric version, 4.125).
MXFP4 is the OCP format gpt-oss ships its expert weights in: 32 weights share one power-of-two
scale, 4.25 bits. If you serve on hardware or kernels built for one of them, the format is not
yours to change. What you can change is how the weights get onto it.

The measurement is the first post's ([how it was measured](/posts/gemma4-4bit-formats/#measuring-a-model-that-doesnt-fit)):
the KL divergence from the bf16 model's next-token distribution on chat windows (settings are
picked on 16 windows and scored on 48 others), and MMLU-Pro on 2,500 questions, where a difference under about
1.5 points is not resolved. RTN gives KL 0.181 for int4 group 128 and 0.165 for MXFP4. Every fix
below that needs data calibrates on 128 windows of 2,048 tokens from C4, a web-text corpus that
shares one 13-gram with the chat windows and none with MMLU-Pro. Everything ran on one Colab TPU
v5e-1 (16 GB of HBM, 47 GB of host memory), with the bf16 weights on the host streamed to the chip
one layer at a time.

## Where the points go: the key and value projections

My first guess came from the first post's per-type sensitivity rows: the attention projections
carry more of the loss than their size suggests. To test that as a localization claim, I restored
parts of the RTN model to bf16 and watched the KL. If the loss lives in a few places, restoring
them should buy back several times their share of the bytes; random tensors at the same bytes are
the control.

<span class="only-light"><img src="/img/posts/20261219/p2_restore.png" alt="Recovery of the RTN KL per unit of bytes restored to bf16. All key and value projections: 6.2x (int4 group 128) and 4.3x (MXFP4); all o: 2.7x and 2.4x; all q and all down about 1x or less; the worst 2% of tensors by local error 6.2x and 3.1x; random 2% picks about 1x." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261219/p2_restore-dark.png" alt="Recovery of the RTN KL per unit of bytes restored to bf16. All key and value projections: 6.2x (int4 group 128) and 4.3x (MXFP4); all o: 2.7x and 2.4x; all q and all down about 1x or less; the worst 2% of tensors by local error 6.2x and 3.1x; random 2% picks about 1x." loading="lazy"></span>

The clearest place is a tensor type. Restoring every key and value projection (5.9% of the
linear weights) recovers 37% of the int4 KL and 25% of MXFP4's, about six and four times their
byte share. The attention output projection (o) recovers about 2.5 times its share. down_proj, a
quarter of the weights, recovers its share and no more.

The query projection is the warning. I had first ranked the 288 linear tensors by local error
(quantize only that tensor and measure its output error on calibration inputs), and by that
measure q carries 36% of the int4 error from 8% of the weights. Restoring all of q end to end buys
back under 5% of the KL, no more than its size. Local error still picks well enough to beat
chance (the worst 2% of tensors recover 6.2 times their share for int4, 3.1 for MXFP4, against
about 1 for random picks), but the map above comes from the end-to-end rows, not from local error.

## Why there: a few input channels with huge activations

A block of 128 weights shares one scale, set by its largest weight. That alone is fine. The
trouble starts when the input feeding those weights is uneven. In Gemma 4 a handful of input
channels carry much larger activations than the rest: in the median tensor the largest channel's
mean magnitude is 44 times the median channel's, and in the worst tensors 884 to 3,473 times. The
rounding error on the weights that meet those channels gets multiplied by a large number, and it
dominates the layer's output error.

<span class="only-light"><img src="/img/posts/20261219/p2_mechanism.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry most of the output error." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261219/p2_mechanism-dark.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the two channels with large activations carry most of the output error." loading="lazy"></span>

I tested three causes on every tensor, on cached calibration inputs, protecting the
same number of weights each time: (a) keep the weight rows of the top 1% of input channels by
activation size exact, (b) keep the same number of weights exact in the blocks with the largest
weights, (c) for MXFP4, replace the power-of-two scale with an exact one. For int4, (a) removes 56%
of the summed local error and (b) 11%; (a) wins on 287 of 288 tensors. For MXFP4, (a) removes 53%,
(c) 41% and (b) 15%. Large weights are not the problem. Large activations are, and MXFP4 adds its
scale rounding on top. Why the loss per byte then lands on the key and value projections rather
than on down_proj, whose inputs are the most uneven, I did not pin down.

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
| keep whole tensors in bf16, at the same bits | 0.175 | 0.163 |
| Hadamard rotation | 0.171 | 0.226 |
| AWQ | 0.098 | 0.126 |
| exact rows, top 0.5% of channels (+0.06 bits) | **0.077** | **0.110** |

The table uses the smallest size, the one closest to equal bits. Under RTN the targeted fix beats
AWQ and rotation in both formats with resolved paired differences, and it beats keeping whole
tensors in bf16 at the same bits by a wide margin. The rotation helps int4 a little (0.010 KL) and
makes MXFP4 worse, even in its best setting on the pick windows (all inputs rotated for int4; for
MXFP4, only the query, key and value inputs). My prediction had rotation second; it came last for MXFP4 and third for int4.
Of the rows with an MMLU-Pro run, AWQ scores highest (56.7 for int4 group 128 and 54.2 for MXFP4,
against 51.9 and 52.8 under RTN), within noise of the 1% exact-rows rows (55.9 and 53.9).

## GPTQ turns the contest around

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
rows for the top 1%, the middle size). So does the rotation: rotate the weights, rotate the Hessian to match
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

With GPTQ underneath, the rotation wins in both formats, at fewer bits than the targeted fix:
0.009 KL better for int4 (95% interval 0.006 to 0.013) and 0.009 for MXFP4 (0.005 to 0.012). For
int4 it halves GPTQ's KL and beats the QAT checkpoint re-quantized to the same bits (at its own
block-32 grid, 4.5 bits, the checkpoint scores 0.039). I fixed how this comparison would be decided (best targeted row on the
pick windows, then the paired difference on the score windows) before the MXFP4 run, and I expected the opposite for MXFP4, since rotation under RTN had made it so much
worse.

MMLU-Pro is coarser. Every GPTQ row beats RTN, and GPTQ plus rotation is 1.5 points under bf16
for int4 group 128. Among the 4-bit fixes, though, most differences are within noise: the
rotation's gain over GPTQ (1.2 points for int4, 0.2 for MXFP4) is not resolved, nor is the
MXFP4 targeted stack's 0.8-point lead over the rotation, and the only resolved lead is AWQ's, over plain GPTQ and over the re-quantized QAT checkpoint. So the
recommendation below rests on KL.

## Why the rotation works best with GPTQ

A fix that helps little (int4) or harms (MXFP4) under RTN, and the lowest-KL row under GPTQ, needs an
explanation, and "outliers" alone is not one. So I measured it per tensor: on 12 of the 48 layers
(72 tensors per format), the local output error of RTN and GPTQ, each with and without the
rotation, next to how uneven each tensor's input channels are (the largest channel's magnitude
over the median's).

<span class="only-light"><img src="/img/posts/20261219/p2_rotation.png" alt="For each of 72 tensors per format, GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: almost every point is above 1x, and the ratio grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261219/p2_rotation-dark.png" alt="For each of 72 tensors per format, GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: almost every point is above 1x, and the ratio grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span>

Rotation alone raises the summed rounding error, by about a quarter for int4 (all of it on the
query and key projections; it lowers the error on the other types) and more than double for MXFP4, and its effect does not follow the outliers (for MXFP4 it hurts most where they are
loudest). With GPTQ, the rotation lowers the error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the
gain grows with how uneven the inputs are (rank correlation 0.71 and 0.67). Summed over
tensors, the largest drop is on down_proj, whose inputs are the most uneven: about fourfold for
int4. ([BRQ](https://arxiv.org/abs/2511.04214) reports block-wise rotation rescuing MXFP4 on its
own, in a setting that also quantizes activations, which this post does not.)

My reading of these numbers: GPTQ cancels each row's rounding error through the Hessian, and with
a few loud channels the Hessian is dominated by them, so the error that matters most sits in rows
GPTQ has little room to compensate. Rotation spreads each loud channel across its whole block,
and GPTQ can then absorb the error in many rows instead of a few. Rotation on its own only changes
which weights get rounded: for int4 it rounds q and k worse and the rest better, a small net gain
end to end, and for MXFP4's coarse grid it rounds them worse. This is an inference
from local errors on a quarter of the layers; it agrees with the end-to-end rows for GPTQ and for
MXFP4, while for int4 under RTN the summed local error rises and the KL falls slightly. I did not
trace it through the model.

## What the diagnosis bought

The diagnosis did not pick the winning fix; it explained it. Aimed straight at the loud channels,
the fix beats every generic one on KL as long as the weights are rounded independently. Once GPTQ
compensates rounding error across rows, the generic rotation wins in both formats. My reading, from local errors, is that it turns a few
loud channels into many quiet ones that GPTQ can work with; the per-tensor gain follows the
outliers.

- **If you quantize Gemma 4 with GPTQ into int4 group 128 or MXFP4, rotate first.** It costs no
  stored bits and halves int4's KL (its MMLU-Pro gain is within noise). Rotating without GPTQ barely helps int4 and hurts MXFP4.
- **If you can't run GPTQ, keep the outlier rows exact.** The top 0.5% of input channels per
  tensor costs 0.06 bits and beats AWQ and rotation under RTN.
- **Check a diagnosis end to end before acting on it.** Local error found the cause, but it also
  ranked the query projection first, and restoring q did almost nothing.

Rotation plus GPTQ is known; what this post adds is the chain on one model and one harness: where
Gemma 4 12B loses its 4-bit points (the key and value projections, a few loud input channels), that
rotation alone barely helps int4 and hurts MXFP4 while rotation plus GPTQ is the lowest-KL row in
both formats, per-tensor evidence for why, and that on KL the result beats Google's own QAT
checkpoint re-quantized to the same bits (though not the checkpoint at its own block-32 grid), all on one TPU v5e in JAX. What is measured and what is inferred: the localization
and every KL and MMLU-Pro row are measured end to end; the cause is measured on local error;
why the rotation helps so much more with GPTQ is read from local errors. What this does not cover: other models, 4-bit activations, and AWQ or
GPTQ variants beyond the ones here.

The best recipe keeps every weight in 4 bits, but it is not free at serving time. In this recipe
the rotation's transpose is applied to the input of every rotated tensor at every decode step. And
the first post timed one decode-shaped matmul at int4 group 128 at 0.161 ms against 0.209 ms for
bf16, with the per-block scales giving back much of int4's saving as XLA compiles them. How much of
that a hand-written kernel wins back across the whole model, and what the online rotation costs on
top, is the next post's question.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#part-2-outliers-gptq-and-rotation).

## Further reading

- [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323)
- [AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration](https://arxiv.org/abs/2306.00978)
- [QuIP: 2-Bit Quantization of Large Language Models With Guarantees](https://arxiv.org/abs/2307.13304)
- [QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs](https://arxiv.org/abs/2404.00456)
- [Bridging the Gap Between Promise and Performance for Microscaling FP4 Quantization](https://arxiv.org/abs/2509.23202) (MR-GPTQ)
