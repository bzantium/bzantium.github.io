---
title: "A Few Loud Channels: Why Rotation Fixes 4-bit Gemma 4 Only With GPTQ"
subtitle: "Holding int4 group 128 and MXFP4 fixed on Gemma 4 12B: where the 4-bit loss sits, why, and which fix wins it back, measured on one TPU v5e"
description: "On Gemma 4 12B, a few input channels with huge activations cause most 4-bit error. Rotation plus GPTQ beats a fix aimed straight at them, and the cause explains why."
date: 2026-12-19 15:00:00 +0900 <!-- FINAL: date -->
image: /img/posts/20261219/cover.png
image_alt: "COVER: to be drawn"
tags: [TPU, JAX, Quantization, Gemma]
---
In [the first post](/posts/gemma4-4bit-formats/) I changed the 4-bit format around a fixed model,
Gemma 4 12B-it, and measured how far each format pulls the model's predictions away from bf16. No
format closed the gap. Even the recipe shaped for a TPU v5e, int4 at block 32 with an FP8 scale,
landed at the same KL as MXFP4. That left me with a question the format sweep could not answer:
the model loses those points somewhere inside, so where, and would a fix aimed at that place win
them back?

This post holds the format fixed. I take the two coarse 4-bit formats that hardware and kernels
already ship, int4 with one scale per 128 weights (group 128, the layout GPTQ and AWQ checkpoints
use) and MXFP4 (one power-of-two scale per 32 weights), and leave them alone. On Gemma 4 12B-it,
plain round-to-nearest (RTN) into either format costs about six and five points on MMLU-Pro: 51.9
and 52.8 against 57.9 for bf16. I trace where those points go, find why, and test whether a fix
aimed at the cause beats the generic ones at the same bits. It does, until GPTQ enters; then a
generic rotation wins in both formats, and the cause I found is what explains it.

> **TL;DR: where Gemma 4 12B loses its 4-bit points, and what wins them back**
> - **The cause:** a few input channels carry activations tens to thousands of times larger than
>   the median channel, and rounding error on the weights that meet them dominates each layer's
>   output error. Protecting the top 1% of channels removes 56% of it for int4 group 128 and 53%
>   for MXFP4. Per byte, the key and value projections carry the most loss.
> - **Under RTN, aim at the cause.** Keeping the weight rows of the top 0.5% of input channels
>   exact (+0.06 bits) beats AWQ, Hadamard rotation and keeping whole tensors in bf16, in both
>   formats.
> - **With GPTQ, rotate.** A block Hadamard rotation plus GPTQ is the best row at the format's own
>   bits in both formats: KL 0.046 for int4 group 128 (GPTQ alone 0.087) and 0.074 for MXFP4 (0.101),
>   better than GPTQ plus the targeted fix, which also costs more bits. MMLU-Pro 56.4 and 54.8
>   against 57.9 for bf16.
> - **Why:** rotation alone makes rounding error worse; it helps GPTQ most on exactly the tensors
>   with the loudest channels, because it spreads them so GPTQ's error compensation can work.
>- **Light training on top hurt.** Block-AP, started from GPTQ plus rotation, lowered its own
>   per-layer loss and tripled the KL (0.046 to 0.154).

## Two formats you can't change, five and six points lost

int4 group 128 is what GPU int4 kernels and the GPTQ/AWQ checkpoint ecosystem expect. Each block
of 128 weights along the input dimension shares a bf16 scale and a 4-bit zero point, so it costs
4 + (16 + 4)/128 = 4.156 bits per weight (the first post quoted the symmetric version, 4.125).
MXFP4 is the OCP format gpt-oss ships its expert weights in: 32 weights share one power-of-two
scale, 4.25 bits. If you serve on hardware or kernels built for one of them, the format is not
yours to change. What you can change is how the weights get onto it.

The measurement is the first post's ([how it was measured](/posts/gemma4-4bit-formats/#measuring-a-model-that-doesnt-fit)):
the KL divergence from the bf16 model's next-token distribution on chat windows (16 windows pick
any setting, 48 others score it), and MMLU-Pro on 2,500 questions, where a difference under about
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

