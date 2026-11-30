---
title: Gemma 4 MoE on TPU
slug: gemma4-moe-tpu
description: Serving Gemma 4 26B-A4B on Cloud TPU v6e with vLLM-TorchTPU, for the TorchTPU Sprint.
related:
  - { label: "The Bottleneck Wasn't the Experts", url: "/posts/gemma4-moe-tpu/", note: "the full write-up" }
  - { label: "vLLM-TorchTPU #3864: load the Gemma 4 MTP drafter's LM head", url: "https://github.com/vllm-project/vllm-torchtpu/pull/3864", note: "open" }
  - { label: "vLLM-TorchTPU #3871: separate the MoE weight layout from requantization", url: "https://github.com/vllm-project/vllm-torchtpu/pull/3871", note: "open" }
  - { label: "vLLM-TorchTPU #3872: load W8A8 INT8 checkpoints natively", url: "https://github.com/vllm-project/vllm-torchtpu/pull/3872", note: "open" }
  - { label: "vLLM-TorchTPU #3878: chunked v6e decode attention; skip KV before the sliding window", url: "https://github.com/vllm-project/vllm-torchtpu/pull/3878", note: "open" }
---

For Google's TorchTPU Sprint 2026, I spent a week serving Gemma 4 26B-A4B on a single Cloud TPU v6e-4 with vLLM-TorchTPU, and traced where each decode step really spent its time. Gemma 4 26B-A4B is a mixture-of-experts model: 26B parameters, of which each token uses about 4B, routed to 8 of 128 experts. The obvious place to look for speed was the experts. The two biggest wins came from elsewhere. The [repository](https://github.com/bzantium/gemma4-moe-tpu) holds the patches, the benchmark scripts and every result, and [the blog post](/posts/gemma4-moe-tpu/) tells the story in order.

## Setup

- **Hardware.** One TPU v6e-4 host: four chips with 32 GB of HBM each.
- **Software.** vllm-torchtpu 0.33.0 on Python 3.12, measured with `vllm bench serve`.
- **Workloads.** Random prompts of 256 input and 128 output tokens, and ShareGPT conversations, at 1, 8, 32 and 64 concurrent requests with Gemma's default sampling.
- **Method.** vLLM-TorchTPU compiles one program per batch shape, and a cold first pass understated throughput by up to 41%, so every configuration ran twice and I report the warm pass.
- **Layout.** Tensor parallelism over four chips plus expert parallelism (TP=4 + EP) was 4 to 9% faster than plain TP=4, because whole experts fill the v6e matrix unit's 256-wide tiles better than quarter slices.

## What I found

**FP8 is the slow format on v6e.** On GPUs, FP8 is the default way to serve fast. The v6e matrix unit multiplies BF16 and INT8 but has no FP8 mode, so the FP8 checkpoint was converted on every step. Output tokens/s on random prompts:

| Weights | 1 | 8 | 32 | 64 |
| --- | ---: | ---: | ---: | ---: |
| FP8 | 108 | 741 | 1,813 | 2,336 |
| BF16 | 152 | 990 | 2,228 | 2,810 |
| INT8 (W8A8) | 214 | 1,321 | 2,659 | 3,152 |

INT8 scored 96.21% on GSM8K, against 96.66% for BF16 and 96.59% for FP8.

**A drafter that accepted nothing.** Gemma 4 ships a small multi-token-prediction (MTP) drafter for speculative decoding. It accepted zero tokens: the loader hands the drafter the target's embedding table and skips the drafter's own copy, and that also threw away the drafter's LM head, which is tied to it. With the head loaded, the target accepted 77 to 93% of its drafts on ShareGPT.

**Half the step was masked attention.** At 64 requests, attention took 52% of each decode step. The kernel computed every short sequence as one 8,192-token block (the block grew with `--max-model-len`), so a 300-token sequence was 96% masked. Computing in 512-token blocks, while still copying KV in large blocks, cut attention from 8.8 to 1.7 ms per step and raised throughput at 64 requests by 58% for INT8. A follow-up change starts sliding-window layers at the window instead of masking everything before it: 3 to 10% faster with long prompts.

**Smaller wins.** Skipping padded tokens in the MoE layers (+36% at one request), an exact top-k sampler (+9% at 64), and draft lengths of 1, 3 or 7 tokens, which fill vLLM-TorchTPU's token buckets exactly.

## Results

On ShareGPT, on the same four chips:

| Configuration | 1 | 8 | 32 | 64 |
| --- | ---: | ---: | ---: | ---: |
| Stock: FP8, TP=4 + EP | 108 | 607 | 1,336 | 2,025 |
| INT8, attention fix, padded-token skip, top-k sampler | 284 | 1,532 | 3,231 | 4,698 |
| Same, plus MTP with 3 draft tokens | 396 | 2,240 | 4,599 | 5,332 |
| Same, plus MTP with 7 draft tokens | 559 | 2,836 | 4,780 | 5,346 |

That is 5.2× at one request and 2.6× at 64. GSM8K stayed at 96.2 to 96.4%.

## Upstream

I sent four changes to vLLM-TorchTPU, listed below. They are open pull requests; until they are released, the repository's three patch scripts apply the same fixes to an installed vllm-torchtpu.
