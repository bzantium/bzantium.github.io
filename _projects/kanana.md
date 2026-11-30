---
title: Kanana
slug: kanana
description: Kakao's bilingual Korean-English language models, from TPU pre-training to an open MoE and the small models inside KakaoTalk.
related:
  - { label: "Kanana: Compute-efficient Bilingual Language Models", url: "https://arxiv.org/abs/2502.18934", note: "paper, 2025" }
  - { label: "Kakao's journey with JAX and Cloud TPUs", url: "https://cloud.google.com/blog/products/infrastructure-modernization/kakaos-journey-with-jax-and-cloud-tpus", note: "Google Cloud Blog" }
  - { label: "You Only Train Once: Building Kanana SLMs More Efficiently", url: "https://if.kakao.com/2026/session?sessionId=91", note: "if(kakao) 2026" }
  - { label: "Talks on JAX and Cloud TPUs at Google Cloud Next 2025 and 2026", url: "/talks/" }
---

Kanana is Kakao's family of bilingual Korean-English language models. I worked on it for a little over three years, from pre-training on GPUs and TPUs to post-training, small models and the infrastructure underneath.

## Kanana-2

**An open MoE.** Kanana-2 30B-A3B is a mixture-of-experts model with about 3B active parameters, released as Base, Mid, Instruct and Thinking checkpoints. I contributed to post-training a hybrid thinking model that switches between thinking and non-thinking modes: SFT and RL for domain experts in chat, instruction following, code, math and tool use, then multi-teacher on-policy distillation (MOPD) to merge their skills into one model.

**Small models.** I led the Kanana-2 small models, a 3B, 1.3B and 0.9B family built with pruning and distillation, including the on-device Instruct models that power KakaoTalk, trained with multi-domain RL. Hybrid sliding-window attention cut the 1.3B model's KV cache memory by 72.7% at 32K context, compared with full attention.

**Tokenizer.** I trained Kanana-2's 128K multilingual tokenizer from scratch. It tokenizes Korean 1.46× more efficiently than Kanana-1.5's and 1.59× more efficiently than Qwen3's.

**Inference and RL rollouts.** I led inference optimization for the DeepSeek-V3-based models on Blackwell GPUs. Custom FlashMLA kernels gave about 2×, and speculative decoding with a DFlash2-based draft model more than 4× overall, in both evaluation and RL rollout generation through vLLM.

## Pre-training on GPUs and TPUs

- Co-led Kanana pre-training on Megatron-LM with depth up-scaling, pruning and distillation. The 32.5B model rivaled Llama-3.1-70B and Qwen2.5-32B on Korean benchmarks with 3.2T training tokens, against 13 to 18T for those models.
- Built Kakao's MaxText and Grain stack, scaled it to 768 TPU chips, and led the move from TPU v5e to v6e.
- For Kanana-1.5, synthetic data and continued pre-training improved HumanEval+ by 1.2× and MATH by 1.8× over Kanana-8B, and YaRN extended the context to 32K in training and 128K at inference.

## Training and evaluation infrastructure

- Adapted NVIDIA NeMo RL to Kakao's GPU clusters, connecting Megatron training and vLLM rollouts through Kanana model bridges, inference plug-ins and optimized kernels.
- Built an evaluation framework on NeMo Skills with reusable recipes and Korean benchmarks, with multi-node runs, failure recovery and resumable results.
- Built a production embedding model from Kanana Nano 2.1B with LLM2Vec, which outperformed Llama-3.2-3B and Qwen2.5-3B on Korean retrieval.
