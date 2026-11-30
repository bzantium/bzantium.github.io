---
title: Polyglot-Ko
slug: polyglot-ko
description: Open-source Korean language models up to 12.8B parameters, built with the EleutherAI community.
related:
  - { label: "A Technical Report for Polyglot-Ko: Open-Source Large-Scale Korean Language Models", url: "https://arxiv.org/abs/2306.02254", note: "paper, 2023" }
  - { label: "EleutherAI/polyglot", url: "https://github.com/EleutherAI/polyglot", note: "GitHub" }
  - { label: "EleutherAI/oslo", url: "https://github.com/EleutherAI/oslo", note: "GitHub" }
  - { label: "My OSLO pull requests", url: "/projects/#open-source-contributions" }
---

Polyglot-Ko is a family of open-source Korean language models from [EleutherAI](https://www.eleuther.ai), released in 2022 at 1.3B, 3.8B, 5.8B and 12.8B parameters under Apache 2.0. The [technical report](https://arxiv.org/abs/2306.02254), published in June 2023, describes the 12.8B model as the largest publicly available Korean model suitable for commercial use at the time. I volunteered with EleutherAI from March 2022 to August 2023, alongside my work at SK Telecom, and I am one of the report's equal-contribution authors.

## What I did

- **Everything in the report except data collection.** I worked on the preprocessing, the tokenizer, the training of each model, the evaluation and the release.
- **Distributed training in OSLO**, EleutherAI's framework for large-scale training: 1D, 2D and 3D tensor parallelism, tensor sequence parallelism and vocab-parallel cross entropy. That came to 85 commits, the fourth most of any contributor.

## Data and tokenizer

- **Data.** 1.2TB of Korean text collected with [TUNiB](https://tunib.ai), cleaned to 863GB. Blog posts make up most of it (682GB), followed by news (87GB), the Modu corpus (26GB), patents, Q&A, comments, fiction and Korean Wikipedia.
- **Cleaning.** Preprocessing removed empty and very short text, extra whitespace, leftover HTML, broken code, repeated characters and exact duplicates, and masked personal information (account, resident registration and phone numbers) with special tokens.
- **Tokenizer.** A byte-level BPE tokenizer that respects Korean morpheme boundaries, built with MeCab, with a vocabulary of 30,003 tokens. All four models share it.

## Models and training

All four models were trained with EleutherAI's [GPT-NeoX](https://github.com/EleutherAI/gpt-neox) on 256 A100 GPUs (32 nodes of 8) provided by Stability AI, with a 2,048-token context and rotary position embeddings.

| Model | Layers | Hidden size | Heads | Training tokens | Steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1.3B](https://huggingface.co/EleutherAI/polyglot-ko-1.3b) | 24 | 2,048 | 16 | 213B | 102,000 |
| [3.8B](https://huggingface.co/EleutherAI/polyglot-ko-3.8b) | 32 | 3,072 | 24 | 219B | 105,000 |
| [5.8B](https://huggingface.co/EleutherAI/polyglot-ko-5.8b) | 28 | 4,096 | 16 | 172B | 320,000 |
| [12.8B](https://huggingface.co/EleutherAI/polyglot-ko-12.8b) | 40 | 5,120 | 40 | 167B | 301,000 |

The larger models needed model parallelism, and the 12.8B model kept its batch size through gradient accumulation. The 1.3B and 3.8B runs hit a sharp loss drop near the end of the first epoch, after which generation degraded into repeated tokens, so we kept the checkpoints from before that point.

## Evaluation

We evaluated on KOBEST with a Korean branch of the LM Evaluation Harness, against KoGPT-6B, ko-gpt-trinity-1.2B and XGLM-7.5B. The 12.8B model's F1 scores, from 0-shot to 50-shot:

| Task | 0-shot | 5-shot | 10-shot | 50-shot |
| --- | ---: | ---: | ---: | ---: |
| COPA | 0.794 | 0.811 | 0.804 | 0.837 |
| HellaSwag | 0.595 | 0.631 | 0.610 | 0.612 |
| BoolQ | 0.482 | 0.604 | 0.629 | 0.645 |
| SentiNeg | 0.912 | 0.902 | 0.934 | 0.972 |

KoGPT-6B was the strongest of the other models and led on BoolQ at 0-shot. Every model stayed near chance on WiC.