The clearest place is a tensor type. Restoring every key and value projection (the kv projection
of the sliding-window layers and the shared key-value projection of the global layers, 5.9% of the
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

<span class="only-light"><img src="/img/posts/20261219/p2_mechanism.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the one channel with large activations carries most of the output error." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261219/p2_mechanism-dark.png" alt="Example with made-up values: rounding error is about even across the weight rows of a block, but multiplied by each input channel's activation size, the one channel with large activations carries most of the output error." loading="lazy"></span>

I tested three causes on every tensor, on cached calibration inputs, protecting the
same number of weights each time: (a) keep the weight rows of the top 1% of input channels by
activation size exact, (b) keep the same number of weights exact in the blocks with the largest
weights, (c) for MXFP4, replace the power-of-two scale with an exact one. For int4, (a) removes 56%
of the summed local error and (b) 11%; (a) wins on 287 of 288 tensors. For MXFP4, (a) removes 53%,
(c) 41% and (b) 15%. Large weights are not the problem. Large activations are, and MXFP4 adds its
scale rounding on top.

## Aim at the channels, and it beats the generic fixes

That diagnosis suggests a direct fix: store the weight rows that meet the loudest input channels
exactly, in bf16, and quantize the rest of the block without them, so they no longer set its scale
or eat its rounding error. It costs bits (a kept weight takes 16 bits instead of 4), so I ran it
at three sizes, the top 0.5%, 1% and 2% of input channels per tensor. It differs from AWQ, which
also looks at activation sizes, in what it does with them: AWQ multiplies each weight row by a
searched power of its channel's activation size before rounding and divides it back out after, so
the outlier rows are still rounded on the 4-bit grid.

Before running it I wrote down the order I expected: the targeted fix, then Hadamard rotation,
then AWQ, then keeping whole tensors in bf16. The rotation (a block Hadamard matrix applied to the
weights along the input dimension, and its transpose to the activations at run time) is the
generic answer to outliers, established by [QuIP](https://arxiv.org/abs/2307.13304),
[QuaRot](https://arxiv.org/abs/2404.00456) and [SpinQuant](https://arxiv.org/abs/2405.16406): it
mixes every channel in a block with every other, so no single one stands out. Each fix got the
same budget of knobs, picked on the 16 pick windows.

| fix, RTN underneath | int4 group 128 | MXFP4 |
|---|---:|---:|
| RTN alone | 0.181 | 0.165 |
| keep whole tensors in bf16, at the same bits | 0.175 | 0.163 |
| Hadamard rotation | 0.171 | 0.270 |
| AWQ | 0.098 | 0.126 |
| exact rows, top 0.5% of channels (+0.06 bits) | **0.077** | **0.110** |

The table uses the smallest size, the one closest to equal bits. Under RTN the targeted fix beats
AWQ and rotation in both formats with resolved paired differences, and it sits far below the
whole-tensor curve interpolated at the same bits. The rotation does almost nothing for int4 and makes MXFP4 much worse. My prediction had
rotation second; it came last. Larger sizes keep improving (0.063 for int4 and 0.099 for MXFP4 at
2%, 4.39 and 4.49 bits). On MMLU-Pro, the 1% rows score 55.9 for int4 group 128 (51.9 under RTN)
and 53.9 for MXFP4 (52.8).

## GPTQ turns the contest around

The table leaves out the baseline most people actually use. GPTQ quantizes a tensor one input row
at a time and, after each row, adjusts the rows not yet quantized to cancel the error it just made,
using the inverse of the inputs' second-moment matrix (the Hessian H = 2XᵀX/n). On this model it
halves int4's RTN error by itself: KL 0.087 for int4 group 128 and 0.101 for MXFP4, MMLU-Pro 55.2
and 54.6.

Getting GPTQ to run on a 12B model on this machine took two fixes. The first run asked for 55 GB
of HBM: XLA's Cholesky and triangular solve on the TPU need about 16 K x K float32 temporaries,
and down_proj has K = 15,360. Those factorizations now run on the host CPU when K passes 4,096
(11 s for down_proj), and the GPTQ sweep stays on the chip. The second run was killed by the
host's memory limit after layer 40: the 24 GB bf16 model, the quantized copy and GPTQ's host
temporaries passed 47 GB. The quantized weights now go to a packed 4-bit store instead of one
byte per weight.

Then the obvious question: do the fixes stack with GPTQ? The targeted fix stacks (GPTQ plus exact
rows for the top 1%). So does the rotation: rotate the weights, rotate the Hessian to match
(RᵀHR), and run GPTQ in the rotated basis. That pairing is not mine. QuIP introduced rotation
before GPTQ-style rounding, QuaRot made it a Hadamard rotation, and for MXFP4,
[MR-GPTQ](https://arxiv.org/abs/2509.23202) pairs GPTQ with block-wise Hadamard transforms. What I
wanted to know was whether it beats a fix aimed at the measured cause, in both formats, on this
model. The first GPTQ plus rotation run came out
NaN. On a TPU, a float32 matmul runs by default as passes in bf16, and the rotated 15,360 x 15,360
Hessian lost the positive definiteness the Cholesky needs. That default touched every float32
matmul in the quantization code, so I set the quantization math to full precision and reran every
GPTQ and AWQ row. GPTQ moved by under 0.003 KL; the numbers above are the reruns.

Here are the stacked rows. The int4 table also has Google's QAT checkpoint of this model,
trained for int4 at block 32 and re-quantized here to int4 group 128 with RTN:

| int4 group 128 (4.156 bits) | KL | MMLU-Pro |
|---|---:|---:|
| RTN | 0.181 | 51.92 |
| GPTQ | 0.087 | 55.16 |
| Google's QAT checkpoint, re-quantized | 0.074 | 55.08 |
| GPTQ + exact rows, top 1% (4.27 bits) | 0.055 | 55.52 |
| GPTQ + Hadamard rotation | **0.046** | **56.40** |

| MXFP4 (4.25 bits) | KL | MMLU-Pro |
|---|---:|---:|
| RTN | 0.165 | 52.84 |
| GPTQ | 0.101 | 54.60 |
| GPTQ + exact rows, top 1% (4.37 bits) | 0.083 | |
| GPTQ + Hadamard rotation | **0.074** | **54.76** |

With GPTQ underneath, the rotation wins in both formats, at fewer bits than the targeted fix:
0.009 KL better for int4 (95% interval 0.006 to 0.013) and 0.009 for MXFP4 (0.005 to 0.012). For
int4 it halves GPTQ's KL and beats the QAT checkpoint at the same bits; for MXFP4 it passes the
NVFP4-like format of the first post (0.085), which has twice as many scales with mantissa bits. I
wrote the rule for this comparison before the MXFP4 run, and I expected the opposite for MXFP4,
since rotation under RTN had made it so much worse. On MMLU-Pro, GPTQ plus rotation is 1.5 points
under bf16 for int4 group 128; its gain over plain GPTQ (1.2 points for int4, 0.2 for MXFP4) is
not resolved.

## Why the rotation works only with GPTQ

A fix that does nothing (int4) or harm (MXFP4) under RTN, and is the best row under GPTQ, needs an
explanation, and "outliers" alone is not one. So I measured it per tensor: on 12 of the 48 layers
(72 tensors per format), the local output error of RTN and GPTQ, each with and without the
rotation, next to how uneven each tensor's input channels are (the largest channel's magnitude
over the median's).

<span class="only-light"><img src="/img/posts/20261219/p2_rotation.png" alt="For each of 72 tensors per format, GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: almost every point is above 1x, and the ratio grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261219/p2_rotation-dark.png" alt="For each of 72 tensors per format, GPTQ's local error divided by GPTQ + Hadamard's against the input's largest-to-median channel ratio: almost every point is above 1x, and the ratio grows with the outlier strength (rank correlation 0.71 for int4 group 128, 0.67 for MXFP4)." loading="lazy"></span>

Rotation alone raises the summed rounding error, by about a quarter for int4 and more than double
for MXFP4, and its effect does not follow the outliers (for MXFP4 it hurts most where they are
loudest). With
GPTQ, the rotation lowers the error on 72 of 72 int4 tensors and 71 of 72 MXFP4 tensors, and the
gain grows with how uneven the inputs are (rank correlation 0.71 and 0.67). It is largest on
down_proj, whose inputs are the most uneven: its int4 local error drops about fourfold. A 32-wide
rotation, matched to MXFP4's scale block, does no better under RTN, so here the MXFP4 loss is not
about mixing across scale blocks; [BRQ](https://arxiv.org/abs/2511.04214) reports that block-wise
rotation rescues MXFP4 in a setting that also quantizes activations, which this post does not.

My reading of these numbers: GPTQ cancels each row's rounding error through the Hessian, and with
a few loud channels the Hessian is dominated by them, so the error that matters most sits in rows
GPTQ has little room to compensate. Rotation spreads each loud channel across its whole block,
and GPTQ can then absorb the error in many rows instead of a few. Rotation on its own only changes
which weights get rounded, and for MXFP4's coarse grid it rounds them worse. This is an inference
from local errors on a quarter of the layers, consistent in sign with the end-to-end rows; I did
not trace it through the model.

## A little training on top

GPTQ plus rotation already beats the QAT checkpoint at int4 group 128, so the training question
became how much of the remaining gap to bf16 a light method closes. I used Block-AP: layer by
layer, starting from the GPTQ plus rotation weights and scales, train both through the 4-bit
quantizer so the layer's output matches the bf16 layer, keeping the result a plain int4 group-128
model at the same size. Each layer stops when the loss on held-out calibration windows stops
improving, and keeps its starting weights if training never helps.

It made the model worse. KL went from 0.046 to 0.154 and MMLU-Pro from 56.4 to 54.6 (a drop of 1.8 points, outside the
noise). Training only
took hold in the second half of the network: the first 20 layers kept their GPTQ weights, and
layers 20 to 46 cut their held-out loss by 2 to 32%. Those are the layers whose output error is in
the hundreds, because the loss sums squared error over the whole residual stream, and the residual
stream grows large in the second half. A smaller error by that measure did not mean a better model:
the stop rule saw the local loss go down while the predictions moved further from bf16.

Before believing that, I checked that the training was not a no-op or a write-back bug, on a tiny
model: with both learning rates at zero the build stores exactly the GPTQ plus rotation codes, and
after training the layer that is served gives the same loss as the one that was trained. So this
is what Block-AP does here with this objective. A loss normalized per token is the obvious next
thing to try; I did not run it in this part.

## What the diagnosis bought

The diagnosis did not pick the winning fix; it explained it. Aimed straight at the loud channels,
the fix beats every generic one as long as the weights are rounded independently. Once GPTQ
compensates rounding error across rows, the generic rotation wins in both formats, because it
turns a few loud channels into many quiet ones that GPTQ can work with, and the per-tensor gain
follows the outliers.

- **If you quantize Gemma 4 with GPTQ into int4 group 128 or MXFP4, rotate first.** It costs no
  stored bits and halves int4's KL. Rotating without GPTQ does not help, and for MXFP4 it hurts.
- **If you can't run GPTQ, keep the outlier rows exact.** The top 0.5% of input channels per
  tensor costs 0.06 bits and beats AWQ and rotation under RTN.
- **Diagnose before picking the fix, and check the diagnosis end to end.** Local error found the
  cause, but it also ranked the query projection first, and restoring q did almost nothing.
  The same goes for a training objective: Block-AP lowered its per-layer loss on held-out windows
  and made the model worse.

Rotation plus GPTQ is known; what this post adds is the chain on one model and one harness: where
Gemma 4 12B loses its 4-bit points (the key and value projections, a few loud input channels), that
rotation alone hurts while rotation plus GPTQ is the best row in both int4 group 128 and MXFP4,
per-tensor evidence for why, and that the result beats Google's own QAT checkpoint re-quantized to
the same bits, all on one TPU v5e in JAX. What is measured and what is inferred: the localization,
the cause and every KL and MMLU-Pro row are measured end to end; why the rotation needs GPTQ is
read from local errors, and so is why Block-AP's loss misled it. What this does not
cover: other models, 4-bit activations, and AWQ or GPTQ variants beyond the ones here.

The rotation is not free at serving time. Its transpose has to be applied to the activations of
every rotated layer at every decode step, unless it can be folded into the previous layer. On a
TPU v5e, where none of these formats has a native kernel, what that costs, and how much of int4's
decode speed and memory saving survives the best recipe, is the next post's question.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#reproduce).

## Further reading

- [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323)
- [AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration](https://arxiv.org/abs/2306.00978)
- [QuIP: 2-Bit Quantization of Large Language Models With Guarantees](https://arxiv.org/abs/2307.13304)
- [QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs](https://arxiv.org/abs/2404.00456)
- [Bridging the Gap Between Promise and Performance for Microscaling FP4 Quantization](https://arxiv.org/abs/2509.23202) (MR-GPTQ)
- [EfficientQAT: Efficient Quantization-Aware Training for Large Language Models](https://arxiv.org/abs/2407.11062) (Block-AP)
