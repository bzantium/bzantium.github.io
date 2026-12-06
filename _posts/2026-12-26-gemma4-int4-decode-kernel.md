---
title: "Slower Than int8: Making 4-bit Gemma 4 Pay Off on a TPU v5e"
subtitle: "Part 2's int4 group-128 recipe for Gemma 4 12B through XLA and through a hand-written Pallas kernel: decode speed, memory and the cost of the online rotation, measured on one TPU v5e"
description: "On a TPU v5e, int4 Gemma 4 12B decodes slower than int8 through XLA. A fused Pallas kernel makes it 1.68x faster than int8 and doubles the batch at 8k."
date: 2026-12-26 15:00:00 +0900
image: /img/posts/20261226/cover.png
image_alt: "Two conveyor belts carry the same small packed parcels. On the upper belt a separate unpack station turns them into big boxes that crowd the belt before a compute block; on the lower belt the parcels go straight into one compute block with the unpack inside it, and finished boxes leave at an even pace. Message: unpacked inside the compute, not before it."
tags: [TPU, JAX, Pallas, Quantization, Gemma]
---
[Part 2](/posts/gemma4-4bit-outliers-rotation/) ended with a recipe for 4-bit Gemma 4 12B-it:
int4 weights with a scale and a zero point per block of 128 (group 128, asymmetric), GPTQ, and an
online Hadamard rotation applied to the inputs of the rotated layers at every decode step. Of
the int4 group-128 methods Part 2 compared, it brought the model closest to bf16. But a recipe is only half of
the reason to go to 4 bits. The other half is speed and memory at serving time, and there the
series had a warning on file: in [the first post](/posts/gemma4-4bit-formats/), one decode-shaped
matmul with group-128 scales ran at 0.161 ms against 0.209 ms for bf16, far from the 4x that a
quarter of the bytes would suggest. The per-block scales were giving much of the saving back.

So I loaded the whole 12B model onto one TPU v5e (16 GB of HBM, 819 GB/s) and timed token-by-token
decoding with every linear layer in one format. Through XLA, Part 2's format took 35.54 ms per
token at batch 1. int8 with one scale per output channel, the 8-bit format XLA already runs at
full speed and the one 4 bits has to beat to be worth it, took 20.66 ms. The 4-bit model, with
half of int8's weight bytes, decoded at 0.58x int8's speed.

This post is how I got it to 12.31 ms: a Pallas kernel that unpacks the 4-bit codes and applies
the block scales inside the chip's on-chip scratch memory, the two changes that sped it up, and the
benchmark that misled me on the way. Then what the online rotation costs on top, what
half the bytes buy in memory, and whether the group-128 blocks were worth keeping at all.

> **TL;DR: int4 group 128 for Gemma 4 12B on one TPU v5e, decode**
> - **Through XLA, Part 2's format is slower than int8:** 35.54 vs 20.66 ms per token at batch 1,
>   mostly because of the per-block scale and zero point.
> - **A fused Pallas kernel makes it 1.68x faster than int8** at batch 1 (12.31 ms) and 1.47x at
>   batch 8. At batch 1 that is the ratio of the bytes each step reads: the kernel reads HBM as fast
>   as int8 does.
> - **Unpack with the exponent trick:** OR each 4-bit code into the bits of the bfloat16 number 128.0
>   and the result is 128 + code, with no conversion instruction.
> - **The online rotation costs 1.1%** of a decode step at batch 1 and nothing measurable at batch 8.
> - **Half the bytes double the batch:** 4.8 GiB more HBM for the KV cache, 16 sequences at 8k
>   context instead of 8, 494 tokens/s instead of 258.

## What a decode step should cost

At batch 1, decoding one token reads every weight once and does two floating-point operations
per weight. A v5e moves 819 GB/s from HBM and multiplies at 197 TFLOP/s in bf16, so the step is
bound by memory by a wide margin: the time is about the bytes read divided by the bandwidth. I
counted those bytes for Gemma 4 12B. The linear layers hold 10.9 billion weights; the embedding,
which doubles as the output head, holds another 1.0 billion and stays in bf16 in every format here.
With int8 per channel a step reads 12.03 GiB. With int4 group 128, stored as my kernel stores it
(a bf16 scale and an 8-bit zero point per block), it reads 7.19 GiB. Both totals include the same
1.88 GiB bf16 head, which is why the ratio is 1.67 and not 2. That is the most int4 can gain over
int8 at equal bandwidth, and the number the rest of the post measures against.

