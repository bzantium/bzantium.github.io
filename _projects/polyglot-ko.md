---
title: Polyglot-Ko
slug: polyglot-ko
description: Open-source Korean language models up to 12.8B parameters, built with the EleutherAI community.
related:
  - { label: "A Technical Report for Polyglot-Ko: Open-Source Large-Scale Korean Language Models", url: "https://arxiv.org/abs/2306.02254", note: "paper, 2023" }
  - { label: "OSLO tensor parallelism pull requests", url: "/projects/#open-source-contributions" }
---

Polyglot-Ko is a family of open-source Korean language models from EleutherAI, released at 1.3B, 3.8B, 5.8B and 12.8B parameters. The goal was to widen access to open Korean language models.

## What I did

- **Co-led pre-training and the public release**, up to the 12.8B model trained on a 256-GPU A100 cluster. I volunteered with EleutherAI while working at SK Telecom.
- **Built the distributed training pieces in OSLO**, EleutherAI's framework for large-scale training: 1D, 2D and 3D tensor parallelism, tensor sequence parallelism, and vocab-parallel cross entropy across the tensor-parallel modes.

## Models

| Model | Parameters |
| --- | ---: |
| [polyglot-ko-1.3b](https://huggingface.co/EleutherAI/polyglot-ko-1.3b) | 1.3B |
| [polyglot-ko-3.8b](https://huggingface.co/EleutherAI/polyglot-ko-3.8b) | 3.8B |
| [polyglot-ko-5.8b](https://huggingface.co/EleutherAI/polyglot-ko-5.8b) | 5.8B |
| [polyglot-ko-12.8b](https://huggingface.co/EleutherAI/polyglot-ko-12.8b) | 12.8B |
