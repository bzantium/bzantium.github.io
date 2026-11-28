---
title: "Serving a 26B MoE on Cloud TPU v6e"
subtitle: "Expert parallelism and multi-token prediction with vLLM-TorchTPU"
description: "Gemma 4 26B-A4B on TPU v6e-4 and v6e-8: why expert parallelism beats tensor parallelism for small experts, why the best MTP draft length falls with load, and what four versus eight chips buys."
date: 2026-11-30 09:00:00 +0900
image: /img/posts/20261130/cover.png
hide_cover: true  # the cover repeats the title; keep it for cards and link previews only
image_alt: "Eight TPU chips holding experts, next to the measured TP=8 + EP throughput line"
tags: [TPU, vLLM, MoE, Speculative Decoding, TorchTPU]
---
Gemma 4 26B-A4B is a mixture-of-experts (MoE) model with 26B parameters, of which about 4B
are active per token. That makes it cheap to decode and awkward to place: the expert weights
dominate memory, but each token only touches a few experts.

We served it on Cloud TPU v6e (Trillium) with vLLM-TorchTPU and measured the four choices
that moved throughput most:
- how to split the model across chips;
- whether multi-token prediction (MTP) pays off;
- whether to use four chips or eight;
- whether to serve FP8 or BF16 weights.