XLA, the compiler behind JAX, gets nowhere near it, and most of its trouble is the block. With one
scale per output channel, the scale multiplies the finished output column and costs almost nothing:
the same int4 weights with per-channel scales decode in 16.47 ms at batch 8 through XLA, against
35.21 ms with group-128 blocks. With a scale and zero point every 128 rows, XLA either dequantizes
the weight to bf16 first and then multiplies, or runs one small matmul per block and scales each
partial result. I timed both on each layer shape, with the batch-1 input as is and padded to 8 rows,
and used the fastest per shape in the model. That is the 35.54 ms above.

How I measured: Gemma 4 12B-it in Tunix (Google's JAX library for LLM post-training, which
includes Gemma 4) with its sliding-window KV cache, the whole model resident on one v5e, every linear layer in one format, a 256-token prompt and 128 greedy tokens,
median of 3 runs after a warm-up (spread under 0.2%), jax 0.11.2. Speed depends on the format and
shapes, not on the code values, so the speed runs use round-to-nearest codes of the real weights.
The kernel reproduces the XLA path's outputs on the same codes: in full-sequence passes over
24,954 tokens of chat text, KL 0.0021 and 98.8% identical greedy tokens, about as close as the XLA
path is to a rebuild of itself (0.0018, 98.7%). The rotation's timing pairs, the per-shape tables,
the 8k runs and the checks are in the repo.

## A kernel that unpacks where the weights land

