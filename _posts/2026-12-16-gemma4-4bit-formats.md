---
title: "MXFP4 vs NVFP4: Everything Around the 4 Bits"
subtitle: "Taking 4-bit weight formats apart on Gemma 4 12B: element, block and scale, the bits each costs, and what a TPU v5e runs natively"
description: "MXFP4 and NVFP4 are both 4-bit. On Gemma 4 12B their gap splits evenly between scale format and block size, and FP8 scales beat power-of-two ones."
date: 2026-12-16 09:00:00 +0900
image: /img/posts/20261212/cover.jpg
thumb: /img/posts/20261212/thumb.jpg
image_alt: "Two identical vintage kitchen scales on kraft paper, each holding the same tile of light and dark cells; the MXFP4 dial is marked only at doublings and its needle falls between marks, the NVFP4 dial has eight marks per doubling and the same needle lands next to one. AI-generated photo; dials and tiles drawn in code"
tags: [TPU, JAX, Quantization, Gemma]
---
In August 2025, OpenAI released its open-weight gpt-oss models with the mixture-of-experts
weights, more than 90% of all parameters, already quantized to
[MXFP4](https://arxiv.org/html/2508.10925), the 4-bit format of the Open Compute Project's
[microscaling (MX) specification](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf).
NVIDIA, meanwhile, built a different 4-bit format,
[NVFP4](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/),
into its Blackwell GPUs, and its introduction of NVFP4 argues that the design lowers the risk of a
noticeable accuracy drop. Both store each weight in 4 bits, and both read those 4 bits as the
same FP4 (E2M1) values. Is NVIDIA's claim right? I wanted to know whether the two formats really differ, and
if they do, why. The difference, it turns out, is everything around the 4 bits.

Each weight's 4-bit code is multiplied by a scale
shared with its neighbors. MXFP4 shares one scale among 32 weights and stores it as a power of two;
NVFP4 shares one among 16 and stores it as an 8-bit floating-point number. So a 4-bit format is
really a bundle of three choices: which 16 values a code stands for (the **element**), how many
weights share a scale (the **block**), and how the scale is stored (the **scale format**). The int4
group-128 recipes behind GPTQ and AWQ, and QLoRA's NF4, are other bundles of the same three.

So I took the bundles apart. On Gemma 4 12B-it, I swept the three choices one at a time, counted
the bits each one costs, and placed the named formats on one chart. Then I measured what a TPU v5e
runs natively and what applying the scales costs there. That answers the question I started with,
and the one behind it: if you could build one 4-bit weight format into an accelerator, what should
it look like? This is the first post in a series on running Gemma 4 at 4 bits on one TPU v5e.

Of the three choices, the scale format is the one that can change without costing bits (an 8-bit
E4M3 scale costs the same as an 8-bit E8M0 one), and at the same bits it decided most of the
quality: an 8-bit scale with a few mantissa bits
is as good as a bf16 one, a power-of-two scale is not, and NVFP4's lead over MXFP4 splits about
evenly between its scale and its smaller block. On the TPU side, 4 bits saves bytes, not
arithmetic, so how the hardware applies the scale matters as much as the format.

## Every 4-bit format is three choices

Here are the options I swept for each choice:

- **Element:** the 16 values. Symmetric **int4** uses the integers -7 to 7 (one code unused).
  **E2M1**, the FP4 inside MXFP4 and NVFP4, uses 0, 0.5, 1, 1.5, 2, 3, 4, 6 and their negatives:
  denser near zero. **NF4** is a codebook of 16 values placed at the quantiles of a normal
  distribution.
- **Block:** how many consecutive weights along the input dimension share one scale. Smaller blocks
  follow the weights more closely but store more scales.
- **Scale format:** **bf16** (16 bits), **FP8 E4M3** (8 bits: 4 exponent, 3 mantissa bits), or
  **E8M0** (8 bits, exponent only, so every scale is a power of two). Later I also try scales with
  one and two mantissa bits. A power-of-two scale is
  attractive in hardware because applying it is a shift of the exponent instead of a multiply.

The scales are not free, so I compare formats by **effective bits per weight**: 4 plus the scale bits
divided by the block size (E4M3 scales also carry one fp32 factor per tensor, one number per matrix, which I leave out).
NVFP4 (E2M1, block 16, E4M3 scale) costs 4 + 8/16 = 4.5 bits. MXFP4
(E2M1, block 32, E8M0) costs 4.25. int4 with a bf16 scale and block 128 costs 4.125. The sweep covers
blocks 16, 32, 64 and 128, the three scale formats and the three elements: 36 configurations, plus
the named formats with their own rules (MXFP4's OCP rule, which sets each block's exponent from its
largest weight with no search, and asymmetric int4 with a zero point for the group-128 recipes).

Every configuration is plain round-to-nearest with the same per-block search over clipping
factors, picking the lowest squared error. No calibration data, no GPTQ or AWQ: this post is about
the format; the methods come in the next post.

## How quality was measured

Gemma 4 12B's bf16 text weights (22.2 GiB) do not fit the chip's 15.75 GiB of HBM, so I kept them in host RAM
and streamed them through the TPU one layer at a time, quantizing each layer on the way in. Quality
is the KL divergence from the bf16 model's next-token distribution to the quantized model's, on 64
chat windows, each one conversation in Gemma 4's chat template. Settings are picked on 16 of them
(the pick windows) and scored on the other 48. KL moves before accuracy does, and where MMLU-Pro
can tell configurations apart, it ranks them the same way. MMLU-Pro is a fixed
2,500-question subset, scored zero-shot by answer-letter log-probability, which resolves gaps of
about 1.5 points. The full method, including why chat text and not WikiText, is in
[the repo](https://github.com/bzantium/gemma-qwix-v5e/blob/main/docs/results.md#setup).

## E4M3 scales are as good as bf16; power-of-two scales are not

Here are the 41 format configurations on one chart (the 36 of the sweep, MXFP4 with the OCP
rule, int4 with the same rule, and asymmetric int4 at blocks 32, 64 and 128). Each mark is one
configuration: its effective bits across, its KL up (log scale, lower is closer to bf16). Color is
the element, shape is the scale format, and the step line joins the lowest KL at each bit budget,
picked on the pick windows.

<span class="only-light"><img src="/img/posts/20261212/p1_frontier.png" alt="At every block size and element, FP8 E4M3 block scales land next to bf16 scales at fewer bits, and power-of-two E8M0 scales land well above both; the lowest KL at each bit budget is NF4 with E4M3 scales up to 4.5 bits; MXFP4 sits at KL 0.165 and NVFP4-like at 0.085." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261212/p1_frontier-dark.png" alt="At every block size and element, FP8 E4M3 block scales land next to bf16 scales at fewer bits, and power-of-two E8M0 scales land well above both; the lowest KL at each bit budget is NF4 with E4M3 scales up to 4.5 bits; MXFP4 sits at KL 0.165 and NVFP4-like at 0.085." loading="lazy"></span>

Read it one bit budget at a time: at each x, the squares (E4M3) sit lowest for their color and the
triangles (E8M0) at the same x sit well above them. The same block with a bf16 scale costs more
bits, so its circle lands further right, at about the height of the square. Block 32 shows it in
numbers (the E8M0 column uses the same clipping search as the others; MXFP4 proper, with the OCP
rule and no search, comes later):

| element, block 32 | bf16 scale | E4M3 scale | E8M0 scale |
|---|---:|---:|---:|
| int4 | 0.157 | 0.165 | 0.229 |
| E2M1 | 0.098 | 0.100 | 0.160 |
| NF4 | 0.084 | 0.084 | 0.131 |

An 8-bit E4M3 scale stays within about 7% of a 16-bit bf16 one, while an 8-bit E8M0 scale costs
a third to two thirds more KL than E4M3. Both hold at every element and block size I ran, and the
95% paired bootstrap interval of every E8M0 vs E4M3 difference excludes zero.

The reason is where a block's largest weight lands. A scale is chosen so that the largest weight in
the block maps near the top of the element's range. With three mantissa bits, the scale can be set
within about 6% of where it should be. With a power of two, the choice is between a scale up to
twice too large and a smaller one that clips the largest weights. The example below shows one
block on the E2M1 grid: each tick is one FP4 value times the scale, each dot a weight, and the
arrow shows where the block's largest weight is rounded to.

<span class="only-light"><img src="/img/posts/20261212/p1_scale.png" alt="Example with made-up weights: with an FP8 E4M3 scale the block's largest weight lands next to the top FP4 code; a power-of-two scale either rounds up, leaving the top code unused and every step coarser, or rounds down and clips the largest weights." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261212/p1_scale-dark.png" alt="Example with made-up weights: with an FP8 E4M3 scale the block's largest weight lands next to the top FP4 code; a power-of-two scale either rounds up, leaving the top code unused and every step coarser, or rounds down and clips the largest weights." loading="lazy"></span>

Rounded up, the top code is never used and every step is coarser; rounded down, the largest
weights are clipped. Either way, the block wastes part of the 4 bits it paid for, and it does
so in every block, because every block has a largest weight to place.

## Smaller blocks pay off only with a precise scale

An 8-bit scale frees bits that a bf16 scale would spend, and the natural use for them is a smaller
block: block 32 with an 8-bit scale costs exactly as much as block 64 with a bf16 scale (4.25 bits).
So the fair question is whether the halved block beats the bf16 scale at the same bit budget.

With E4M3, it does in all nine comparisons (three elements at 4.125, 4.25 and 4.5 bits); with
E8M0 it loses in all nine. For E2M1 at 4.25 bits, block 64 with a bf16 scale gives KL 0.123, block 32 with
E4M3 0.100 and block 32 with E8M0 0.160. A power-of-two scale throws away more than the smaller
block gains, so block size and scale format are not independent knobs: the smaller block only pays
when the scale can follow it.

## Two mantissa bits do most of the work

If three mantissa bits on the scale are enough to match bf16 and zero bits are not, how many does
it take? I swept 8-bit scales with one to three mantissa bits, keeping the exponent free and the
scale search the same as E8M0's. In the chart, each solid line is one element at block 16, and the
dotted line of the same color is that element with an E4M3 scale, the level to reach.

<span class="only-light"><img src="/img/posts/20261212/p1_mantissa.png" alt="Two mantissa bits on an 8-bit block scale recover most of what a power-of-two scale loses: at block 16, two bits bring int4 to the E4M3 level and E2M1 close to it, and NF4 needs the third bit." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261212/p1_mantissa-dark.png" alt="Two mantissa bits on an 8-bit block scale recover most of what a power-of-two scale loses: at block 16, two bits bring int4 to the E4M3 level and E2M1 close to it, and NF4 needs the third bit." loading="lazy"></span>

For int4, one mantissa bit already closes about 70% of the gap between E8M0 and E4M3, and two
bits close nearly all of it. E2M1 and NF4 need more: one bit closes a third to a half of the gap,
two bits most of it, and NF4 needs the third. The first two bits of mantissa are where the quality
comes back, so a scale format does not need E4M3's full precision to beat a power of two by a wide
margin. (The fractions per element and block are in the repo's results.)

## The element matters less on the task than on KL

On KL, NF4 beats E2M1 and E2M1 beats symmetric int4 at every block and scale format (0.084, 0.100
and 0.165 at block 32 with E4M3 scales). On MMLU-Pro, NF4 and E2M1 do not separate at blocks 16, 32
and 128, so the element ranking is a KL result, while the scale results above hold on both measures.
The two measures answer different questions: KL asks how far the quantized model's predictions
moved, MMLU-Pro asks whether the answers changed, and at 2,500 questions it resolves only gaps of about
1.5 points or more.

## MXFP4 and NVFP4, taken apart

Back to the question I started with. MXFP4 and NVFP4 differ in exactly two of these choices: the scale format and the
block size. Both use E2M1
elements. MXFP4 uses block 32 with E8M0 scales (4.25 bits); NVFP4 uses block 16 with E4M3 scales
(4.5 bits). One caveat: my NVFP4-like row uses E4M3 block scales with a per-tensor fp32 factor, but
NVFP4's exact recipe has details I don't reproduce, hence "like".

| E2M1 format | bits | KL | MMLU-Pro |
|---|---:|---:|---:|
| bf16 (reference) | 16 | 0 | **57.88** |
| MXFP4 (block 32, E8M0) | 4.25 | 0.165 | 52.84 |
| block 32, E4M3 | 4.25 | 0.100 | 54.68 |
| NVFP4-like (block 16, E4M3) | 4.5 | **0.085** | 56.68 |

The middle row separates the two changes. On the same 2,500 questions, swapping MXFP4's
power-of-two scale for E4M3 at the same 4.25 bits gains 1.8 points (95% interval 0.3 to 3.4), and
halving the block to 16 gains another 2.0 (0.8 to 3.2). NVFP4's lead of 3.8 points over MXFP4
splits about evenly between its scale and its block. So on this model NVIDIA's claim holds:
NVFP4-like weights lose 1.2 points against bf16, MXFP4 about 5. The MXFP4 row also uses the OCP rule with no
search, so the 1.8 includes that rule; on KL, giving E8M0 the same search moves MXFP4 only from
0.165 to 0.160, against 0.100 for E4M3, so nearly all of it is the scale format. And the block half
depends on the scale too: at matched bits, the smaller block wins only with the E4M3 scale.

## What a TPU v5e runs, and what the scale costs there

The other side of the accelerator question is what the hardware does with the format. I started with what the v5e runs natively. Google documents
bf16 and int8 for v5e. For int4 the docs say nothing, and JAX's own table of TPU capabilities
lists int4 matmuls at twice the int8 rate. So I measured each mode on the chip.

| mode | measured on v5e |
|---|---|
| int4 (and E2M1) storage in HBM | 0.50 bytes per element: packed |
| int8 x int8 matmul | 350 TOPS |
| int4 x int4 matmul | 350 TOPS: the int8 rate, not twice it |
| decode-shaped matmul, one 8192 x 8192 weight, 8 tokens | bf16 0.209 ms, int4 with one scale per output channel 0.084 ms |

So on this chip, 4 bits saves bytes, not arithmetic. Decode is bound by reading weights from HBM, and int4
weights halve the bytes against int8 and quarter them against bf16; the decode-shaped matmul
turns that into a 2.5x speedup over bf16, of a possible 4x. There is no faster 4-bit arithmetic to collect, so for weights in decode a format's job here is
storage: what matters is how much quality it keeps per stored bit, and how cheaply the hardware can
apply its scales.

v5e has no instruction for a per-block scale, so I timed what XLA does with the obvious ways of
writing it, on the same decode-shaped matmul (8 tokens, one 8192 x 8192 int4 weight).

| how the scale is applied | ms per weight |
|---|---:|
| bf16 weights, no quantization | 0.209 |
| int4, one scale per output channel | **0.084** |
| int4 block 32: dequantize to bf16, then matmul | 0.492 |
| int4 block 32: matmul per block, then scale the partial sums | 0.121 |
| int4 block 128: matmul per block, then scale the partial sums | 0.161 |

Dequantizing first is slower than not quantizing at all. Scaling the per-block partial sums instead keeps the weight in int4 and
recovers most of the saving, but block 32 still gives back about 30% of int4's gain over bf16, and
block 128 gives back 60%, more than block 32 although it stores fewer scales. So the bytes of the
scales are not what costs time here; the likely cost is the per-block reduction as XLA compiles it.

Power-of-two scales bought nothing measurable here: a one-byte exponent instead of a bf16 scale
changed the time by 2% or less, and adding the exponent to the weight's exponent bits, the software
version of a shift, was slower than a plain multiply.

## If I could add one 4-bit format to an accelerator

At the same bits, the scale decided most of the quality. A scale with a few mantissa bits, like NVFP4's E4M3, matches bf16, and with it small blocks
earn their extra bits; a power-of-two scale throws much of that away. The element matters less on
the task than on KL. On v5e, int4 storage is packed and makes decode faster, int4 arithmetic is no
faster than int8, and how the scales are applied decides how much of the saving survives. Put
together, the format I would build in is FP4 or NF4 codes in blocks of 16 or 32, with an 8-bit
scale that has at least two mantissa bits.

A power-of-two scale replaces a multiply with a shift, but XLA on v5e does not turn that into
speed, and whatever it might save in silicon would have to outweigh the quality it costs here. The hardware part
that matters as much as the format is the one that applies the scale: a path that multiplies
per-block partial sums inside the matmul, without ever writing out the dequantized weight.

The result also says how 4-bit formats should be compared. A format's name bundles three choices,
and the two that separate MXFP4 from NVFP4 contribute about equally here, so a head-to-head of
named formats cannot tell anyone which choice to copy. A fair comparison holds the effective bits
fixed and changes one choice at a time, and the scale format is the first one to report, because
it moves quality without moving the bit count. And the measure matters: KL separated
the elements where MMLU-Pro could not, while the scale result showed on both.

On this v5e, what the chip runs narrows the choice further. int4 is the 4-bit type whose matmul I
measured on v5e (E2M1 is stored packed too, but I measured no matmul on it), so the format that
serves here today is int4 at block 32 with a scale that has mantissa bits, applied to per-block
partial sums. That lands at MXFP4's KL, and the reason is the int4 element, not the scale: E2M1 or
NF4 codes at the same bits would come closer to bf16.

This covers weights only, with round-to-nearest, on one model. The format alone does not close the
gap to bf16; [the next post](/posts/gemma4-4bit-outliers-rotation/) holds the format fixed and looks
inside the model, at where the lost points go and whether a fix aimed there wins them back.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#reproduce).

## Further reading

- [gpt-oss-120b and gpt-oss-20b model card](https://arxiv.org/abs/2508.10925) (MXFP4 weights)
- [OCP Microscaling Formats (MX) v1.0 specification](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf)
- [Introducing NVFP4 for efficient and accurate low-precision inference](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/)
- [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314) (NF4)
- [INT v.s. FP: A Comprehensive Study of Fine-Grained Low-bit Quantization Formats](https://arxiv.org/abs/2510.25602)
- [Cloud TPU v5e](https://docs.cloud.google.com/tpu/docs/v5e)
- [Qwix](https://github.com/google/qwix), the JAX quantization library used for the int8 and int4 baselines
