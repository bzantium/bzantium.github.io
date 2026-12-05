---
title: "The Scale Is the Format: Designing 4-bit Weights with Gemma 4 on a TPU v5e"
subtitle: "A block x scale x element sweep on Gemma 4 12B, with the bits each choice costs, on one 16 GB Colab TPU v5e"
description: "At the same bit budget, 4-bit weights with FP8 block scales beat power-of-two scales on Gemma 4 12B. MXFP4 vs NVFP4 splits evenly between scale and block."
date: 2026-12-12 15:00:00 +0900
image: /img/posts/20261212/cover.png
image_alt: "Two rulers on blueprint paper over one doubling of scale values: the power-of-two ruler has ticks only at 1x and 2x, the E4M3 ruler a tick every eighth; a dashed line marks the scale one block needs, far from any power-of-two tick and next to an E4M3 tick"
tags: [TPU, JAX, Quantization, Gemma]
---
I wanted to run Gemma 4 12B on the hardware I actually have. That is a Colab Pro subscription, and
the accelerator it gets me is a single TPU v5e chip with 15.75 GiB of memory (HBM). The model's
text weights take 22.2 GiB in bf16. So before I can run it at all, it has to shrink, and 4 bits per
weight is the obvious target: about 7 GiB.

But "4-bit" is not one thing. MXFP4, NVFP4, the int4 group-128 recipes behind GPTQ and AWQ, and
QLoRA's NF4 all store 4 bits per weight, and they make different choices about everything around
those 4 bits. Each one is a bundle of three decisions: which 16 values a 4-bit code stands for (the
**element**), how many weights share one scale factor (the **block**), and how that scale is stored
(the **scale format**). Picking a format from the list means taking a whole bundle without knowing
which part of it matters.

So I took the bundles apart. On one v5e, I measured what the chip actually runs, then swept block
size, scale format and element over Gemma 4 12B-it, counted the bits each choice costs, and placed
the named formats on the same chart. I wanted two answers from the data: which bundle to run on
this v5e, and the question behind it that an accelerator designer faces: if you could build exactly
one 4-bit weight format into a chip, what should it look like?

> **TL;DR: what 4-bit weights should look like, from Gemma 4 12B on a TPU v5e**
> - **The scale format is the lever that costs no bits.** An FP8 E4M3 block scale (8 bits) is as
>   good as a bf16 scale (16 bits). A power-of-two E8M0 scale (also 8 bits, what MXFP4 uses) is
>   clearly worse at every block size and element.
> - **Smaller blocks pay off only with a precise scale.** At the same total bits, halving the block
>   with an E4M3 scale beats a bf16 scale on blocks twice as large; with E8M0 it loses.
> - **Two mantissa bits on the scale do most of the work.** For int4 and E2M1 they close most or
>   all of the gap between power-of-two and E4M3 scales; NF4 needs the third bit.
> - **MXFP4 vs NVFP4:** NVFP4-like weights lose 1.2 points on MMLU-Pro against bf16, MXFP4 about 5. The
>   gap splits about evenly between the scale format and the block size.
> - **On v5e, 4 bits is a storage format.** int4 is packed at half a byte in HBM and makes a
>   decode-shaped matmul 2.5x faster than bf16, but int4 x int4 matmuls run no faster than int8. How the per-block scales are
>   applied decides how much of the saving survives.

## A chip that stores int4 but doesn't compute it faster

Before any quality numbers, I wanted to know which of these formats the v5e runs natively, because
that decides whether a format saves memory and time or only exists in simulation. Google documents
bf16 and int8 for v5e. For int4 and fp8 the docs say nothing, and JAX's own table of TPU
capabilities lists int4 matmuls at twice the int8 rate and fp8 at zero while listing fp8 types as
supported. So I measured each mode on the chip.

| mode | measured on v5e |
|---|---|
| int4 storage in HBM | 0.50 bytes per element: packed |
| int8 x int8 matmul | 350 TOPS |
| int4 x int4 matmul | 350 TOPS: the int8 rate, not twice it |
| fp8 x fp8 matmul | 171 to 185 TFLOP/s: the bf16 rate (178) |
| decode-shaped matmul, one 8192 x 8192 weight, 8 tokens | bf16 0.209 ms, int4 with one scale per output channel 0.085 ms |

