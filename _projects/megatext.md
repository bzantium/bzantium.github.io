---
title: MegaText
slug: megatext
description: A JAX framework for pre-training language models on TPUs.
related:
  - { label: "GDN speed and memory optimization (MegaText #25)", url: "https://github.com/bzantium/megatext/pull/25", note: "61.6 to 84.5 TFLOP/s per device" }
  - { label: "My MaxText and Grain contributions", url: "/projects/#open-source-contributions" }
---

MegaText is a pre-training framework for large language models on TPUs, built on JAX. It started as a fork of Google's [MaxText](https://github.com/AI-Hypercomputer/maxtext) and takes its data pipeline design from NVIDIA's Megatron-LM. The fork drops everything outside pre-training (post-training, the inference server, benchmarks and older conversion code, about a million lines in all) and keeps a smaller codebase built around one job: training a model from scratch, fast.

## What is in it

- **Models.** Templates for Qwen3, Qwen3-MoE, Qwen3 with sliding-window attention, Qwen3-Next (dense and MoE), Llama 3, DeepSeek (MLA with MoE), Gemma 4 (dense and MoE) and gpt-oss.
- **Data.** Memory-mapped, ArrayRecord and synthetic datasets, read through Grain with one loader per host, and blended Megatron-style from a list of weights and paths. Document indices are cached, including on Google Cloud Storage.
- **Sequence packing in C++.** Two index builders written in C++: greedy concatenation, as Megatron-LM does it, and best-fit bin packing. Best-fit sorts documents by what is left after filling whole sequences, then places each one into the fullest sequence it still fits, using a segment tree over the free space to find that sequence in logarithmic time. It indexes 19 million documents in about 7 seconds.
- **Optimizers and schedules.** AdamW, Muon (with Polar Express coefficients) and SGD, with constant, cosine and Warmup-Stable-Decay learning-rate schedules.
- **Autotune.** A search that maximizes throughput over rematerialization policy, per-device batch size and attention block size, or over the split between tensor and FSDP parallelism. It stops early on out-of-memory and reports the trade-off between memory and speed.
- **Checkpoint conversion.** Two-way conversion between Hugging Face and MegaText for Qwen3 (dense, sliding-window, MoE and Next), Llama, DeepSeek-V3, Gemma 4 and gpt-oss.
- **One-command GKE deployment.** A single command builds the image, fills in a job template and submits it with xpk, with options for a five-step smoke run and a dry run.

## Making it fast

For reference, dense Qwen3 ran at 111 TFLOP/s per device on a TPU v5e-256 after the restructuring ([#9](https://github.com/bzantium/megatext/pull/9)). Most of the performance work since went into Qwen3-Next, whose Gated DeltaNet (GDN) layers have no ready-made TPU kernel. Each row starts from that PR's own measured baseline:

| Change | Throughput per device | PR |
| --- | ---: | --- |
| A Pallas kernel for GDN | 5.7 to 59.3 TFLOP/s | [#24](https://github.com/bzantium/megatext/pull/24) |
| Blockwise triangular inversion, a single-expert fast path, sharding GDN over heads | 61.6 to 84.5 TFLOP/s (+37%) | [#25](https://github.com/bzantium/megatext/pull/25) |
| Batching heads in each kernel grid cell | 85.8 to 87.4 TFLOP/s | [#26](https://github.com/bzantium/megatext/pull/26) |

With the GDN kernel, a Qwen3-Next step ran about 7.6% faster than MaxText's own implementation of the same configuration. The largest single change in #25 replaced a triangular solve, 19% of each step, with a blockwise inversion built from full-width matrix multiplies. Separate memory work made 16K-token sequences fit. The changes in #25 were each checked against the reference implementation, on loss curves and on forward and backward tensors.

## Testing

The repository has about 580 unit and integration tests, run with `make test`.