The scripts, raw results and step-by-step setup are in the companion repo,
[bzantium/gemma4-moe-tpu](https://github.com/bzantium/gemma4-moe-tpu), so you can rerun any table here.

<span class="only-light"><img src="/img/posts/20261130/layouts_v6e8.png" alt="TP=8 + EP leads at every concurrency on v6e-8" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/layouts_v6e8-dark.png" alt="TP=8 + EP leads at every concurrency on v6e-8" loading="lazy"></span>

## TL;DR

- **On vllm-torchtpu 0.33.0, serve the BF16 checkpoint.** With the same server flags, BF16 weights
  ran 17-41% faster than the FP8 checkpoint on v6e-4, though they are twice the bytes. The other
  sections compare FP8 runs with each other.
- **Turn on expert parallelism.** TP + EP was the fastest layout on both slices, 17-40% faster
  than TP alone on v6e-8. Data parallelism inside one server lost everywhere.
- **Use multi-token prediction, and pick the draft length by traffic and load.** Once a drafter
  bug was fixed, MTP won at every load on v6e-4. On random prompts the best k fell from 4 at one
  request (2.1x) to 1 at 64 (+18%). On real chat text (ShareGPT), k=4 was best or within 5% at
  every load: 3.1x at one request, +51% at 64.
- **v6e-4 does more per chip, v6e-8 is faster.** Twice the chips gave 1.36-1.45x the throughput,
  so for throughput, two v6e-4 servers beat one v6e-8 (+14% at 64 requests).

## Setup

| | |
|---|---|
| Hardware | Cloud TPU v6e-4 and v6e-8 (single host each) |
| Software | vllm-torchtpu 0.33.0, torch 2.13.0, torch_tpu 0.2.0, jax 0.11.2, libtpu 0.0.50 |
| Model | `RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic`: FP8 weights, FP8 KV cache, `--max-model-len 8192`. Section 4 compares `google/gemma-4-26B-A4B-it` (BF16) |
| MTP drafter | `google/gemma-4-26B-A4B-it-assistant` |
| Workload | `vllm bench serve`, 256-token random prompts, 128 output tokens, prefix caching off |
| Sampling | Model defaults: temperature 1.0, top-k 64, top-p 0.95 (not greedy) |
| Concurrency | 1, 8, 32 and 64 requests |
| Metrics | Output tokens/s; median and p99 time to first token (TTFT) and time per output token (TPOT) |

Each concurrency sweep ran twice on the same server, and we report the second pass (see
[Try it yourself](#try-it-yourself) for why). Every number in this post, including p99 latencies
and the raw `vllm bench serve` JSON, is in the [results folder](https://github.com/bzantium/gemma4-moe-tpu/tree/main/results) of the
companion repo.

## 1. Which parallel layout?

vLLM has three ways to spread a model over chips:
- **Tensor parallelism (TP):** every chip holds a slice of every weight.
- **Expert parallelism (EP):** whole experts are distributed across the chips, and tokens are
  routed to them.
- **Data parallelism (DP):** several replicas inside one server, each taking its own requests.

On v6e-8, output tokens/s:

| Layout | c=1 | c=8 | c=32 | c=64 |
|---|---:|---:|---:|---:|
| TP=8 | 112 | 772 | 2,080 | 2,719 |
| **TP=8 + EP** | **157** | **1,075** | **2,492** | **3,186** |
| DP=2 x TP=4 + EP | 77 | 730 | 1,886 | 2,812 |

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

This is our reading of the numbers, not a profile. The practical check: divide the expert's
intermediate size by the TP degree and compare it with 256 before choosing between TP and EP.

On v6e, EP fails at startup unless the SparseCore MoE kernel is turned off. The error is
`num_row_partitions=16 must be <= num_simd_lanes=8`. Set `USE_MOE_SPARSE_CORE=0` to use the
TensorCore path, which every EP number here uses.

DP lost at every concurrency, because its replicas are not independent. With
`--data-parallel-size 2 --enable-expert-parallel`, vLLM spreads the experts over all eight chips:
- every MoE layer exchanges tokens between the two replicas;
- a replica with no requests still runs a dummy step, so both stay in lockstep.

At one request, time per output token was 12 ms, against 6 ms for TP=8 + EP. The gap shrank from
-51% at one request to -12% at 64. Fully independent servers are a different setup, covered in
[section 3](#3-four-chips-or-eight).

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

On v6e-4 with TP=4 + EP and random 256-token prompts, output tokens/s:

| | c=1 | c=8 | c=32 | c=64 |
|---|---:|---:|---:|---:|
| No MTP | 108 | 741 | 1,813 | 2,336 |
| MTP k=1 | 159 | 1,067 | **2,244** | **2,751** |
| MTP k=2 | 185 | 1,113 | 2,107 | 2,506 |
| MTP k=3 | 216 | **1,260** | 2,212 | 2,537 |
| MTP k=4 | **227** | 1,074 | 1,726 | 1,943 |

v6e-8 shows the same shape. Against TP=8 + EP:
- k=4 is +122% at one request but -29% at 64;
- k=2 is +73% at one request and -8% at 64.

**Why the best k falls with load.** With c requests in flight, output tokens/s is
c x L / step time, where L is the mean number of tokens emitted per request per decode step.
The server logs L:

| Draft tokens | L on v6e-4 | L on v6e-8 | Draft acceptance |
|---|---:|---:|---:|
| k=1 | 1.77 | 1.70 | 70-77% |
| k=2 | 2.26 | 2.23 | 62-63% |
| k=3 | 2.65 | | |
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

**On real text, the best k stays high.** ShareGPT, model-default sampling, output tokens/s:

| | c=1 | c=8 | c=32 | c=64 | Draft acceptance | L |
|---|---:|---:|---:|---:|---:|---:|
| No MTP | 108 | 607 | 1,336 | 2,025 | | |
| MTP k=1 | 177 | 1,076 | 2,198 | **3,060** | 93% | 1.93 |
| MTP k=2 | 242 | **1,286** | 2,404 | 3,041 | 89% | 2.78 |
| MTP k=4 | **340** | 1,222 | **2,534** | 3,059 | 80% | 4.22 |

- **At 64 requests, all three draft lengths tie** within 1%. On random prompts, k=4 lost 17%
  there.
- **The reason is L.** On ShareGPT, k=4 emits 4.22 tokens per step, against 2.88 on random
  prompts. The extra verification work per step is the same, so the point where it outweighs L
  moves past 64 requests.
- **With greedy decoding, k=4 won at every load:** 380, 1,694, 3,664 and 4,862 tokens/s, 2.2-3.4x
  no MTP.

### Other server options

With 256-token prompts, a larger `--max-num-batched-tokens` (8192),
`--gpu-memory-utilization 0.7` and a BF16 KV cache each moved TP=4 + EP + MTP k=2 by under 5%,
within run-to-run noise.

With 4,096-token prompts the token budget per step matters. TP=4 + EP + MTP k=1, output tokens/s:

| `--max-num-batched-tokens` | c=1 | c=8 | c=32 |
|---|---:|---:|---:|
| 1,024 | 120 | 490 | 620 |
| **2,048 (default with MTP)** | **123** | **522** | **675** |
| 8,192 | 125 | 331 | 446 |

- **A bigger budget hurt by a third.** Each step can then carry a longer prefill chunk, and every
  request that is decoding waits for it: time per output token at 32 requests rose from 37 ms to
  61 ms.
- **A smaller budget cost 6-8%,** since a 4,096-token prompt then takes more steps to prefill.

vLLM logs a warning that 2,048 may be suboptimal with MTP. On these prompts, keep it.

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

**Two v6e-4s or one v6e-8?** v6e is priced per chip, so the alternative to one v6e-8 is two v6e-4
servers, each running TP=4 + EP, behind a load balancer. Output tokens/s, with the two-server
column computed from the v6e-4 runs and requests split evenly:

| Total concurrent requests | One v6e-8, TP=8 + EP | Two v6e-4, TP=4 + EP each |
|---|---:|---:|
| 1 | **157** | 108 |
| 64 (32 per server) | 3,186 | **3,626** |

- **At one request, v6e-8 is faster.** It reads the weights with eight chips: 6 ms per token
  against 9 ms.
- **Under load, two v6e-4s deliver 14% more.** Each four-chip server does more per chip.

Pick v6e-8 for latency and two v6e-4s for throughput.

## 4. FP8 or BF16 weights?

Every run above used the FP8 checkpoint, which halves the bytes each decode step reads. We reran
TP=4 + EP on v6e-4 with Google's BF16 checkpoint and the same flags, FP8 KV cache included.
Output tokens/s:

| Checkpoint | Workload | c=1 | c=8 | c=32 | c=64 |
|---|---|---:|---:|---:|---:|
| FP8 | Random, 256 in / 128 out | 108 | 741 | 1,813 | 2,336 |
| **BF16** | Random, 256 in / 128 out | **152** | **990** | **2,228** | **2,810** |
| FP8 | ShareGPT | 108 | 607 | 1,336 | 2,025 |
| **BF16** | ShareGPT | **151** | **777** | **1,693** | **2,369** |

- **BF16 won at every load, by 17-41%.** The gap was largest at one request.
- **The bytes argument points the other way.** At one request a decode step is bound by reading
  weights, so half the bytes should have helped most there. Instead, time per output token was
  9 ms with FP8 and 6 ms with BF16.
- **So the cost is in the FP8 compute path, not in memory bandwidth.** The v6e MXU multiplies BF16
  and INT8, not FP8, so FP8 weights have to be converted before each matmul. On this release that
  conversion costs more than the bytes it saves.

## What we recommend

| Goal | Configuration |
|---|---|
| Weights on vllm-torchtpu 0.33.0 | The BF16 checkpoint with `--kv-cache-dtype fp8`: 17-41% faster than the FP8 checkpoint |
| Chat traffic on v6e-4, any load | TP=4 + EP + MTP k=4: best or within 5% on ShareGPT at every load |
| Hard-to-predict text on v6e-4, heavy load (32+ requests) | TP=4 + EP + MTP k=1 |
| Hard-to-predict text on v6e-4, mixed load | TP=4 + EP + MTP k=3: within 5% of the best k at 1, 8 and 32 requests, -8% at 64 |
| Lowest single-request latency | v6e-8, TP=8 + EP + MTP k=4 |
| Throughput on v6e-8 under heavy load | TP=8 + EP |
| Throughput from eight chips | Two v6e-4 servers, TP=4 + EP each (+14% over one v6e-8 at 64 requests) |
| Avoid | DP inside one server at this model size; DP together with MTP |

EP needs `USE_MOE_SPARSE_CORE=0`, and MTP needs `--gpu-memory-utilization 0.6` (0.8 and 0.9 fail
to reserve memory with the drafter loaded).

### Limits of these numbers

- **Mostly one workload.** The main tables use 256 random tokens in and 128 out; the ShareGPT and
  long-prompt runs show that the best k depends on your traffic. Measure it on your own prompts
  at the concurrency you serve.
- **One server run per configuration.** Differences under about 5% are within run-to-run noise.

## Try it yourself

The [companion repo](https://github.com/bzantium/gemma4-moe-tpu) has the scripts behind every run in this post, including the sweep
driver and the plots. The minimal version, one server and one sweep, is below.

```bash
# On a TPU v6e-4 VM (runtime v2-alpha-tpuv6e). The wheel needs Python 3.12.
curl -LsSf https://astral.sh/uv/install.sh | sh
~/.local/bin/uv venv --seed -p 3.12 ~/venv && source ~/venv/bin/activate
pip install --extra-index-url https://download.pytorch.org/whl/cpu vllm-torchtpu

# Until vllm-project/vllm-torchtpu#3864 is released: load the MTP drafter's LM head
git clone https://github.com/bzantium/gemma4-moe-tpu
bash gemma4-moe-tpu/scripts/vm/patch_mtp_head.sh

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

Two things that will save you time:
- **Benchmark each configuration twice.** vLLM-TorchTPU compiles one XLA program per batch
  shape, and a new concurrency hits shapes the server has not compiled yet. Our first single-pass
  v6e-4 sweep reported 1,061 output tokens/s at 32 requests for TP=4 + EP; the second of two
  identical sweeps gave 1,813.
- **Read latency percentiles, not only throughput.** In one single-chip MTP run, median TTFT was
  76 ms but p99 was 19 s: a few compile stalls dominated a 64-request run.

<span class="only-light"><img src="/img/posts/20261130/cold_vs_warm.png" alt="One benchmark pass understated TP=4 + EP by up to 41%" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261130/cold_vs_warm-dark.png" alt="One benchmark pass understated TP=4 + EP by up to 41%" loading="lazy"></span>

Further reading:
- [Code, scripts and raw results for this post](https://github.com/bzantium/gemma4-moe-tpu)
- [Introducing vLLM TorchTPU](https://vllm.ai/blog/2026-10-20-vllm-torchtpu)
- [vLLM-TorchTPU documentation](https://vllm-torchtpu.readthedocs.io/en/latest/)
- [Gemma 4 26B-A4B recipe (vLLM)](https://recipes.vllm.ai/Google/gemma-4-26B-A4B-it)
- [Speed up Gemma 4 with Multi-Token Prediction](https://ai.google.dev/gemma/docs/mtp/overview.md.txt)
- [How Speculative Decoding Boosts vLLM Performance](https://vllm.ai/blog/2024-10-17-spec-decode)
- [TPU v6e architecture](https://docs.cloud.google.com/tpu/docs/v6e)