So on this chip, 4 bits saves bytes, not arithmetic. Decode is bound by reading weights from HBM, and int4
weights halve the bytes against int8 and quarter them against bf16; the decode-shaped matmul
turns that into a 2.5x speedup over bf16, of a possible 4x. There is no faster 4-bit arithmetic to collect. Every element format other
than int4 (E2M1, NF4) has no native type here either, so in this post they are quality-only
simulations: I measure what they do to the model, not how fast they would run.

That makes the question cleaner, not smaller. If a format's job is storage, what matters is how
much quality it keeps per stored bit, and how cheaply the hardware can undo it.

## Every 4-bit format is three choices

A 4-bit weight is a code that indexes one of 16 values, multiplied by a scale shared by a block of
weights. The three choices:

- **Element:** the 16 values. Symmetric **int4** uses the integers -7 to 7 (one code unused).
  **E2M1**, the FP4 inside MXFP4 and NVFP4, uses 0, 0.5, 1, 1.5, 2, 3, 4, 6 and their negatives:
  denser near zero. **NF4** is a codebook of 16 values placed at the quantiles of a normal
  distribution.
- **Block:** how many consecutive weights along the input dimension share one scale. Smaller blocks
  follow the weights more closely but store more scales.
- **Scale format:** **bf16** (16 bits), **FP8 E4M3** (8 bits: 4 exponent, 3 mantissa bits), or
  **E8M0** (8 bits, exponent only, so every scale is a power of two). A power-of-two scale is
  attractive in hardware because applying it is a shift of the exponent instead of a multiply.

