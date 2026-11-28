---
title: "Serving a 26B MoE on Cloud TPU v6e"
subtitle: "Expert parallelism and multi-token prediction with vLLM-TorchTPU"
description: "Gemma 4 26B-A4B on TPU v6e-4 and v6e-8: why expert parallelism beats tensor parallelism for small experts, why the best MTP draft length falls with load, and what four versus eight chips buys."
date: 2026-11-30 09:00:00 +0900
image: /img/posts/20261130/cover.png
image_alt: "Eight TPU chips holding experts, next to the measured TP=8 + EP throughput line"
tags: [TPU, vLLM, MoE, Speculative Decoding, TorchTPU]
---
Gemma 4 26B-A4B is a mixture-of-experts (MoE) model with 26B parameters, of which about 4B
are active per token. That makes it cheap to decode and awkward to place: the expert weights
dominate memory, but each token only touches a few experts.

We served it on Cloud TPU v6e (Trillium) with vLLM-TorchTPU and measured the three choices
that moved throughput most:
- how to split the model across chips;
- whether multi-token prediction (MTP) pays off;
- whether to use four chips or eight.

The scripts, raw results and step-by-step setup are in the companion repo,
[bzantium/torchtpu-moe-serving](https://github.com/bzantium/torchtpu-moe-serving), so you can rerun any table here.

<span class="only-light"><img src="/img/posts/20261130/layouts_v6e8.png" alt="TP=8 + EP leads at every concurrency on v6e-8" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/layouts_v6e8-dark.png" alt="TP=8 + EP leads at every concurrency on v6e-8" loading="lazy"></span>

## TL;DR

- **Turn on expert parallelism.** TP + EP was the fastest layout on both slices, 17-40% faster
  than TP alone on v6e-8. Data parallelism lost everywhere.
- **Use multi-token prediction, and pick the draft length by load.** Once a drafter bug was fixed,
  MTP won at every load on v6e-4: 4 drafts for one request (2.1x), 1 draft at 64 requests (+18%).
  On real chat text (ShareGPT) the gain at 64 requests was +51%.
- **v6e-4 does more per chip, v6e-8 is faster.** Twice the chips gave 1.36-1.45x the throughput.

## Setup

| | |
|---|---|
| Hardware | Cloud TPU v6e-4 and v6e-8 (single host each) |
| Software | vllm-torchtpu 0.33.0, torch 2.13.0, torch_tpu 0.2.0, jax 0.11.2, libtpu 0.0.50 |
| Model | `RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic`: FP8 weights, FP8 KV cache, `--max-model-len 8192` |
| MTP drafter | `google/gemma-4-26B-A4B-it-assistant` |
| Workload | `vllm bench serve`, 256-token random prompts, 128 output tokens, prefix caching off |
| Sampling | Model defaults: temperature 1.0, top-k 64, top-p 0.95 (not greedy) |
| Concurrency | 1, 8, 32 and 64 requests |
| Metrics | Output tokens/s; median and p99 time to first token (TTFT) and time per output token (TPOT) |

Each concurrency sweep ran twice on the same server, and we report the second pass (see
[Try it yourself](#try-it-yourself) for why). Every number in this post, including p99 latencies
and the raw `vllm bench serve` JSON, is in the [results folder](https://github.com/bzantium/torchtpu-moe-serving/tree/main/results) of the
companion repo.

## 1. Which parallel layout?

vLLM has three ways to spread a model over chips:
- **Tensor parallelism (TP):** every chip holds a slice of every weight.
- **Expert parallelism (EP):** whole experts are distributed across the chips, and tokens are
  routed to them.
- **Data parallelism (DP):** independent replicas, each serving its own requests.

On v6e-8, output tokens/s:

| Layout | c=1 | c=8 | c=32 | c=64 |
|---|---:|---:|---:|---:|
| TP=8 | 112 | 772 | 2,080 | 2,719 |
| **TP=8 + EP** | **157** | **1,075** | **2,492** | **3,186** |
| DP=2 x TP=4 + EP | 77 | 730 | 1,886 | 2,812 |
| DP=4 x TP=2 + EP | *pending* | | | |
| DP=8 + EP | *pending* | | | |

EP added 40% at one request and 17% at 64.

**Why EP wins: expert shapes versus the MXU.** Each Gemma 4 26B-A4B layer routes every token to
8 of 128 experts, and each expert is small: its intermediate size is 704.
- **TP:** each chip holds a slice of every expert, so at TP=8 an expert matmul is only 88
  columns wide, and 176 at TP=4.
- **The v6e MXU:** each matrix unit is 256x256
  ([TPU v6e architecture](https://docs.cloud.google.com/tpu/docs/v6e)), and XLA pads smaller
  dimensions up to the tile. An 88-wide slice fills about a third of the tile.
- **EP:** each chip computes whole 704-wide experts for the tokens routed to it, which fills
  the tile almost three times over.
- **As batches grow:** more tokens per expert give the other dimension of the matmul more work,
  and the gap narrows from 40% to 17%.

This is our reading of the numbers, not a profile.

On v6e, EP fails at startup unless the SparseCore MoE kernel is turned off. The error is
`num_row_partitions=16 must be <= num_simd_lanes=8`. Set `USE_MOE_SPARSE_CORE=0` to use the
TensorCore path, which every EP number here uses.

DP lost at every concurrency. Decoding a single request is bound by reading weights, and a
DP=2 x TP=4 replica reads them with four chips instead of eight. Its time per output token at one
request was 12 ms, against 6 ms for TP=8 + EP. More requests hide this: the gap shrank from -51%
at one request to -12% at 64. DP may come out ahead beyond the loads we measured.

## 2. Does multi-token prediction pay off?

Gemma 4 has an official MTP drafter: a small 4-layer model that reads the target's hidden state
and KV cache and proposes the next k tokens. The target verifies all k in a single forward pass,
and every accepted draft saves one step.

### It needed a fix first

Out of the box, the drafter accepted zero tokens, even on a prompt as predictable as "count from
1 to 300". MTP then only added cost: it was 15-57% slower than no MTP.

The cause was in the loader:
1. To save memory, vllm-torchtpu gives the drafter the target's `embed_tokens` before loading
   weights.
2. It then skips every checkpoint tensor named `embed_tokens`.
3. The Gemma 4 drafter keeps its own LM head, tied to its own embedding. Its checkpoint stores that
   head only as `model.embed_tokens.weight`, so step 2 skipped the head as well. The drafter
   predicted from uninitialised weights.

The fix loads that tensor into the head
([vllm-project/vllm-torchtpu#3864](https://github.com/vllm-project/vllm-torchtpu/pull/3864)).
With it, 46-47% of drafted tokens were accepted at k=4, and 64% at k=2 on v6e-8.

### How many draft tokens?

<span class="only-light"><img src="/img/posts/20261130/mtp_gain.png" alt="The best draft length falls as concurrency rises" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/mtp_gain-dark.png" alt="The best draft length falls as concurrency rises" loading="lazy"></span>

On v6e-4 with TP=4 + EP, output tokens/s:

| | c=1 | c=8 | c=32 | c=64 |
|---|---:|---:|---:|---:|
| No MTP | 108 | 741 | 1,813 | 2,336 |
| MTP k=1 | 159 | 1,067 | **2,244** | **2,751** |
| MTP k=2 | 185 | 1,113 | 2,107 | 2,506 |
| MTP k=3 | 216 | **1,260** | 2,212 | 2,537 |
| MTP k=4 | **227** | 1,074 | 1,726 | 1,943 |

v6e-8 shows the same shape. Against TP=8 + EP:
- k=4 is +122% at one request but -29% at 64;
- k=2 is +73% at one request and -8% at 64;
- k=1 is *pending*.

**Why the best k falls with load.** With c requests in flight, output tokens/s is
c x L / step time, where L is the mean number of tokens emitted per request per decode step.
The server logs L:

| Draft tokens | L on v6e-4 | L on v6e-8 | Draft acceptance |
|---|---:|---:|---:|
| k=1 | 1.77 | 1.70 | 70-77% |
| k=2 | 2.26 | 2.23 | 62-63% |
| k=3 | 2.65 | *pending* | |
| k=4 | 2.88 | 2.85 | 46-47% |

Dividing L by the measured speedup gives how much longer each decode step took with MTP. MTP
wins as long as that ratio stays below L.

<span class="only-light"><img src="/img/posts/20261130/mtp_verify_cost.png" alt="Checking drafts is cheap at low load and costly at high load" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/mtp_verify_cost-dark.png" alt="Checking drafts is cheap at low load and costly at high load" loading="lazy"></span>

- **At one request:** the step is bound by reading weights, not by compute. Checking five
  tokens per request (k=4) made the step only 1.4x longer, while it emitted 2.88 tokens, a 2.1x
  net gain.
- **At 64 requests:** the batch already does real matrix work, and every checked token costs
  compute. The k=4 step took 3.5x longer, above its L of 2.88, so MTP lost.
- **At k=1:** only two tokens are checked per request, and at 1.5x the step stayed well under
  L = 1.77 even at 64 requests.

Lower k also has a higher acceptance rate, because the drafter's later guesses are the ones it
gets wrong most.

Time per output token at one request fell from 9 ms with no MTP to 3 ms with k=4.

Two more points:
- **Keep EP on with MTP.** Without EP, TP=4 + MTP k=4 was 5-21% slower than TP=4 + EP + MTP k=4.
- **Do not combine MTP with DP on vllm-torchtpu 0.33.0.** With DP=2 and MTP, the server starts,
  then dies at the first request with XLA error e0102 in `run_dp_dummy_draft`.

### Real text and long prompts

Random tokens are a hard case for a drafter: there is no pattern to predict. We reran TP=4 + EP on
v6e-4 with ShareGPT conversations and with 4,096-token random prompts.

| Workload | k=1 draft acceptance | k=1 vs no MTP, c=1 | c=8 | c=32 | c=64 |
|---|---:|---:|---:|---:|---:|
| Random, 256 in / 128 out | 77% | +47% | +44% | +24% | +18% |
| ShareGPT | 93% | +64% | +77% | +65% | +51% |
| ShareGPT, greedy (temperature 0) | 95% | +74% | +79% | +73% | +80% |
| Random, 4,096 in / 128 out | 49% | +27% | +17% | -5% | not run |

- **On real text the drafter does much better.** Acceptance rose from 77% to 93%, and the gain at
  64 requests nearly tripled, from +18% to +51%. The random-prompt numbers above understate MTP
  for chat traffic.
- **Greedy decoding helps a little more.** At temperature 0 acceptance reached 95%, and MTP held
  +73-80% at every load.
- **Long prompts shrink the gain.** Each new 4,096-token prompt costs a long prefill step, which
  MTP does not speed up, and the drafter had more trouble with long random context.

ShareGPT outputs vary in length, so compare tokens/s within a row, not across rows.

### Other server options

On TP=4 + EP + MTP k=2, none of these moved throughput by more than 5%, which is within run-to-run
noise:
- `--max-num-batched-tokens 8192` instead of the default;
- `--gpu-memory-utilization 0.7` instead of 0.6, which starts fine and adds KV cache space;
- BF16 KV cache instead of FP8.

Keep the defaults at these prompt lengths and loads.

## 3. Four chips or eight?

<span class="only-light"><img src="/img/posts/20261130/scaling_v6e4_v6e8.png" alt="v6e-8 is faster, v6e-4 does more per chip" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/scaling_v6e4_v6e8-dark.png" alt="v6e-8 is faster, v6e-4 does more per chip" loading="lazy"></span>

Doubling the chips, both with TP + EP and no MTP, raised throughput 1.36x at 64 concurrent
requests and 1.45x at one.
- **Why not 2x:** eight chips halve the weight bytes each chip reads per step, but not the fixed
  costs.
  - Every MoE layer still exchanges tokens between chips.
  - The host still schedules every step.
  - Each expert slice at 8 chips is less efficient on the MXU, as shown above.
- **Latency:** time per output token at one request fell from 9 ms to 6 ms, not to 4.5 ms.
- **Per chip:** v6e-4 serves more tokens. v6e-8 is the one to pick when latency matters.

## What we recommend

| Goal | Configuration |
|---|---|
| Throughput on v6e-4 under heavy load (32+ requests) | TP=4 + EP + MTP k=1 |
| Mixed or moderate load on v6e-4 | TP=4 + EP + MTP k=3: within 5% of the best k at 1, 8 and 32 requests, -8% at 64 |
| Lowest single-request latency | v6e-8, TP=8 + EP + MTP k=4 |
| Throughput on v6e-8 | TP=8 + EP; MTP k=1 is *pending* |
| Avoid | DP at this model size; DP together with MTP |

EP needs `USE_MOE_SPARSE_CORE=0`, and MTP needs `--gpu-memory-utilization 0.6` (0.8 and 0.9 fail
to reserve memory with the drafter loaded).

### Limits of these numbers

- **Mostly one workload.** The main tables use 256 random tokens in and 128 out.
  - Requests used the model's default sampling (temperature 1.0, top-k 64, top-p 0.95, from its
    `generation_config.json`), because `vllm bench serve` sets no temperature.
  - The ShareGPT and long-prompt runs above show that real text raises MTP acceptance and long
    prompts lower the gain; the best k for your traffic may differ.
- **One run per configuration.** Differences under about 5% are within run-to-run noise.
- **Still pending:**
  - DP=4 x TP=2 and DP=8 on v6e-8;
  - k=1 and k=3 on v6e-8;
  - a BF16-weight baseline;
  - ShareGPT at k=2 and k=4, and the chunked-prefill budget on long prompts.

## What I'm taking home

**Training on TPUs taught me sharding; serving taught me shapes.** I spent years scaling
pre-training on TPUs with MaxText, up to 768 chips, where the question is always how to shard.
Serving one MoE on four chips turned that around: what decided the layout was a single number,
the 704-wide expert, against a 256x256 MXU. I now check a model's matmul shapes before picking a
parallelism strategy.

**Speculative decoding is a dial, not a switch.** On GPUs I had seen a trained draft model speed
up our RL rollouts by more than 4x. On TPU, MTP was a clear win at low load and a loss at k=4
under heavy load. The right draft length is a property of your traffic, so measure it at the
concurrency you actually serve.

<!-- TODO(author): optional closing line on what vLLM-TorchTPU was like to use. -->

## Try it yourself

The [companion repo](https://github.com/bzantium/torchtpu-moe-serving) has the scripts behind every run in this post, including the sweep
driver and the plots. The minimal version, one server and one sweep, is below.

```bash
# On a TPU v6e-4 VM (runtime v2-alpha-tpuv6e). The wheel needs Python 3.12.
curl -LsSf https://astral.sh/uv/install.sh | sh
~/.local/bin/uv venv --seed -p 3.12 ~/venv && source ~/venv/bin/activate
pip install --extra-index-url https://download.pytorch.org/whl/cpu vllm-torchtpu

# Until vllm-project/vllm-torchtpu#3864 is released: load the MTP drafter's LM head
git clone https://github.com/bzantium/torchtpu-moe-serving
bash torchtpu-moe-serving/scripts/vm/patch_mtp_head.sh

USE_MOE_SPARSE_CORE=0 vllm serve RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic \
  --tensor-parallel-size 4 --enable-expert-parallel \
  --kv-cache-dtype fp8 --max-model-len 8192 --gpu-memory-utilization 0.6 \
  --no-enable-prefix-caching --limit-mm-per-prompt '{"image":0,"audio":0,"video":0}' \
  --speculative-config '{"method":"mtp","model":"google/gemma-4-26B-A4B-it-assistant","num_speculative_tokens":2}' &

# In the same shell, once `curl -s localhost:8000/health` answers (about 15-25 minutes):
# run the sweep twice and keep the second pass
for pass in 1 2; do for c in 1 8 32 64; do
  vllm bench serve --model RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic \
    --dataset-name random --random-input-len 256 --random-output-len 128 --ignore-eos \
    --num-prompts $(( c*4 > 64 ? c*4 : 64 )) --max-concurrency $c \
    --save-result --result-filename c$c.json
done; done
```

Four things that will save you time:
- **Benchmark each configuration twice.** vLLM-TorchTPU compiles one XLA program per batch
  shape, and a new concurrency hits shapes the server has not compiled yet. Our first single-pass
  v6e-4 sweep reported 1,061 output tokens/s at 32 requests for TP=4 + EP; the second of two
  identical sweeps gave 1,813.
- **Read latency percentiles, not only throughput.** In one single-chip MTP run, median TTFT was
  76 ms but p99 was 19 s: a few compile stalls dominated a 64-request run.
- **Pin the KV block count if you restart often.** The compile cache key includes the number of
  KV blocks, which vLLM derives from free memory at startup. `--num-gpu-blocks-override` keeps it
  fixed, and a v6e-1 restart dropped from 860 s to 285 s.
- **Give DP a longer startup timeout.** Replicas compile in parallel and overrun the 600 s
  default, so set `VLLM_ENGINE_READY_TIMEOUT_S=3600`.

<span class="only-light"><img src="/img/posts/20261130/cold_vs_warm.png" alt="One benchmark pass understated TP=4 + EP by up to 41%" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/cold_vs_warm-dark.png" alt="One benchmark pass understated TP=4 + EP by up to 41%" loading="lazy"></span>

Upstream:
- [vllm-project/vllm-torchtpu#3864](https://github.com/vllm-project/vllm-torchtpu/pull/3864)
  loads the Gemma 4 MTP drafter's tied LM head.
- Issue drafts in [`docs/upstream/`](https://github.com/bzantium/torchtpu-moe-serving/tree/main/docs/upstream): EP on v6e fails in the SparseCore MoE kernel;
  DP with MTP crashes; restarts recompile because the KV block count is in the compile cache key.

Further reading:
- [Code, scripts and raw results for this post](https://github.com/bzantium/torchtpu-moe-serving)
- [Introducing vLLM TorchTPU](https://vllm.ai/blog/2026-10-20-vllm-torchtpu)
- [vLLM-TorchTPU documentation](https://vllm-torchtpu.readthedocs.io/en/latest/)
- [Gemma 4 26B-A4B recipe (vLLM)](https://recipes.vllm.ai/Google/gemma-4-26B-A4B-it)
- [Speed up Gemma 4 with Multi-Token Prediction](https://ai.google.dev/gemma/docs/mtp/overview.md.txt)
- [How Speculative Decoding Boosts vLLM Performance](https://vllm.ai/blog/2024-10-17-spec-decode)
- [TPU v6e architecture](https://docs.cloud.google.com/tpu/docs/v6e)
