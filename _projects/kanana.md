---
title: Kanana
slug: kanana
description: Kakao's bilingual Korean-English language models, from TPU pre-training to an open MoE and the small models inside KakaoTalk.
related:
  - { label: "Kanana: Compute-efficient Bilingual Language Models", url: "https://arxiv.org/abs/2502.18934", note: "technical report, 2025" }
  - { label: "Kakao's journey with JAX and Cloud TPUs", url: "https://cloud.google.com/blog/products/infrastructure-modernization/kakaos-journey-with-jax-and-cloud-tpus", note: "Google Cloud Blog, co-author" }
  - { label: "Kanana LLM from scratch: pre-training", url: "https://tech.kakao.com/posts/661", note: "Kakao tech blog, Korean" }
  - { label: "Kanana Nano: small models by pruning and distillation", url: "https://tech.kakao.com/posts/682", note: "Kakao tech blog, Korean" }
  - { label: "Developing Kanana 1.5", url: "https://tech.kakao.com/posts/707", note: "Kakao tech blog, Korean, co-author" }
  - { label: "Kanana-2 open-source release", url: "https://tech.kakao.com/posts/804", note: "Kakao tech blog, Korean" }
  - { label: "Kanana-2 development: pre-training and post-training", url: "https://tech.kakao.com/posts/807", note: "Kakao tech blog, Korean, two parts" }
  - { label: "Smaller, stronger Kanana SLMs", url: "https://tech.kakao.com/posts/826", note: "Kakao tech blog, Korean, co-author" }
  - { label: "You Only Train Once: Building Kanana SLMs More Efficiently", url: "https://if.kakao.com/2026/session?sessionId=91", note: "if(kakao) 2026 talk" }
  - { label: "Talks on JAX and Cloud TPUs at Google Cloud Next 2025 and 2026", url: "/talks/" }
---

Kanana is Kakao's family of bilingual Korean-English language models. I worked on it from August 2023 to November 2026: pre-training on GPUs and TPUs, the small models, post-training and the infrastructure underneath. Kakao writes up each release on its [tech blog](https://tech.kakao.com), and I co-wrote a few of them.

## The family at a glance

| Release | Models | Notes |
| --- | --- | --- |
| Kanana-1, Nov 2024 | Flag 32.5B, Essence 9.8B, Nano 2.1B | Nano 2.1B base, instruct and embedding open-sourced in Feb 2025 with the technical report |
| Kanana 1.5, May 2025 | 8B, 2.1B | Apache 2.0; 32K context in training, 128K with YaRN at inference |
| Kanana-1.5-15.7B-A3B, Jul 2025 | MoE upcycled from a dense model | 64 experts, 8 active |
| Kanana-2, Dec 2025 and Jan 2026 | 30B-A3B: Base, Mid, Instruct, Thinking | MoE with MLA; 128 experts, 6 routed and 2 shared; 32K context; six languages |
| Kanana-2 SLM, Jul 2026 | 3B and 1.3B, base and instruct | Pruned and distilled; a 0.9B model was also developed but not released; 1.3B uses sliding-window attention |

Kakao reports that Kanana-2 30B-A3B performs at the level of Qwen3-30B-A3B-2507 overall, with more than 3× better multi-turn tool calling than Kanana-1.5-32.5B.

## What I worked on

### Pre-training on GPUs and TPUs

- **Kanana-1.** I am listed among the pre-training and adaptation contributors of the [technical report](https://arxiv.org/abs/2502.18934). I co-led pre-training on Megatron-LM with depth up-scaling (8B to 9.8B, and 26.8B to 32.5B), pruning and distillation. The 32.5B model rivaled Llama-3.1-70B and Qwen2.5-32B on Korean benchmarks with 3.2T training tokens, against 13 to 18T for those models. The report puts the savings from depth up-scaling at about 11% of total compute, and pruning plus distillation needed roughly a tenth of the data of training from scratch.
- **Moving to TPUs.** I built Kakao's training stack on JAX, MaxText and Grain, scaled it to 768 TPU chips and led the move from v5e to v6e (Trillium), which Kakao reports gave 2.7× the throughput. On TPU, the stack reproduced our 2.1B dense model and the 8B to 9.8B up-scaling, and trained a 13.4B MoE with 2.3B active parameters. Multi-source data blending went upstream to MaxText ([#1801](https://github.com/AI-Hypercomputer/maxtext/pull/1801)). We wrote this up with Google in [Kakao's journey with JAX and Cloud TPUs](https://cloud.google.com/blog/products/infrastructure-modernization/kakaos-journey-with-jax-and-cloud-tpus).
- **Kanana 1.5.** Synthetic data and continued pre-training improved HumanEval+ by 1.2× and MATH by 1.8× over Kanana-8B. Training extended the context from 8K to 32K, and YaRN takes it to 128K at inference.
- **Tokenizer.** I trained Kanana-2's 128K multilingual tokenizer from scratch. It tokenizes Korean 1.46× more efficiently than Kanana-1.5's and 1.59× more efficiently than Qwen3's.

### Small models

I led small-model development from Kanana-1 Nano to the Kanana-2 SLMs, including the on-device Instruct models that run in KakaoTalk.

- **Nano 2.1B**, built with pruning and distillation, is about a quarter of the size of Essence 9.8B and keeps 93% of its Korean performance.
- **Kanana-2 SLMs.** The 3B base model was pre-trained on TPU v5e with a MaxText-based framework, on 7.5T and then 2T tokens with the Muon optimizer. Smaller models come from it in a cascade, 3B to 2B to 1.3B to 0.9B, using PCA-based width pruning and 300B tokens of distillation per stage, with Kanana-2 30B-A3B Instruct as the teacher. Elastic training goes further: the smaller sizes are nested inside the 3B model and distilled together, so one run yields a family of dense models. That was the subject of my [if(kakao) 2026 talk](https://if.kakao.com/2026/session?sessionId=91).
- **Sliding-window attention** in the 1.3B model (three sliding layers with a 1,024-token window for every full-attention layer) cuts its KV cache by 72.7% at 32K context, from 4,096 to 1,120 MiB.
- **Embedding.** I built a production embedding model from Nano 2.1B with LLM2Vec. It outperformed Llama-3.2-3B and Qwen2.5-3B on Korean retrieval.

### Post-training, inference and RL infrastructure

- **Kanana-2.6 30B-A3B.** For this later version of the Kanana-2 MoE, I contributed to post-training a hybrid thinking model that switches between thinking and non-thinking modes: SFT and RL for domain experts in chat, instruction following, code, math and tool use, then multi-teacher on-policy distillation to merge them into one model.
- **Inference and rollouts.** Kanana-2 30B-A3B uses the DeepSeek-V3 architecture. I led its inference optimization on Blackwell GPUs: custom FlashMLA kernels gave about 2×, and speculative decoding with a DFlash2-based draft model more than 4× overall, in evaluation and in RL rollout generation through vLLM.
- **RL training.** I adapted NVIDIA NeMo RL to Kakao's GPU clusters, connecting Megatron training and vLLM rollouts through Kanana model bridges, inference plug-ins and optimized kernels, and set the GPU split between the policy, rollout, teacher and judge models.
- **Evaluation.** I built an evaluation framework on NeMo Skills with reusable recipes and Korean benchmarks. It overlaps generation with judging, runs across nodes, recovers from failures and resumes partial results.