The scales are not free, so I compare formats by **effective bits per weight**: 4 plus the scale bits
divided by the block size (E4M3 scales also carry one fp32 factor per tensor, which I don't count).
NVFP4 (E2M1, block 16, E4M3 scale) costs 4 + 8/16 = 4.5 bits. MXFP4
(E2M1, block 32, E8M0) costs 4.25. int4 with a bf16 scale and block 128 costs 4.125. The sweep covers
blocks 16, 32, 64 and 128, the three scale formats and the three elements: 36 configurations, plus
the named formats with their own rules (MXFP4's OCP rule, which sets each block's exponent from its
largest weight with no search, and asymmetric int4 with a zero point for the group-128 recipes).

Every configuration is plain round-to-nearest with the same per-block search over clipping
factors, picking the lowest squared error. No calibration data, no GPTQ or AWQ: this post is about
the format, and Part 2 of this series brings in the methods.

## Measuring a model that doesn't fit

The reference is the hard part. Judging a 4-bit model needs the bf16 model's outputs, and the bf16
model doesn't fit on the chip. So I kept the weights in host RAM and streamed them through the TPU
one layer at a time, quantizing each layer's weights on the way in. Loading the checkpoint into
host RAM took 10 to 13 minutes per process, bound by the runtime's disk and the loader, so one
long-lived process loads it once and takes configurations from a queue.

The quality measure is the KL divergence from the bf16 model's next-token distribution to the
quantized model's, averaged over tokens: zero when nothing changed, larger as the 4-bit model drifts.
It moves before benchmark accuracy does, and it needs only forward passes. I paired it with
MMLU-Pro (a fixed, subject-stratified subset of 2,500 questions, zero-shot, scored by the
log-probability of each answer letter) on 12 of the configurations and the bf16 reference as a
task check.

The first KL text was WikiText, the usual choice, and the bf16 reference came out at 6.6 and 7.5
nats per token on the first two windows, far too high for a 12B model. I suspected my streamed
forward pass and ran the same tokens through Hugging Face transformers on CPU: 6.59 and 7.52. The
pipeline was right. The instruction-tuned model is simply far from home on raw encyclopedia text,
and even int8 moved KL by 0.17 there. I wanted text that looks like what the model was tuned for.

So I switched to chat text: 64 conversations from UltraChat in Gemma 4's chat template, 512 tokens
each, scoring only the assistant's replies. The reference improved, but only to 3.40 nats, and
int8 still moved KL by 0.08. A greedy reply from the same checkpoint was correct, so the model was
fine. The cause was in the template: with thinking off, every reply Gemma 4 generates
starts with an empty thought block, and the chat template drops that block from earlier turns. My
windows showed the model replies that never looked like its own. With the block put back, the
reference fell to 1.55 nats per token and int8 to a KL of 0.0031, small enough to leave room for
4-bit differences.

Two more walls came with the real runs. The first reference pass ran out of HBM: the 2,500 MMLU-Pro
questions are about 700,000 tokens, and keeping all their activations on the chip while each layer
went through took more than the 15.75 GiB. Streaming the questions in chunks fixed it, at the cost
of one extra pass over the weights per chunk. Then the FP4 and NF4 configurations crawled: about
2 minutes for E2M1 and over 5 for NF4, against 18 seconds for int4. My quantizer looked up each
weight's nearest level in a small table, a gather, and the TPU handles that badly. Rewriting the
lookup as a few comparisons against the midpoints between levels gave identical output at int4
speed. That is a fact about my simulation code, not about hardware that would store NF4 natively,
but it is a reminder that a codebook is a lookup someone has to build.

Configurations are compared on windows 16 to 63 with bootstrap confidence intervals over windows;
windows 0 to 15 are held out to pick the frontier, so the same windows never both choose and score.
KL ranks configurations roughly the way MMLU-Pro does: over the 11 four-bit configurations with
both, the rank correlation with MMLU-Pro errors is 0.92 (95% interval 0.70 to 0.96).
The code, raw results and the full table of every configuration are in the
[companion repo](https://github.com/bzantium/gemma-qwix-v5e).

## E4M3 scales are as good as bf16; power-of-two scales are not

Here are the 41 format configurations on one chart: KL against effective bits, with the frontier (the lowest
KL at each bit budget) picked on the held-out windows.

<span class="only-light"><img src="/img/posts/20261212/p1_frontier.png" alt="KL to bf16 against effective bits for 41 configurations on Gemma 4 12B-it: at every block size, E4M3-scaled points sit next to bf16-scaled ones and power-of-two (E8M0) points sit well above both; the frontier is NF4 with E4M3 scales, from KL 0.124 at 4.06 bits to 0.071 at 4.5; MXFP4 is at 0.165 and NVFP4-like at 0.085." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261212/p1_frontier-dark.png" alt="KL to bf16 against effective bits for 41 configurations on Gemma 4 12B-it: at every block size, E4M3-scaled points sit next to bf16-scaled ones and power-of-two (E8M0) points sit well above both; the frontier is NF4 with E4M3 scales, from KL 0.124 at 4.06 bits to 0.071 at 4.5; MXFP4 is at 0.165 and NVFP4-like at 0.085." loading="lazy"></span>

Read it one bit budget at a time: at each x, the squares (E4M3) sit lowest for their color and the
triangles (E8M0) at the same x sit well above them. The same block with a bf16 scale costs more
bits, so its circle lands further right, at about the height of the square. At block 32, the KL for
each scale format reads like this:

| element, block 32 | bf16 scale | E4M3 scale | E8M0 scale |
|---|---:|---:|---:|
| int4 | 0.157 | 0.165 | 0.229 |
| E2M1 | 0.098 | 0.100 | 0.160 |
| NF4 | 0.084 | 0.084 | 0.131 |

E4M3 at 8 bits stays within 7% of bf16 at 16 bits. E8M0 at the same 8 bits costs 30 to 66% more
KL than E4M3. That holds at all 12 combinations of element and block, and every paired confidence
interval excludes zero.

The reason is where a block's largest weight lands. A scale is chosen so that the largest weight in
the block maps near the top of the element's range. With three mantissa bits, the scale can be set
within about 6% of where it should be. With a power of two, the choice is between a scale up to
twice too large, which leaves the top of the range unused and makes every step coarser, and a
smaller one that clips the largest weights. Either way, the block wastes part of the 4 bits it paid for.

## Smaller blocks pay off only with a precise scale

An 8-bit scale frees bits that a bf16 scale would spend, and the natural use for them is a smaller
block: block 32 with an 8-bit scale costs exactly as much as block 64 with a bf16 scale (4.25 bits).
So the fair question is whether the halved block beats the bf16 scale at the same bit budget.

With E4M3, it does in all nine comparisons (three elements at 4.125, 4.25 and 4.5 bits). With E8M0
it loses in all nine. For E2M1 at 4.25 bits: block 64 with a bf16 scale gives 0.123, block 32 with
E4M3 0.100, block 32 with E8M0 0.160. A power-of-two scale throws away more than the smaller block
gains.

## Two mantissa bits do most of the work

If three mantissa bits on the scale are enough to match bf16 and zero bits are not, how many does
it take? I swept scales with one to three mantissa bits, keeping the exponent free and the scale
search the same as E8M0's.

<span class="only-light"><img src="/img/posts/20261212/p1_mantissa.png" alt="KL to bf16 against mantissa bits in an 8-bit block scale at block 16: with 0 bits (E8M0) KL is 0.188 for int4, 0.142 for E2M1 and 0.115 for NF4; two bits bring int4 and E2M1 to the E4M3 level (0.120 and 0.088), and NF4 reaches it with the third bit (0.070)." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261212/p1_mantissa-dark.png" alt="KL to bf16 against mantissa bits in an 8-bit block scale at block 16: with 0 bits (E8M0) KL is 0.188 for int4, 0.142 for E2M1 and 0.115 for NF4; two bits bring int4 and E2M1 to the E4M3 level (0.120 and 0.088), and NF4 reaches it with the third bit (0.070)." loading="lazy"></span>

For int4, one mantissa bit already closes about 70% of the gap between E8M0 and E4M3, and two bits
close all of it. The FP4 and NF4 elements need more: one bit closes well under half, two bits most
of it, and NF4 needs the third. The first two bits of mantissa are where the quality comes back.
(The ranges per element and block are in the repo's results.)

## The element matters less on the task than on KL

Among elements, NF4 has the lowest KL at every block and scale format, then E2M1, then symmetric
int4. At block 32 with E4M3 scales: 0.084, 0.100 and 0.165. NF4's lead is not just its 16th level:
an int4 with 16 evenly spaced levels closes only a small part of the gap. The shape of the levels
matters.

On MMLU-Pro, though, NF4 and E2M1 do not separate. At blocks 16, 32 and 128 with E4M3 scales the
paired differences are -1.0, +0.7 and -0.1 points, none of them resolved by 2,500 questions. The
scale results above hold on both measures; the element ranking is a KL result.

## MXFP4 and NVFP4, taken apart

The two best-known FP4 formats differ in exactly the two choices that matter most. Both use E2M1
elements. MXFP4 uses block 32 with E8M0 scales (4.25 bits); NVFP4 uses block 16 with E4M3 scales
(4.5 bits). One caveat: my NVFP4-like row uses E4M3 block scales with a per-tensor fp32 factor, but
NVFP4's exact recipe has details I don't reproduce, hence "like".

| E2M1 format | bits | KL | MMLU-Pro |
|---|---:|---:|---:|
| bf16 (reference) | 16 | 0 | **57.9** |
| MXFP4 (block 32, E8M0) | 4.25 | 0.165 | 52.8 |
| block 32, E4M3 | 4.25 | 0.100 | 54.7 |
| NVFP4-like (block 16, E4M3) | 4.5 | **0.085** | 56.7 |

The middle row separates the two changes. On the same 2,500 questions, swapping MXFP4's
power-of-two scale for E4M3 at the same 4.25 bits gains 1.8 points (95% interval 0.3 to 3.4), and
halving the block to 16 gains another 2.0 (0.8 to 3.2). NVFP4's lead of 3.8 points over MXFP4
splits about evenly between its scale and its block. And at matched bits, the smaller block wins
only with the E4M3 scale.

## What the scale costs on v5e

Quality is half the argument; the other half is what the hardware pays to apply a scale per block.
v5e has no instruction for it, so I timed what XLA does with the obvious ways of writing it, on the
decode-shaped matmul from the first table (8 tokens, one 8192 x 8192 int4 weight).

| how the scale is applied | ms per weight |
|---|---:|
| bf16 weights, no quantization | 0.209 |
| int4, one scale per output channel | **0.085** |
| int4 block 32: dequantize to bf16, then matmul | 0.492 |
| int4 block 32: matmul per block, then scale the partial sums | 0.121 |
| int4 block 128: matmul per block, then scale the partial sums | 0.161 |

Dequantizing first is slower than not quantizing at all. Scaling the per-block partial sums instead keeps the weight in int4 and
recovers most of the saving, but block 32 still gives back about 30% of int4's gain over bf16, and
block 128 gives back 60%, more than block 32 although it stores fewer scales. So the bytes of the
scales are not what costs time here; the per-block reduction as XLA compiles it is.

Power-of-two scales bought nothing measurable here: a one-byte exponent instead of a bf16 scale
changed the time by 2% or less, and adding the exponent to the weight's exponent bits, the software
version of a shift, was slower than a plain multiply.

I did not time block 16, and these are XLA-level measurements, not a hand-written kernel; a
kernel that applies scales inside the matmul could change the numbers.

## If I could add one 4-bit format to an accelerator

Here is what the data argues for, with what I measured kept apart from what I infer.

**Measured on Gemma 4 12B-it** (weights only, activations in bf16, round-to-nearest):

- At the same bits, the scale format decides most of the quality. An 8-bit scale with a few
  mantissa bits matches bf16; a power-of-two scale costs 30 to 66% more KL at the same bits, and swapping MXFP4's
  E8M0 rule for E4M3 gains 1.8 MMLU-Pro points.
- Small blocks are worth their scale bits only with such a scale. NF4 at block 16 with E4M3
  (4.5 bits) was the lowest-KL format under 5 bits, and E2M1 at block 16 with E4M3 was the best
  on MMLU-Pro.
- The element is a smaller lever on the task: NF4 beats E2M1 on KL but not on MMLU-Pro.
- On v5e, int4 storage is packed and makes a decode-shaped matmul 2.5x faster than bf16; int4
  arithmetic is no faster than int8; applying per-block scales in XLA gives back 30% or more of the saving.

**Inferred, not measured:**

- A 4-bit weight format for decode should spend its extra bits on small blocks with a scale that
  has a few mantissa bits, like NVFP4's E4M3, rather than on power-of-two scales. A power-of-two
  scale replaces a multiply with a shift, and in this data it costs 30 to 66% more KL at the same
  bits.
- Whether that shift saving matters for area or power is a question for hardware data I don't
  have, and I make no claim about it. What I can say is that XLA on v5e does not turn it into
  speed.
- The hardware part that matters as much as the format is the one that applies the scale: a path
  that multiplies per-block partial sums inside the matmul, without ever writing out the dequantized
  weight. On v5e in XLA, that path, not the scale bytes, decided the cost.

For serving on this v5e today, that leaves a plain recipe: int4 storage, which the chip packs
natively, with small blocks and a scale that has mantissa bits (E4M3, or bf16 if the bits are
there), applied to per-block partial sums rather than by dequantizing first. The small blocks are a
quality argument: I timed blocks 32 and 128, not 16. Per-channel int4 is
faster still in XLA, but I didn't measure its quality in this sweep.

What this doesn't cover: 4-bit activations (W4A4) and 4-bit arithmetic, other models, decode cost
at block 16, and methods beyond round-to-nearest. Part 2 of this series looks at where Gemma 4
itself breaks at 4 bits, with GPTQ, AWQ and Google's QAT checkpoint as baselines.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#reproduce).

## Further reading

- [OCP Microscaling Formats (MX) v1.0 specification](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf)
- [Introducing NVFP4 for efficient and accurate low-precision inference](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/)
- [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314) (NF4)
- [INT v.s. FP: A Comprehensive Study of Fine-Grained Low-bit Quantization Formats](https://arxiv.org/abs/2510.25602)
- [Cloud TPU v5e](https://docs.cloud.google.com/tpu/docs/v5e)
- [Qwix](https://github.com/google/qwix), the JAX quantization library used for the int8 and int4 baselines