The fix for this on GPUs is known: Marlin and kernels like it fuse the unpacking and the scaling
into the matmul, so 4-bit codes travel from memory to the compute units and nothing larger ever
touches HBM. On a TPU the equivalent is a Pallas kernel. Pallas lets you write the inner loop
yourself: you say which block of the weight and the input each step of a grid loads into VMEM (the
TPU core's on-chip scratch memory), and the kernel body runs on that block with the vector unit
and the MXU (the matrix unit).

My kernel keeps the weights in HBM as 4-bit codes packed eight to a 32-bit word. Each grid step
loads one block of words, unpacks it in VMEM into bf16 numbers, and feeds it to the MXU. The scale
and zero point apply to each 128-row block's partial sum instead of to every weight: for a block,
the output gains s × dot(x, q) minus s × z × sum(x), where q are the codes, s the scale, z the zero
point and sum(x) the sum of the input over the block's 128 rows. The input is padded from 1 to 8
rows, the smallest row count a TPU vector register holds.

The first version unpacked the obvious way: shift and mask each code out of its word, convert it
to a float, then to bf16. The Pallas TPU documentation is plain that "the hardware generally only
supports elementwise computation using 32-bit types", so every code went through 32-bit integer
and float instructions before reaching the MXU. To compare versions quickly I timed each layer
shape alone, summed over the model's 48 layers. These sums run higher than the real decode step;
I used them to rank versions. On that per-matmul benchmark the first version
took about 29 ms per token: faster than XLA's fastest group-128 path (42 ms) and slower than int8
(23 ms).

## Build the float from bits, load whole inputs

**Unpack with the exponent trick.** A bfloat16 number has 7 mantissa bits. Between 128 and 256 its
spacing is exactly 1, so the bit pattern 0x4300 is 128.0 and 0x4300 OR q is 128 + q for any q from 0
to 15. A 32-bit word holds two bf16 values, so one AND, one OR and one shift pull two codes into
two finished bf16 numbers, read as bf16 with a bitcast that costs nothing. The extra 128 joins the
zero point: the kernel subtracts s × (z + 128) instead of s × z, computed once per block from the
stored 8-bit zero point.

<span class="only-light"><img src="/img/posts/20261226/p3_unpack.png" alt="A 32-bit word holds eight 4-bit codes, four in each 16-bit half. Masking the low 4 bits of each half and ORing in 0x4300 gives two bfloat16 numbers whose bits read 128.0 plus the code, so a bitcast turns two codes into 128 + code 0 and 128 + code 1 without any conversion instruction." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261226/p3_unpack-dark.png" alt="A 32-bit word holds eight 4-bit codes, four in each 16-bit half. Masking the low 4 bits of each half and ORing in 0x4300 gives two bfloat16 numbers whose bits read 128.0 plus the code, so a bitcast turns two codes into 128 + code 0 and 128 + code 1 without any conversion instruction." loading="lazy"></span>

The trick is old (GPU int4 kernels build fp16 values the same way). Here is the unpack on its own;
it runs on a CPU (I ran it with JAX 0.11.2):

```python
import jax
import jax.numpy as jnp

# One 32-bit word holding eight 4-bit codes, two per 16-bit half at each shift.
codes = jnp.array([7, 3, 15, 0, 9, 1, 4, 12], jnp.uint32)
word = jnp.uint32(0)
for i, c in enumerate(codes):
    j, half = divmod(i, 2)                      # code i sits at shift 4*j in half `half`
    word = word | (c << (4 * j + 16 * half))

for j in range(4):
    h = ((word >> (4 * j)) & 0x000F000F) | 0x43004300   # two codes into the mantissa of bf16 128.0
    v = jax.lax.bitcast_convert_type(h, jnp.bfloat16)   # [128 + q_low, 128 + q_high]
    print(v, v - 128)
```

It prints `[135 131] [7 3]`, then 15 and 0, 9 and 1, 4 and 12: the codes back, with no conversion
instruction. In the kernel the same lines run on whole blocks with `pltpu.bitcast`. On the
per-matmul benchmark this took the model sum from about 29 to 24.4 ms.

**Fewer, larger grid steps.** The first version cut every weight into blocks of 1024 by 2048, so
a layer took several grid steps along its input dimension, each with its own loads and bookkeeping.
Larger blocks were held back by the scales: Pallas wants each block of an array to have a multiple
of 8 rows (or all of them), and with one scale row per 128 weight rows, a block of 3,840 weight rows
needs 30 scale rows, which is neither. I reshaped the scale array so that each grid step's scales
form their own slab, loaded whole, so the rule no longer applies to them and any block size fits.
Then each step could take 3,840 or 4,096 input rows: the whole input for the attention layers
(the model's hidden size is 3,840), a half or a quarter for the two widest (8,192 and 15,360). The benchmark sum fell to 21.0 ms, 1.12x int8.

## A benchmark that saw a wall

Then the gains stopped. Swapping the operands, so the weight block streams through the MXU as the
left side, was slower on every shape. Storing the zero point in 8 bits, as Part 2's recipe does,
and forming s × (z + 128) in the kernel gained less than the 8% by which timings of one version
vary from process to process; I kept it. I had set a stop rule before starting: two steps in a row
with no measurable gain end the search. It ended there, with the final kernel at 1.10x int8 on the
benchmark.

At that point the benchmark told a discouraging story: 1.10x int8, against an ideal of 1.67x. A
diagnostic run that timed the unpack alone and, separately, the matmuls on an already unpacked
block said the matmul itself took longer than reading the 4-bit bytes would. I wrote in my notes that the MXU was
the wall at batch 1 to 8, and that only a different kind of kernel, one that skips the matrix unit,
could go further.

Then I put the kernel into the whole model.

<span class="only-light"><img src="/img/posts/20261226/p3_decode.png" alt="Decode time per token at batch 1 for Gemma 4 12B on one TPU v5e: int4 group 128 through XLA 35.54 ms (0.58x int8), int8 per channel 20.66 ms, int4 group 128 through the Pallas kernel 12.31 ms (1.68x int8, about the ratio of the bytes each reads), and 12.45 ms with Part 2's online rotation." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261226/p3_decode-dark.png" alt="Decode time per token at batch 1 for Gemma 4 12B on one TPU v5e: int4 group 128 through XLA 35.54 ms (0.58x int8), int8 per channel 20.66 ms, int4 group 128 through the Pallas kernel 12.31 ms (1.68x int8, about the ratio of the bytes each reads), and 12.45 ms with Part 2's online rotation." loading="lazy"></span>

12.31 ms per token at batch 1, 1.68x int8: the bytes ratio of 1.67, within half a percent. Both models
read about 626 GB/s of weights in a decode step, 77% of the chip's 819, so the kernel was not
stuck on the MXU at all; it was reading HBM as fast as XLA's int8 matmul does. The microbenchmark
had priced both too slow, the kernel far more so: its sum for the kernel's matmuls alone (21.0 ms)
was 70% above the kernel's whole decode step, attention and output head included. The gain over
int8 it projected, 10%, was a seventh of the real 68%.

Why the standalone timings are so far off for the kernel is still an open question in the repo.
What I know is which number to trust: the two changes above won on the benchmark, but how much each
was worth in the model I can only say for the end point. The "MXU wall" went out of my notes.

The full results, at batch 1 and 8, with the HBM each model occupies after loading:

| format | batch 1, ms/token | batch 8, ms/token | HBM, GiB |
|---|---:|---:|---:|
| int8 per channel, XLA | 20.66 | 24.60 | 12.04 |
| int4 group 128, XLA | 35.54 | 35.21 | 7.29 |
| int4 group 128, kernel | 12.31 | 16.75 | 7.21 |
| int4 group 128, kernel + rotation (Part 2's recipe) | 12.45 | 16.69 | 7.22 |

At batch 8 the kernel is 1.47x int8. Both models take about 4 ms longer per step there than at
batch 1, more than the extra cache reads account for, so the ratio falls below the bytes.

## The rotation's bill

Part 2's recipe rotates four inputs per layer at every step (the attention input, the attention
output projection's input, the MLP input and the down projection's input), each with a block
Hadamard transform. I had planned to fuse the rotation into the kernel's first step if it cost
more than 5% of a decode step. Run as its own operation, it cost 1.1% at batch 1 and nothing
measurable at batch 8. It stays a separate op. The recipe from Part 2 runs at 12.45 ms per token, 1.66x int8.

## What half the bytes buy in memory

The kernel model occupies 7.21 GiB of HBM after loading against int8's 12.04: 4.8 GiB more for the
KV cache, the per-sequence memory of attention. Gemma 4 12B keeps most of it small: 40 of its 48
layers attend over a sliding window of 1,024 tokens, so only the 8 global layers grow with the
context. At 8k context int8 fits 8 sequences at once and decodes 258 tokens/s; the kernel fits 16
and decodes 494 tokens/s, 1.9x.

## Were the blocks worth keeping?

With one scale per output column and no blocks, XLA alone already decodes int4 in 16.47 ms at
batch 8, as fast as my kernel with blocks. So I ran Part 2's method, GPTQ with the Hadamard
rotation, at per-channel scales and measured it the way Part 2 did, by the KL divergence of the
model's next-token distribution from bf16 on chat text: 0.064, against 0.046 at group 128, 40%
further from bf16 and outside the recipe's confidence interval. Through the kernel, per channel is
only 1.5% faster than group 128 (12.12 vs 12.31 ms at batch 1). The blocks cost almost nothing once
the kernel handles them, and they keep Part 2's quality.

## What int4 buys on a v5e

Part 2's format goes from 0.58x int8 through XLA to 1.68x with the kernel, which is where the
bytes say it should be. The rotation adds 1%, the group-128 blocks add almost nothing, and the
memory saved doubles the batch at 8k. Three things I would do again:

- **Time the whole model before trusting a matmul benchmark.** Mine projected 1.10x for a kernel
  that runs at 1.68x, and pointed at a wall that wasn't there.
- **Apply block scales to partial sums, not to weights.** One multiply per 128-row block, and the
  zero point as one input sum per block, keep the unpacked weights untouched on their way to the MXU.
- **On a 32-bit vector unit, build the float from bits.** OR the code into the mantissa of a
  constant and subtract the constant later, where it is free.

Every decode time, memory figure and KL value here is measured on the whole model. What this does
not cover: prefill speed, other models and other TPU generations.

The code and the commands to rerun every number are in
[the repo](https://github.com/bzantium/gemma-qwix-v5e#part-3-a-4-bit-decode-kernel).

## Further reading

- [Pallas TPU details](https://docs.jax.dev/en/latest/pallas/tpu/details.html) (what the TPU vector unit computes, block alignment)
- [Pallas TPU matmul guide](https://docs.jax.dev/en/latest/pallas/tpu/matmul.html)
- [MARLIN: Mixed-Precision Auto-Regressive Parallel Inference on Large Language Models](https://arxiv.org/abs/2408.11743)
- [QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs](https://arxiv.org/abs/2404.00456)
