---
title: "Same Math, Different Programs: JAX and TorchTPU on a TPU"
subtitle: "What one training step turns into on a TPU v5e chip in each execution mode, and what goes into each program"
description: "On one TPU v5e chip, JAX and TorchTPU 0.3.0 compute the same math. Speed comes from how many XLA programs a training step becomes and what goes into each."
date: 2026-12-02 20:00:00 +0900
image: /img/posts/20261202/cover-programs.png
image_alt: "Four stacks of the same height, the same training step, cut into 1 XLA program for jax.jit, 6 for torch.compile, 169 for DeferAndFuse and 444 for strict eager"
tags: [TPU, JAX, TorchTPU, XLA]
---
PyTorch now runs on TPUs through [TorchTPU](https://pytorch.org/blog/introducing-torchtpu/), a
native PyTorch backend: tensors live on a `"tpu"` device and every operator is lowered to XLA, the
compiler JAX uses. So a PyTorch user looking at TPUs has a choice: rewrite the training loop in
JAX, or keep the PyTorch code and pick one of TorchTPU's execution modes. With one compiler
underneath, it is fair to expect the choice not to matter much.

I ran one set of models, weights and batches through JAX and TorchTPU on one TPU v5e chip, and
profiled what each one actually launches on the device. The arithmetic matched. The speed did not:
the slowest mode took 4.6 times as long per step as the fastest. The gap comes from two questions:
how many compiled programs one training step turns into, and what goes into each of them.

> **TL;DR: JAX 0.12.1 and TorchTPU 0.3.0 on one TPU v5e chip**
> - **Trace the whole training step into one program,** with `jax.jit(train_step)` or TorchTPU's
>   `torch.tpu.optimizers.SingleTraceTrainer`: 12.7 and 14.7 ms per step on a char-level GPT,
>   against 23-47 ms for TorchTPU's other modes.
> - **Copy batches with `non_blocking=True`.** In TorchTPU 0.3.0 a plain `.to("tpu")` waits for
>   everything queued on the TPU, so the host can't run ahead; the trainer went from 17.7 to 14.7 ms.
> - **The other modes split the step:** 444 programs in strict eager (the default), 169 in
>   DeferAndFuse, which by all appearances cuts at every deferred tensor that several results
>   share, and 6 in `torch.compile`, which ties 72 layout copies to `F.scaled_dot_product_attention`;
>   writing attention out took its step from 46.9 to 18.4 ms.
> - **At one program, attention and defaults set the order.** libtpu rewrites the trainer's
>   attention into its own kernel; with that rewrite off the trainer ran at 12.2 ms, 4% ahead of
>   `jax.jit`. With identical attention code JAX led by 22%; with ReLU in place of the GELU (which
>   the two lower differently) and excess precision off on each side, they ran level at 10.8 ms.

## What a TPU runs

A TPU v5e chip has one TensorCore. Inside it:

- **The MXU** (matrix unit): four 128x128 systolic arrays that multiply bf16 and accumulate in
  fp32, 197 TFLOP/s in total. Matrix multiplications go here.
- **The VPU** (vector unit): everything elementwise, such as adds and conversions
  between bf16 and fp32.
- **VMEM**: an on-chip scratchpad the compiler manages. Data comes in from HBM, gets computed on,
  and goes back.
- **HBM**: 16 GiB of main memory at 819 GB/s.

A TPU doesn't take kernels one at a time from the host the way a GPU stream does. It runs
**compiled XLA programs**: the host hands it a program and its inputs, and the chip runs the whole
program. Inside one program XLA can fuse elementwise work into the matrix multiplication that
feeds it, keep intermediates in VMEM instead of writing them to HBM, and overlap memory traffic
with compute. Between programs it can do little of that: every program boundary writes its outputs
to HBM, and the host has to launch the next program.

That gives two costs to watch in every mode below:

1. **Launch cost.** Each program costs the host some time to dispatch. When programs are small,
   the TPU waits.
2. **Lost fusion.** Work split across programs makes extra round trips to HBM.

So for each framework: how many programs does one step become, and how much work does each hold?

{% include anim.html src="/img/posts/20261202/program_boundaries_anim" alt="On one clock, one XLA program reads its input once, runs the three operations through VMEM and finishes first; three programs each wait for a launch and a round trip through HBM and finish later (schematic)" %}

## One chip, six execution modes

Everything ran on a Colab TPU v5e-1 runtime (one chip) with JAX 0.12.1 and TorchTPU 0.3.0 on
PyTorch 2.15.0 (CPU build), libtpu 0.0.53.2, each framework and mode in its own process.

| Mode | What it does | Default or opt-in |
|---|---|---|
| `jax.jit` | traces the function once and compiles it into one XLA program | the usual way to run JAX |
| JAX eager | the same function without `jax.jit`: about one small program per primitive | default when you don't jit |
| TorchTPU strict eager | one program per PyTorch operator, compiled at a lower optimization level | TorchTPU default |
| TorchTPU DeferAndFuse | records operators without running them until a result is needed, then compiles what it collected | opt-in, `TORCH_TPU_DEFER_AND_FUSE=1` |
| `torch.compile(backend="tpu")` | Dynamo (PyTorch's bytecode-level graph capture) turns Python into graphs, each compiled as one program | opt-in |
| `SingleTraceTrainer` | traces forward, backward and optimizer into one graph with PyTorch's `make_fx` tracer and compiles it | opt-in, `torch.tpu.optimizers` |

The workloads grow from a chain of 128 elementwise operations, to a transformer MLP block, to a
transformer block training step, to a char-level GPT (6 layers, width 384, sequence 256, batch 64)
trained for 1,000 steps with AdamW in bf16. Times are medians after warmup (GPT: the mean of 997
steps), with a device synchronize before the clock stops; "queued" means calls issued back to back
with one synchronize at the end, as a training loop runs. Program counts are the XLA modules on the
TPU's timeline in a profile.

What makes the comparison fair: the two sides start from identical weights and batch order, and in
fp32 every TorchTPU mode matched JAX's first-step loss exactly and its gradients to under 1e-5.
So the speed differences below come from how the work is split and compiled, until the last part,
which turns to the bf16 defaults where the frameworks do differ. Rerunning GPT rows with another
batch order moved them by 0.25 ms or less.
The code, the exact checks and the environment details are in
[the repo](https://github.com/bzantium/jax-vs-torchtpu/blob/main/docs/results.md).

## One program per operator: the eager modes

Strict eager is TorchTPU's default: every PyTorch operator becomes a small XLA program, compiled
once per operator and shape and cached. JAX without `jit` does likewise per primitive, and the
dispatch itself costs about as much in either: the 128-operation chain over a 4096x4096 bf16 array
took 13.7 ms in JAX eager and 13.8 ms in strict eager, 13.2 ms of it TPU work.

Even so, eager modes pay the second cost. An MLP forward pass at 2048 tokens is
12 programs in strict eager and one in `jax.jit`, and the TPU spends 0.47 ms on it against 0.20 ms,
because each of the 12 writes its result to HBM for the next to read. Strict eager also compiles
each program at a lower optimization level (`-O1`): a lone 8192x8192 bf16 matmul ran at 158 TFLOP/s
against 177 in JAX, and compiling the GPT's 444 programs at `-O2` brought its step from 40.7 to
31.8 ms (with the plain `.to("tpu")` copy). The TPU was busy for 96% of strict eager's GPT step, so
on that model the time goes to the programs themselves more than to launching them.

## One program per function: jax.jit

At the other end, `jax.jit` traces the Python function once into a graph of primitives (the jaxpr),
and XLA compiles the whole graph into one program. The MLP forward pass's 26 primitives compile
to 8 fusions and 2 matrix multiplications, 0.20 ms on the TPU. A training step written as one
function becomes one program too:

```python
@jax.jit
def train_step(params, opt_state, batch):
    loss, grads = jax.value_and_grad(loss_fn)(params, batch)
    updates, opt_state = optimizer.update(grads, opt_state, params)
    return optax.apply_updates(params, updates), opt_state, loss
```

The price is compile time per input shape: the MLP over 24 sequence lengths compiled 24 programs,
about 0.5 s each.

## Deferring work: DeferAndFuse

DeferAndFuse is TorchTPU's middle ground. Operators don't run when Python calls them; they are
recorded, and when something needs a result (a `.item()`, a synchronize, a copy to the host), the
recorded operators are compiled and run. Below, a **result** is a tensor the code goes on to use
outside the recorded work: one it reads, returns or keeps (a loss, a gradient). On the MLP forward
pass this works as intended: one program, 0.24 ms on the TPU, against 12 programs in strict eager.

A training step is a different story. The transformer block's step became 22 programs, and the
GPT's 169. Counting programs for a small MLP in a few cases shows where
the boundaries fall:

| Case (deferred tensor `h = x @ w1`) | Programs |
|---|---:|
| forward pass only, with or without gradient tracking | 1 |
| `h` feeds two results: `gelu(h).sum()` and `(h * 2).sum()` | 3 |
| `h` feeds two branches that join into one result: `(gelu(h) + h * 2).sum()` | 1 |
| `h` is itself a result and also feeds `gelu(h).sum()` | 1 |
| two independent results that share nothing | 1 |
| forward and backward of the MLP (no optimizer step) | 7 |
| those gradients written out by hand, no autograd | 7 |

<span class="only-light"><img src="/img/posts/20261202/fuse_split.png" alt="DeferAndFuse: when a deferred tensor h feeds two separate results it becomes its own program and each result gets one, three programs; when the branches rejoin into one result, one program" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/fuse_split-dark.png" alt="DeferAndFuse: when a deferred tensor h feeds two separate results it becomes its own program and each result gets one, three programs; when the branches rejoin into one result, one program" loading="lazy"></span>

The rule these cases point to: **a deferred tensor that is not itself a result, but that two or
more separate results need, ends a graph.** DeferAndFuse moves it into its own program and gives
each result a program of its own, while branching inside one result, such as a residual
connection, stays in one program. A backward pass needs the forward activations for the loss and
for several gradients, which are separate results, so a training step is full of such tensors; the
last two rows show that it is the shape of the computation, not autograd. I inferred the rule from
these cases; TorchTPU's documentation doesn't state it.

Many programs bring the launch cost back. The transformer block's profile shows about 3.4 ms of
idle TPU per step in DeferAndFuse, against 0.9 ms in strict eager and 0.35 ms in JAX: a small
program runs, then the TPU waits 2.2 ms for the next one. On the earlier TorchTPU release, a host
profile put that wait in materializing the recorded graph; I didn't repeat it on 0.3.0. A loop
that doesn't read results every step hides most of it: queued, the step took 3.1 ms instead of 5.9.

## Capturing graphs: torch.compile

`torch.compile(backend="tpu")` lets Dynamo capture the Python function into graphs of PyTorch
operators (FX graphs) and compiles each graph into one program. On the MLP forward pass it gives one
program (0.19 ms on the TPU). A training step written the usual PyTorch way doesn't become one
graph:

```python
@torch.compile(backend="tpu")
def train_step(batch):
    opt.zero_grad(set_to_none=True)
    loss = model(batch)
    loss.backward()
    opt.step()
    return loss
```

Dynamo's graph-break log (`TORCH_LOGS=graph_breaks`) names three points where it stops capturing
and runs Python: `Optimizer.zero_grad` is on Dynamo's skip list, the optimizer step calls
`torch._dynamo.graph_break()` itself, and `loss.backward()` can't run inside the compiled function
because it would consume the autograd graph of tensors the function returns. The transformer
block's step ran as 5 programs, the GPT's as 6, and turning on compiled autograd, PyTorch's usual
fix for the backward break, changed neither count nor the GPT's 48.4 ms step (with the plain copy).

Six programs is few, and the TPU was busy for 46.0 ms of those 48.4, so the time is inside the
programs. The HLO metadata ties 72 `copy` operations to `F.scaled_dot_product_attention`, 54 of
them to its `as_strided` and `as_strided_inverse` views (StableHLO, the form TorchTPU hands to XLA,
has no strided views, so views become copies). With attention written as a plain matmul, softmax
and matmul, those copies disappear and the step went from 48.4 to 19.3 ms (46.9 to 18.4 with the
`non_blocking` batch copy that the next section explains). That is still almost twice JAX's 10.2 ms
with identical attention, and not because of launches: its 5 programs kept the TPU busy for 17.3 ms
of each step. I didn't break that time down.

## One program per step: SingleTraceTrainer

TorchTPU's answer to `jax.jit(train_step)` is `torch.tpu.optimizers.SingleTraceTrainer`. It traces
the forward pass, the backward pass and a functional optimizer step into one graph with `make_fx`
and compiles that:

```python
import torch, torch_tpu

opt = torch.tpu.optimizers.AdamW(lr=1e-3, weight_decay=0.1, beta1=0.9, beta2=0.95,
                                 use_bfloat16_moments=True)   # the bf16 GPT run; optax.adamw on
                                                              # bf16 params keeps bf16 moments too
trainer = torch.tpu.optimizers.SingleTraceTrainer(
    model, opt, compile_fn=lambda gm: torch.compile(gm, backend="tpu", fullgraph=True))
train_step = trainer.make_compiled_train_step(example_inputs=batch)  # model(batch) returns the loss
for x in batches:                     # NumPy arrays on the host
    loss = train_step(torch.from_numpy(x).to("tpu", non_blocking=True))
```

The GPT step became one program, like JAX's, but took 17.7 ms as I first wrote it, with a plain
`.to("tpu")` for each batch, against 12.7 ms for `jax.jit`. The TPU was busy for 14.6 ms of it,
and the host spent 17.3 ms of every step inside the call. In TorchTPU 0.3.0 a blocking copy from
the host records the transfer and then synchronizes the whole stream, the way a CUDA stream behaves
([`cpu_to_tpu.cc`](https://github.com/google-pytorch/torch_tpu/blob/68fdc954ae6a0f3c3becacc31d5bbd1bd30fce5a/csrc/ops/copy_from/cpu_to_tpu.cc#L165-L177),
from commit [7862132e](https://github.com/google-pytorch/torch_tpu/commit/7862132e494be3f7aba40760227f651344d745cd),
"Define and apply eager blocking semantics"). So the host could not prepare step N+1 while the TPU
ran step N. With `non_blocking=True` the call returns once the copy is recorded: the step went
from 17.7 to 14.7 ms and the host time per step from 17.3 to 1.8 ms. That the blocking copy is the cause comes from reading the code; that
`non_blocking=True` removes the wait is measured. JAX's `jnp.asarray` copy is asynchronous already.

Two things don't trace inside the trainer yet: TorchTPU's fused SGD and its splash attention op,
a hand-written TPU attention kernel in Pallas (JAX's language for TPU kernels). One setup was also
slow: with every batch put on the device up front, the trainer's step took 27.2 ms (2 programs
instead of 1) though the TPU's work per step stayed at 14.6 ms. I didn't find the cause; copying
each batch from the host avoids it.

With all four TorchTPU modes in view, the MLP training step shows the picture at every size from
256 to 65,536 tokens: one-program modes first, then torch.compile and DeferAndFuse (which trade
places with size), then strict eager.

<span class="only-light"><img src="/img/posts/20261202/programs_per_step.png" alt="MLP train step at 16,384 tokens: JAX jit and SingleTraceTrainer run one XLA program per step and are fastest; DeferAndFuse, torch.compile and strict eager run 12, 5 and 29 programs and are 1.3 to 2.2 times slower" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/programs_per_step-dark.png" alt="MLP train step at 16,384 tokens: JAX jit and SingleTraceTrainer run one XLA program per step and are fastest; DeferAndFuse, torch.compile and strict eager run 12, 5 and 29 programs and are 1.3 to 2.2 times slower" loading="lazy"></span>

At small sizes the host decides: at 256 tokens a queued `jax.jit` step takes 0.12 ms, while
torch.compile and DeferAndFuse need about 0.7 ms of host time, more than the work itself. At large
sizes the compiler decides: at 65,536 tokens, queued, JAX reached 182 TFLOP/s and
SingleTraceTrainer 167, against 86 for strict eager. The 9% between the two one-program modes is
the GELU, which the last part comes back to.

<span class="only-light"><img src="/img/posts/20261202/mlp_sweep.png" alt="MLP train throughput by tokens per step: JAX jit reaches 182 TFLOP/s and SingleTraceTrainer 167, strict eager stays under 90; at 256 tokens every mode is far below peak" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/mlp_sweep-dark.png" alt="MLP train throughput by tokens per step: JAX jit reaches 182 TFLOP/s and SingleTraceTrainer 167, strict eager stays under 90; at 256 tokens every mode is far below peak" loading="lazy"></span>

What each mode launches for one transformer-block training step:

<span class="only-light"><img src="/img/posts/20261202/timeline_block.png" alt="Device timeline of a transformer-block train step: JAX jit launches one XLA program per step, torch.compile 5, DeferAndFuse 22 and strict eager 65" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/timeline_block-dark.png" alt="Device timeline of a transformer-block train step: JAX jit launches one XLA program per step, torch.compile 5, DeferAndFuse 22 and strict eager 65" loading="lazy"></span>

## What is left at one program: attention and defaults

With the copy fixed, the trainer's GPT step took 14.7 ms against 12.7 for `jax.jit`, each one
program with the TPU busy the whole step. What is left is what goes into the program. Every
TorchTPU row from here on uses the `non_blocking` copy.

**The attention.** While it traces, SingleTraceTrainer limits `F.scaled_dot_product_attention` to
TorchTPU's StableHLO lowering
([`single_trace_trainer.py`](https://github.com/google-pytorch/torch_tpu/blob/68fdc954ae6a0f3c3becacc31d5bbd1bd30fce5a/src/torch_tpu/_internal/optimizers/single_trace_trainer.py#L102-L105)),
so TorchTPU's own FlashAttention kernel never runs in it. In 0.3.0 that lowering writes the softmax
as `exp / sum`
([3bafaf87](https://github.com/google-pytorch/torch_tpu/commit/3bafaf878f9d931c9ccb5539cdc6cef1844c9cff)),
the form that, in the commit's words, enables XLA's `MatchSoftmax` ("online-softmax") fusion.
That pass lives in libtpu, the TPU compiler: it replaces the matmul-softmax-matmul pattern with
libtpu's own Pallas attention kernel, an opaque `tpu_custom_call` that XLA doesn't fuse into its
neighbors. The trainer's compiled step has 6 such calls, one per layer, with 36 `copy` operations tied to them.

A libtpu flag turns that rewrite off: `--xla_tpu_enable_flash_attention=false` in
`LIBTPU_INIT_ARGS`. With it, the Pallas calls were gone from the trainer's step, the copies tied to
attention dropped from 36 to 24, and the step went from 14.7 to 12.2 ms, 4% faster than `jax.jit`'s
12.7 (which the flag didn't move). The rewrite cost 2.5 ms of TPU time per step at sequence 256. At
sequence 1024 it paid off slightly instead (74.9 ms with it, 75.5 without), so the flag is a
setting to measure, not a default to copy.

**Identical code.** With attention written out identically on each side (scores in bf16), JAX
stayed ahead, and most of that is two defaults: excess precision and the GELU. XLA may keep the
intermediates of a fusion in fp32 instead of rounding to bf16 after every operation
(`allow_excess_precision`); it is on in JAX and off in TorchTPU, and off is slower, because every
fusion carries extra rounding instructions. `jax.nn.dot_product_attention`, JAX's default, also
keeps the attention scores in fp32 for bf16 inputs (its source asks for fp32 output from the score
matmul):

| GPT step, sequence 256 | `jax.jit` | SingleTraceTrainer |
|---|---:|---:|
| each framework's defaults | 12.7 ms | 14.7 ms |
| defaults, libtpu's softmax rewrite off | 12.7 ms | **12.2 ms** |
| attention scores in fp32 | **12.7 ms** | 15.8 ms |
| written-out attention, each side's excess-precision default | **10.2 ms** | 12.5 ms |
| written-out, excess precision on in both | **10.2 ms** | 12.2 ms |
| written-out, excess precision off in both | **11.5 ms** | 12.5 ms |
| written-out, ReLU instead of GELU in both | **10.2 ms** | 10.8 ms |
| written-out ReLU, excess precision on in both | **10.2 ms** | 10.6 ms |
| written-out ReLU, excess precision off in both | **10.8 ms** | **10.8 ms** |

With written-out attention, JAX was 20-22% faster with excess precision on in JAX, and 8% faster
with it off in both. Turning it on in TorchTPU barely moved the trainer (12.5 to 12.2 ms) while it
moved JAX by 1.3 ms, and I don't know why. The GELU is the other part: the two frameworks lower the
tanh GELU differently, and with ReLU the gap fell to 6%. With attention, activation and excess
precision all matched, they were level with excess precision off (10.8 ms each) and JAX was 4% ahead
with it on. The two defaults overlap, so their shares don't add up. (The
fp32-score row upcasts q and k before the matmul in TorchTPU, which moves more bytes than JAX's bf16-in,
fp32-out matmul, so it probably overstates the gap.)

The GELU difference is in the lowering. JAX's `jax.nn.gelu(approximate=True)` is
`0.5x(1 + tanh(u))`; TorchTPU lowers `F.gelu(approximate="tanh")`, an identical function, as
`x / (1 + exp(-2u))`, in every mode I dumped, torch.compile included. On the MLP training step at
65,536 tokens it is what separated the two one-program modes: with ReLU in both, the trainer was
within 1% of JAX.

Excess precision also matters outside the GPT: on the fused
128-operation chain JAX took 0.36 ms on the TPU and torch.compile 0.71 ms, and flipping the flag on
each side (`XLA_FLAGS=--xla_allow_excess_precision=false` in JAX,
`torch.tpu.allow_excess_precision = True` in TorchTPU) swapped the two times. A warm PyTorch
compile cache ignores that setting, because it reuses programs compiled under the old one.

Longer sequences make the attention kernel matter more. At sequence 1024 (width 768, 12 heads,
6 layers, batch 16 for 16,384 tokens per step, 300 steps), with MFU as defined in the next section:

| GPT step, sequence 1024 | `jax.jit` | SingleTraceTrainer |
|---|---:|---:|
| each side's default attention | 78.6 ms (33% MFU) | **74.9 ms** (35%) |
| written-out attention on each side, scores in bf16 | **65.4 ms** (40%) | 80.6 ms (32%) |
| JAX's Pallas splash attention, trainer's SDPA | **45.7 ms** (57%) | 74.9 ms (35%) |

With splash attention JAX's step was 1.64 times as fast as the trainer's best, and splash doesn't
run inside SingleTraceTrainer yet. At sequence 256 it had made JAX slower (13.7 against 12.7 ms),
so where it starts to pay off lies in between.

## From 10.2 to 46.9 ms on the same GPT

Back at sequence 256, here is the whole GPT run, 1,000 steps on one TPU v5e chip. MFU is model
FLOPs utilization: the share of the chip's 197 TFLOP/s peak that the step's model FLOPs (matmuls and
attention, counted without a causal discount) reach. `jax.jit` steps also run a tiny second program
that stages the inputs; the table counts the step itself.

| Framework / mode | ms per step | MFU | Programs per step |
|---|---:|---:|---:|
| `jax.jit`, attention written out (scores in bf16) | **10.2** | **58.0%** | 1 |
| SingleTraceTrainer, libtpu's softmax rewrite off | 12.2 | 48.5% | 1 |
| `jax.jit` with `jax.nn.dot_product_attention` (fp32 scores, the default) | 12.7 | 46.6% | 1 |
| SingleTraceTrainer | 14.7 | 40.3% | 1 |
| `torch.compile`, attention written out | 18.4 | 32.2% | 5 |
| DeferAndFuse | 23.4 | 25.2% | 169 |
| strict eager | 39.3 | 15.0% | 444 |
| `torch.compile` | 46.9 | 12.6% | 6 |

Every TorchTPU row uses the `non_blocking` copy; with a plain `.to("tpu")` they were 0.9-3.0 ms
slower. Against JAX's default attention, torch.compile takes 3.7
times as long per step and strict eager 3.1 times; the 4.6x in the introduction is torch.compile
against the fastest row.

As for training quality: over the last 100 steps, three batch orders gave losses of 1.38-1.45 in
JAX and in SingleTraceTrainer, and DeferAndFuse landed in that range on the two orders I ran it
on. torch.compile did on order 1 but ended at 1.50 on order 11, where JAX and the trainer gave 1.40 (one run each, so I can't say whether that is more than noise). Strict eager ended
higher, at 1.55 (1.41 when compiled at `-O2`); I didn't look into why.

<span class="only-light"><img src="/img/posts/20261202/loss_curves.png" alt="bf16 GPT training loss over 1,000 steps: JAX jit and SingleTraceTrainer curves overlap within the spread of three batch orders" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/loss_curves-dark.png" alt="bf16 GPT training loss over 1,000 steps: JAX jit and SingleTraceTrainer curves overlap within the spread of three batch orders" loading="lazy"></span>

What I would do, though everything here is one v5e chip and one small GPT:

- **If you keep PyTorch code,** train with `SingleTraceTrainer` and copy batches with
  `non_blocking=True`. For a forward pass, torch.compile and DeferAndFuse also make one program.
  Under torch.compile, write attention as plain operations. Before comparing against JAX, check
  whether your attention became a custom call: on this GPT one libtpu flag took the trainer from
  14.7 to 12.2 ms, and at sequence 1024 it made the trainer slower.
- **If you write JAX,** `jax.jit` the whole step, choose the attention precision on purpose (it
  moved JAX from 12.7 to 10.2 ms here), and try splash attention once sequences get long.
- **In either,** count the programs per step in a profile before tuning anything, and check which
  defaults you are comparing (excess precision alone was 2x on a fused chain). The program count
  separated the one-program modes from the rest, but it didn't order the modes in between:
  DeferAndFuse, at 169 programs, beat torch.compile at 6.

Two questions stay open: why excess precision moves JAX by 1.3 ms and the trainer by 0.3 (so with
it on in both, JAX stays 4% ahead on matched code), and why SingleTraceTrainer slows down with
batches already on the device. I didn't measure v6e or multi-chip training. Four of the TorchTPU
findings are upstream issues, all still present in 0.3.0: the GELU lowering
([#7277](https://github.com/google-pytorch/torch_tpu/issues/7277)), splash attention inside
SingleTraceTrainer ([#7278](https://github.com/google-pytorch/torch_tpu/issues/7278), with a fix in
[#7281](https://github.com/google-pytorch/torch_tpu/pull/7281)), the compile cache ignoring the
excess-precision setting ([#7280](https://github.com/google-pytorch/torch_tpu/issues/7280), fix in
[#7282](https://github.com/google-pytorch/torch_tpu/pull/7282)), and the copies around SDPA under
torch.compile ([#7279](https://github.com/google-pytorch/torch_tpu/issues/7279)).

**My take.** TorchTPU is clearly a big step for TPU access: people who train with PyTorch on GPUs
can now move to a TPU without rewriting their model in another framework, and for a release this
young it already feels remarkably complete. JAX, built up on TPUs over many years, is still the more
stable and polished of the two, and I expect it to keep serving as TorchTPU's north star: the
reference for what a TPU program should look like. I look forward to TorchTPU closing the gap
quickly, and to JAX staying as compelling and powerful as it is today.

The benchmarks, the raw results, the notes on the TorchTPU code behind the causes above, and the
commands to rerun every number are in
[the repo](https://github.com/bzantium/jax-vs-torchtpu#reproduce).

## Further reading

- [TorchTPU execution model](https://torchtpu.readthedocs.io/en/latest/torchtpu_execution_model/)
- [Introducing TorchTPU](https://pytorch.org/blog/introducing-torchtpu/)
- [JAX: just-in-time compilation](https://docs.jax.dev/en/latest/jit-compilation.html) and
  [asynchronous dispatch](https://docs.jax.dev/en/latest/async_dispatch.html)
- [How to Scale Your Model: TPUs](https://jax-ml.github.io/scaling-book/tpus/)
- [Cloud TPU v5e](https://docs.cloud.google.com/tpu/docs/v5e)
