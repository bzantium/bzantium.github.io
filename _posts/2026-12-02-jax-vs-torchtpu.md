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
same compiler JAX uses. So a PyTorch user looking at TPUs has a choice: rewrite the training loop in
JAX, or keep the PyTorch code and pick one of TorchTPU's execution modes. Both frameworks hand the
same compiler the same matrix multiplications, so it is fair to expect the choice not to matter
much.

I ran the same models with the same weights and the same batches through JAX and TorchTPU on one
TPU v5e chip, and profiled what each one actually launches on the device. The arithmetic matched:
at full precision the first-step loss was identical, and gradients agreed to under 1e-5. The speed
did not: the slowest mode took 4.6 times as long per step as the fastest. The gap comes from two
questions: how many compiled programs one training step turns into, and what goes into each of
them.

This post builds a small model of what a TPU runs, then walks through each execution mode with an
experiment that shows how it splits a step into programs, and ends with what still separates the
two one-program modes.

> **TL;DR: JAX 0.12.1 and TorchTPU 0.3.0 on one TPU v5e chip**
> - **Trace the whole training step into one program.** `jax.jit(train_step)` and TorchTPU's
>   `torch.tpu.optimizers.SingleTraceTrainer` both do. A char-level GPT ran at 12.7 ms per step in
>   `jax.jit` and 14.7 ms in the trainer; TorchTPU's other modes took 23-47 ms (18.4 ms for
>   torch.compile with attention written out).
> - **Copy batches with `non_blocking=True`.** In TorchTPU 0.3.0 a plain `.to("tpu")` waits until
>   the TPU has finished everything queued before it, so the host can't run ahead. With
>   `non_blocking=True` the trainer's step went from 17.7 to 14.7 ms.
> - **TorchTPU's default (strict eager) runs every operator as its own program:** 444 per step here.
> - **DeferAndFuse** (`TORCH_TPU_DEFER_AND_FUSE=1`) fuses a forward pass into one program, but cuts a
>   training step apart, by all appearances at every deferred tensor that several results share:
>   169 programs per step.
> - **`torch.compile(backend="tpu")`** captures a training step as several graphs (6 programs per
>   GPT step); its compiled GPT step ties 72 layout copies to `F.scaled_dot_product_attention`,
>   and writing attention out as plain operations took the step from 46.9 to 18.4 ms.
> - **At one program, what the trainer's attention compiles to sets the order against `jax.jit`.**
>   In TorchTPU 0.3.0 libtpu rewrites the trainer's attention into its own kernel, which cost
>   2.5 ms per step here; with that rewrite turned off the trainer ran at 12.2 ms, 4% ahead of
>   `jax.jit`.
> - **With the same attention code on both sides, JAX stayed ahead,** by 22% with each side's
>   defaults. Two more defaults explain it: with the GELU swapped for ReLU (the two lower the GELU
>   differently) and excess precision off in both, the two ran level, 10.8 ms each.

## What a TPU runs

Later sections refer back to a few parts of the chip, so here they are once. A TPU v5e
chip has one TensorCore. Inside it:

- **The MXU** (matrix unit): four 128x128 systolic arrays that multiply bf16 and accumulate in
  fp32, 197 TFLOP/s in total. Matrix multiplications go here.
- **The VPU** (vector unit): everything elementwise, such as adds and conversions
  between bf16 and fp32.
- **VMEM**: an on-chip scratchpad the compiler manages. Data comes in from HBM, gets computed on,
  and goes back.
- **HBM**: 16 GiB at 819 GB/s. At 197 TFLOP/s, an operation needs about 240 FLOPs per byte it reads
  or writes before the MXU, not the memory, is what limits it.

The TPU does not launch kernels one at a time from the host the way a GPU stream does. It runs
**compiled XLA programs**: the host hands it a program and its inputs, and the chip runs the whole
program. Inside one program XLA can fuse elementwise work into the matrix multiplication that
feeds it, keep intermediates in VMEM instead of writing them to HBM, and overlap memory traffic
with compute. Between programs it can do little of that: every program boundary writes its outputs
to HBM, and the host has to launch the next program.

That gives two costs to watch in every mode below:

1. **Launch cost.** Each program costs the host some time to dispatch. When programs are small,
   the TPU waits.
2. **Lost fusion.** Work split across programs makes extra round trips to HBM.

So the question for each framework is: how many programs does one step become, and how much work
does each one hold?

{% include anim.html src="/img/posts/20261202/program_boundaries_anim" alt="On one clock, one XLA program reads its input once, runs the three operations through VMEM and finishes first; three programs each wait for a launch and a round trip through HBM and finish later (schematic)" %}

## One chip, six execution modes

Everything ran on a Colab TPU v5e-1 runtime (one chip) with JAX 0.12.1 and TorchTPU 0.3.0 on
PyTorch 2.15.0 (CPU build), libtpu 0.0.53.2. Every process preloaded tcmalloc, which TorchTPU 0.3.0
warns about when it is missing; without it the default-setting GPT rows moved by 5% or less
(the trainer with batches already on the device by 12%). One difference in the environment: JAX sets `--xla_tpu_use_enhanced_launch_barrier=true` in `LIBTPU_INIT_ARGS` at import
on this image, and TorchTPU doesn't. Flipping it on either side moved the GPT step by 1.5% or less.
Each framework and mode ran in its own process, because TorchTPU reads its execution mode once at
import and only one process can hold the TPU.

| Mode | What it does | Default or opt-in |
|---|---|---|
| `jax.jit` | traces the function once and compiles it into one XLA program | the usual way to run JAX |
| JAX eager | the same function without `jax.jit`: about one small program per primitive | default when you don't jit |
| TorchTPU strict eager | one program per PyTorch operator, compiled at a lower optimization level | TorchTPU default |
| TorchTPU DeferAndFuse | records operators without running them until a result is needed, then compiles what it collected | opt-in, `TORCH_TPU_DEFER_AND_FUSE=1` |
| `torch.compile(backend="tpu")` | Dynamo (PyTorch's bytecode-level graph capture) turns Python into graphs, each compiled as one program | opt-in |
| `SingleTraceTrainer` | traces forward, backward and optimizer into one graph with PyTorch's `make_fx` tracer and compiles it | opt-in, `torch.tpu.optimizers` |

The workloads: a chain of 128 elementwise operations, a transformer MLP block, a transformer block
training step, and a char-level GPT (6 layers, width 384, sequence 256, batch 64) trained for 1,000
steps with AdamW in bf16. The GPT starts from the same NumPy weights on both sides and sees the
same batches in the same order. Benchmark times are medians after warmup, with a device
synchronize before the clock stops; GPT step times are the mean over 997 steps after 3 warmup steps,
in a loop that reads the loss on the host every 50 steps. "Queued" means calls issued back to back
with one synchronize at the end (20 calls in the benchmarks; 50 steps in the GPT loop), which is
how a training loop runs; "per call" means a synchronize after every call. Program counts come
from profiles (`jax.profiler` and `torch.profiler`) of a few steps with a synchronize after each,
counting the XLA modules on the TPU's timeline.

The MLP block is written the way each framework is usually written. In JAX, a function of its
parameters, with the weights stored (in, out):

```python
def rms(x, g):
    xf = x.astype(jnp.float32)
    return (xf * jax.lax.rsqrt(jnp.mean(xf * xf, -1, keepdims=True) + 1e-6)).astype(x.dtype) * g

def mlp_block(params, x):            # x: (tokens, 1024), bf16
    w1, b1, w2, b2, g = params       # w1: (1024, 4096), w2: (4096, 1024)
    h = jax.nn.gelu(rms(x, g) @ w1 + b1, approximate=True)
    return x + h @ w2 + b2
```

In PyTorch, a module with `nn.Linear` layers, which store their weights (out, in):

```python
def rms(x, g):
    xf = x.float()
    return (xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + 1e-6)).to(x.dtype) * g

class MLP(torch.nn.Module):
    def __init__(self, d=1024, f=4096):
        super().__init__()
        self.g = torch.nn.Parameter(torch.ones(d))
        self.fc1 = torch.nn.Linear(d, f)
        self.fc2 = torch.nn.Linear(f, d)

    def forward(self, x):            # x: (tokens, 1024), bf16
        return x + self.fc2(F.gelu(self.fc1(rms(x, self.g)), approximate="tanh"))
```

The GPT uses the same pieces in each layer, with (in, out) weights on both sides; its full code
is in [`bench/train_jax.py`](https://github.com/bzantium/jax-vs-torchtpu/blob/main/bench/train_jax.py)
and [`bench/train_torch.py`](https://github.com/bzantium/jax-vs-torchtpu/blob/main/bench/train_torch.py).

Before comparing speed, I checked that both sides compute the same thing. In fp32 with matmul
precision "highest", the first-step loss of strict eager, DeferAndFuse, torch.compile and
SingleTraceTrainer was identical to JAX's (4.905652), the worst gradient differed by 6.4e-6
relative to its scale, and `optax.adamw`, `torch.optim.AdamW` and `torch.tpu.optimizers.AdamW`
produced the same parameters to within 6e-7 after three steps on the same gradients. At that
precision the two frameworks do the same arithmetic, so the speed differences below come from how
the work is split and compiled. The bf16 defaults do differ, in attention and in how much precision
fusions keep; the last part of the post comes back to them.

## One program per operator: the eager modes

Strict eager is TorchTPU's default. Every PyTorch operator becomes a small XLA program, compiled
once per operator and shape and cached. JAX without `jit` does the same per primitive.

On the 128-operation chain over a 4096x4096 bf16 array, both launch 128 programs and take the
same time: 13.7 ms in JAX eager and 13.8 ms in strict eager, of which 13.2 ms is the TPU working in
both. On a tiny 8x128 array, where the TPU has almost nothing to do, the call costs 7.4-9.8 ms in both
(58-77 µs per operation): 8.0 ms in JAX eager and 8.8 ms in strict eager with the scalars passed
as Python numbers, 9.8 and 7.4 ms with them passed as arrays. Per-operator dispatch costs
about the same in both frameworks.

Where eager modes differ is everything around the operators. Taking gradients in JAX eager means
tracing `jax.value_and_grad` in Python on every call: an MLP training step spent 13.6-14.6 ms of
host time per step at every size up to 16,384 tokens. PyTorch's autograd records the
backward pass as the forward runs, so strict eager's host time was 1.0-1.4 ms per step.

Even with cheap dispatch, eager modes pay the second cost. An MLP forward pass (RMSNorm, two
matmuls, GELU, residual, 2048 tokens) is 12 programs in strict eager and one in `jax.jit`, and the
TPU spends 0.47 ms on it against 0.20 ms. Each of the 12 writes its result to HBM for the next to
read.

Strict eager also compiles each operator's program at a lower optimization level (`-O1`). A lone
8192x8192 bf16 matmul ran at 158 TFLOP/s in strict eager against 177 in JAX, and compiling the
GPT's 444 programs at `-O2` brought its step from 40.7 to 31.8 ms (both with the plain `.to("tpu")` copy). The TPU was busy for 96% of
strict eager's GPT step, so on that model the time goes to the programs themselves more than to
launching them.

## One program per function: jax.jit

`jax.jit` traces the Python function once into a graph of primitives (the jaxpr), and XLA compiles
the whole graph into one program. The MLP forward pass has 26 primitives; the compiled program has
8 fusions and 2 matrix multiplications, and runs in 0.20 ms on the TPU. A training step written as
one function (forward, `jax.value_and_grad`, optimizer update) becomes one program too:

```python
@jax.jit
def train_step(params, opt_state, batch):
    loss, grads = jax.value_and_grad(loss_fn)(params, batch)
    updates, opt_state = optimizer.update(grads, opt_state, params)
    return optax.apply_updates(params, updates), opt_state, loss
```

The price is compile time per input shape. The MLP over 24 different sequence lengths compiled 24
programs, about 0.5 s each, and then ran all 24 in 4.9 ms on the second pass.

Tracing also decides what Python values mean. In the chain written with Python constants, 64
repetitions of `x = x * 1.0001 + 0.0001`, JAX turns the constants into bf16 values while tracing,
and `1.0001` rounds to `1.0` in bf16, so every multiply does nothing and the compiler is free to
drop it. The chain then took 0.19 ms on the TPU, against 0.36 ms for
the same chain with its scalars passed as arrays. TorchTPU's eager modes pass Python scalars to the
program as runtime arguments (`f64[]` parameters in the HLO, the program text XLA compiles), so
nothing folds and all 128 operations run. `torch.compile` bakes them in like JAX does. A benchmark
of elementwise code can measure the constant folder rather than the framework if the constants are
Python numbers.

## Deferring work: DeferAndFuse

DeferAndFuse is TorchTPU's middle ground. Operators don't run when Python calls them; they are
recorded, and when something needs a result (a `.item()`, a synchronize, a copy to the host), the
recorded operators are compiled and run. Below, a **result** is a tensor the code goes on to use
outside the recorded work: one it reads, returns or keeps (a loss, a gradient). On the MLP forward
pass this works as intended: one program, 0.24 ms on the TPU, against 12 programs in strict eager.

A training step is a different story. The transformer block's step became 22 programs, and the
GPT's 169. To find out where DeferAndFuse draws the boundaries, I ran a small MLP through a set of
cases and counted programs per call:

| Case (deferred tensor `h = x @ w1`) | Programs |
|---|---:|
| forward pass only, with or without gradient tracking | 1 |
| `h` feeds two results: `gelu(h).sum()` and `(h * 2).sum()` | 3 |
| `h` feeds two branches that join into one result: `(gelu(h) + h * 2).sum()` | 1 |
| `h` is itself a result and also feeds `gelu(h).sum()` | 1 |
| two independent results that share nothing | 1 |
| forward and backward of the MLP (no optimizer step) | 7 |
| the same gradients written out by hand, no autograd | 7 |

<span class="only-light"><img src="/img/posts/20261202/fuse_split.png" alt="DeferAndFuse: when a deferred tensor h feeds two separate results it becomes its own program and each result gets one, three programs; when the branches rejoin into one result, one program" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/fuse_split-dark.png" alt="DeferAndFuse: when a deferred tensor h feeds two separate results it becomes its own program and each result gets one, three programs; when the branches rejoin into one result, one program" loading="lazy"></span>

The rule these cases point to: **a deferred tensor that is not itself a result, but that two or
more separate results need, ends a graph.** DeferAndFuse moves it into its own program and gives
each result a program of its own. Branching inside one result, such as a residual connection,
stays in one program. A backward pass needs the forward activations for the loss and for several
gradients, which are separate results, so a training step is full of such tensors. The last two
rows show that it is the shape of the computation, not autograd: hand-written gradients split the
same way. I inferred the rule from these cases; TorchTPU's documentation doesn't state it.

A second mechanism cuts loops: DeferAndFuse detects repeated sequences of operators, so the
128-operation chain came out as 64 programs of two. An internal flag turns that detection off; the
transformer block's step then had 24 programs instead of 22.

Deferring also moves the launch cost. In the transformer block, the profile shows about 3.4 ms of
idle TPU per step in DeferAndFuse (2.27 ms of gaps inside the step and 1.16 ms between steps),
against 0.9 ms in strict eager and 0.35 ms in JAX. In the 0.3.0 timeline one small program
(0.26 ms) runs first, then the TPU waits 2.2 ms for the next one. A host profile on the earlier
TorchTPU release put that wait in the host materializing the recorded graph, program by program;
I didn't profile the host again on 0.3.0. In a loop that doesn't read results every step, most of that is hidden: queued, the step
took 3.1 ms instead of 5.9.

## Capturing graphs: torch.compile

`torch.compile(backend="tpu")` lets Dynamo capture the Python function into graphs of PyTorch
operators (FX graphs) and compiles each graph into one program. On the MLP forward pass it gives one
program (0.19 ms on the TPU).

A training step written the usual PyTorch way doesn't become one graph:

```python
@torch.compile(backend="tpu")
def train_step(batch):
    opt.zero_grad(set_to_none=True)
    loss = model(batch)
    loss.backward()
    opt.step()
    return loss
```

Dynamo has graph breaks here: points where it stops capturing, runs Python, and starts a new
graph. Its graph-break log (`TORCH_LOGS=graph_breaks`) names three: `Optimizer.zero_grad` is on
Dynamo's skip list, the optimizer step calls `torch._dynamo.graph_break()` itself, and
`loss.backward()` can't run inside the compiled function because it would consume the autograd
graph of tensors the function returns. The transformer block's step ran as 5 programs, the GPT's
as 6. Turning on PyTorch's compiled autograd
(`torch._dynamo.config.compiled_autograd = True`), its usual fix for the backward break, changed
neither count, and the GPT step took 48.4 ms with it and without it (both with the plain copy).

The GPT exposed a second problem. Of torch.compile's 48.4 ms step, the TPU was busy for 46.0 ms.
The compiled programs name where much of it goes: the HLO metadata ties 72 `copy` operations, 48 in
the forward and 24 in the backward, to `F.scaled_dot_product_attention`, 54 of them to its
`as_strided` and `as_strided_inverse` views (StableHLO, the form TorchTPU hands to XLA, has no strided views, so views
become copies). With attention written as a plain matmul, softmax and matmul, none of those copies
appear and the step went from 48.4 to 19.3 ms (46.9 and 18.4 with the `non_blocking` batch copy
that the next section explains). That is still almost twice JAX's 10.2 ms with the
same attention, and not because of launches: its 5 programs kept the TPU busy for 17.3 ms of each
step. The extra time is inside the programs; I didn't break it down. (`torch.optim.AdamW` under
torch.compile also needed `capturable=True`, or the compiled graph got a CPU tensor for the step
counter.)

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

The GPT step became one program, like JAX's, and ran in 17.7 ms as I first wrote it, with a plain
`.to("tpu")` for each batch, against 12.7 ms for `jax.jit`. The profile showed the TPU busy for
14.6 ms of it, and the host spent 17.3 ms of every step inside the call. The copy was the reason.
In TorchTPU 0.3.0 a blocking copy from the host waits until the TPU has finished everything queued
before it, the way a CUDA stream behaves: the copy code records the transfer on the stream and then
synchronizes the whole stream
([`cpu_to_tpu.cc`](https://github.com/google-pytorch/torch_tpu/blob/68fdc954ae6a0f3c3becacc31d5bbd1bd30fce5a/csrc/ops/copy_from/cpu_to_tpu.cc#L165-L177),
from commit [7862132e](https://github.com/google-pytorch/torch_tpu/commit/7862132e494be3f7aba40760227f651344d745cd),
"Define and apply eager blocking semantics"). So the host could not prepare step N+1 while the TPU
ran step N. With `non_blocking=True` the copy is recorded and the call returns (the batch is first
copied into pinned memory if it isn't pinned). The step went from 17.7 to 14.7 ms and the host time
per step from 17.3 to 1.8 ms; pinning the batch myself gave the same. That the blocking copy is
what changed comes from reading the code; that `non_blocking=True` removes the wait is measured.
JAX's `jnp.asarray` copy is asynchronous already, and its step time equals its TPU time.

Two things don't work inside the trainer yet: TorchTPU's own fused SGD (`aten._fused_sgd_` is not
functional, so tracing rejects it) and its splash attention op, a TPU attention kernel written by
hand in Pallas, JAX's language for TPU kernels; its autograd function lacks the `setup_context` the
trace needs.

One setup was slow. With every batch put on the device up front, the trainer's step took 27.2 ms
(2 programs instead of 1), though the TPU's work per step stayed at 14.6 ms; JAX's step barely
changed. I didn't find the cause; copying each batch from the host avoids it.

The MLP training step shows the same groups at every size from 256 to 65,536 tokens: one-program
modes first, then torch.compile and DeferAndFuse (which trade places with size), then strict
eager. Peak memory at 16,384 tokens: the trainer 198 MiB (XLA's plan for JAX's program: 192 MiB),
DeferAndFuse 616, torch.compile 695 and strict eager 1,188.

<span class="only-light"><img src="/img/posts/20261202/programs_per_step.png" alt="MLP train step at 16,384 tokens: JAX jit and SingleTraceTrainer run one XLA program per step and are fastest; DeferAndFuse, torch.compile and strict eager run 12, 5 and 29 programs and are 1.3 to 2.2 times slower" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/programs_per_step-dark.png" alt="MLP train step at 16,384 tokens: JAX jit and SingleTraceTrainer run one XLA program per step and are fastest; DeferAndFuse, torch.compile and strict eager run 12, 5 and 29 programs and are 1.3 to 2.2 times slower" loading="lazy"></span>

At small sizes the host decides. At 256 tokens a queued `jax.jit` step takes 0.12 ms. `jax.jit`
returns from a call in 0.05 ms and SingleTraceTrainer in 0.24 ms; torch.compile and DeferAndFuse
need about 0.7 ms of host time, more than the work itself. At large sizes the compiler decides: at
65,536 tokens, queued, JAX reached 182 TFLOP/s and SingleTraceTrainer 167, against 86 for strict
eager. The 9% between the two one-program modes is the GELU, which the last part comes back to:
with ReLU instead, the trainer was within 1% of JAX.

<span class="only-light"><img src="/img/posts/20261202/mlp_sweep.png" alt="MLP train throughput by tokens per step: JAX jit reaches 182 TFLOP/s and SingleTraceTrainer 167, strict eager stays under 90; at 256 tokens every mode is far below peak" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/mlp_sweep-dark.png" alt="MLP train throughput by tokens per step: JAX jit reaches 182 TFLOP/s and SingleTraceTrainer 167, strict eager stays under 90; at 256 tokens every mode is far below peak" loading="lazy"></span>

Here is what each mode launches for one transformer-block training step, from the profiles:

<span class="only-light"><img src="/img/posts/20261202/timeline_block.png" alt="Device timeline of a transformer-block train step: JAX jit launches one XLA program per step, torch.compile 5, DeferAndFuse 22 and strict eager 65" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/timeline_block-dark.png" alt="Device timeline of a transformer-block train step: JAX jit launches one XLA program per step, torch.compile 5, DeferAndFuse 22 and strict eager 65" loading="lazy"></span>

## What is left at one program: attention and defaults

With the copy fixed, the trainer's GPT step took 14.7 ms against 12.7 for `jax.jit`, both one
program with the TPU busy the whole step. Every TorchTPU row from here on uses the `non_blocking`
copy, so both loops let the host run ahead.

**The attention.** SingleTraceTrainer limits `F.scaled_dot_product_attention` to TorchTPU's
StableHLO lowering while it traces
([`single_trace_trainer.py`](https://github.com/google-pytorch/torch_tpu/blob/68fdc954ae6a0f3c3becacc31d5bbd1bd30fce5a/src/torch_tpu/_internal/optimizers/single_trace_trainer.py#L102-L105)),
so TorchTPU's own FlashAttention kernel never runs in it. In 0.3.0 that lowering always writes the
softmax as `exp / sum`
([3bafaf87](https://github.com/google-pytorch/torch_tpu/commit/3bafaf878f9d931c9ccb5539cdc6cef1844c9cff)), the form that, in the
commit's words, enables XLA's `MatchSoftmax` ("online-softmax") fusion. Before that commit the
lowering kept heads narrower than 128 (this GPT's are 64) on a form that pass doesn't match.
`MatchSoftmax` is a pass in libtpu, the TPU compiler, not in TorchTPU: it finds the
matmul-softmax-matmul pattern and replaces it with libtpu's own Pallas attention kernel, which
the compiled program calls as a `tpu_custom_call` (an opaque kernel XLA doesn't fuse into its
neighbors). In the compiled step, the trainer's attention is now 6 such calls, one per layer,
with 36 `copy` operations tied to it.

libtpu has a flag that turns that rewrite off, `--xla_tpu_enable_flash_attention=false` in
`LIBTPU_INIT_ARGS`. With it, the Pallas calls were gone from the trainer's step, the copies tied to
attention dropped from 36 to 24, and the step went from 14.7 to 12.2 ms, 4% faster than `jax.jit`'s
12.7 (which the flag didn't move). So the cause of the Pallas calls comes from reading the code,
and the flag run measures what they cost: 2.5 ms of TPU time per step at sequence 256. At sequence
1024 the rewrite paid off slightly instead (74.9 ms with it, 75.5 without), so the flag is a
setting to measure, not a default to copy.

**The same code.** With attention written out the same way on both sides (scores in bf16), JAX
stayed ahead, and most of that is two defaults: excess precision and the GELU. XLA may keep the intermediates of a fusion in
fp32 instead of rounding to bf16 after every operation (`allow_excess_precision`); it is on in JAX
and off in TorchTPU, and off is slower, because every fusion carries extra rounding instructions.
`jax.nn.dot_product_attention`, JAX's default, also keeps the attention scores in fp32 for bf16
inputs (its source asks for fp32 output from the score matmul):

| GPT step, sequence 256 | `jax.jit` | SingleTraceTrainer |
|---|---:|---:|
| each framework's defaults | 12.7 ms | 14.7 ms |
| the same, libtpu's softmax rewrite off | 12.7 ms | **12.2 ms** |
| attention scores in fp32 | **12.7 ms** | 15.8 ms |
| same written-out attention, each side's excess-precision default | **10.2 ms** | 12.5 ms |
| the same, excess precision on in both | **10.2 ms** | 12.2 ms |
| the same, excess precision off in both | **11.5 ms** | 12.5 ms |
| written-out attention, ReLU instead of GELU in both | **10.2 ms** | 10.8 ms |
| the same, excess precision on in both | **10.2 ms** | 10.6 ms |
| the same, excess precision off in both | **10.8 ms** | **10.8 ms** |

With the same written-out attention, JAX was 20-22% faster with excess precision on in JAX, and
8% faster with it off in both. Turning it on in TorchTPU barely moved the trainer (12.5 to 12.2 ms)
while it moved JAX by 1.3 ms, and I don't know why. The GELU is the other part: the two frameworks
lower the same tanh GELU differently (below), and with ReLU in both the gap fell to 6%. With
attention, activation and excess precision all matched, the two were level when excess precision
was off in both (10.8 ms each) and JAX was 4% ahead when it was on in both. The two defaults
overlap, so their shares don't add up. The trainer's default, written-out, written-out with
excess precision on, and written-out ReLU rows each ran two batch orders, which matched to
0.01 ms; the matched-defaults rows ran once.

Two other suspects didn't explain it. TorchTPU's softmax computes bf16 input in fp32, while
`jax.nn.softmax` on bf16 scores doesn't ask for it; but writing the softmax out in bf16 in PyTorch
(`exp(s - max) / sum`) made the trainer slower (13.1 ms), and XLA computes the exponentials in fp32
in both compiled steps anyway. And no JAX step I dumped (default or written-out attention) and no
written-out trainer step contains a Pallas call, so the rewrite only touches the trainer's SDPA. (The fp32-score row upcasts q and k before
the matmul in TorchTPU, which moves more bytes than JAX's bf16-in, fp32-out matmul, so it probably
overstates the gap.)

At sequence 1024 (width 768, 12 heads, 6 layers, batch 16 for the same 16,384 tokens per step,
300 steps), the attention kernel mattered more. MFU in the table is model FLOPs utilization, the
share of the chip's 197 TFLOP/s peak that the step's model FLOPs reach (the last section has the
details):

| GPT step, sequence 1024 | `jax.jit` | SingleTraceTrainer |
|---|---:|---:|
| each side's default attention | 78.6 ms (33% MFU) | **74.9 ms** (35%) |
| the same written-out attention code, scores in bf16 | **65.4 ms** (40%) | 80.6 ms (32%) |
| JAX's Pallas splash attention, trainer's SDPA | **45.7 ms** (57%) | 74.9 ms (35%) |

The default row ran three batch orders on each side, which agreed to 0.01 ms. With splash
attention JAX's step was 1.64 times as fast as the trainer's best, and it doesn't run inside SingleTraceTrainer. At
sequence 256 it had made JAX slower (13.7 against 12.7 ms), so where it starts to pay off lies in
between.

Excess precision also matters outside the GPT. The fused 128-operation chain (scalars passed as
arrays, so nothing folds) took 0.36 ms on the TPU in JAX and 0.71 ms in torch.compile; turning the
flag off in JAX (`XLA_FLAGS=--xla_allow_excess_precision=false`) made JAX's 0.71 ms, and turning it
on in TorchTPU (`torch.tpu.allow_excess_precision = True`) made torch.compile's 0.36 ms. With a warm
PyTorch compile cache the flag did nothing under torch.compile, because the
on-disk cache reused programs compiled under the old setting; the settings compared in this post
come from processes with an empty cache.

The GELU is the other default. JAX's `jax.nn.gelu(approximate=True)` is `0.5x(1 + tanh(u))`;
TorchTPU lowers `F.gelu(approximate="tanh")`, the same function, as `x / (1 + exp(-2u))`, in every
mode I dumped, torch.compile included. What it costs depends on the mode and the weight layout. On
the MLP forward pass with `nn.Linear` weights, torch.compile took 0.19 ms on the TPU, the same as
with ReLU, and JAX 0.21; with weights stored (in, out), torch.compile took 0.24 ms and DeferAndFuse
0.20, against JAX's 0.20. On the MLP training step at 65,536 tokens the GELU is what separated the
two one-program modes: with ReLU in both, the trainer was within 1% of JAX.

One default the two share: fp32 matmuls run as a single bf16 pass unless you ask for more (JAX's
`default` precision, TorchTPU's `medium`), with 2.35e-3 relative error on a 4096x4096 product.
PyTorch on GPUs defaults to full fp32 (6e-7 relative error here at "highest"), so code ported from
GPUs gets about 4,000 times the matmul error on TPU unless it sets
`torch.set_float32_matmul_precision("highest")`.

## From 10.2 to 46.9 ms on the same GPT

The GPT, 1,000 steps on one TPU v5e chip, same weights and batches. MFU is model FLOPs utilization:
the share of the chip's 197 TFLOP/s peak that the step's model FLOPs (matmuls and attention,
counted without a causal discount) reach. `jax.jit` steps also run a tiny second program that
stages the inputs; the table counts the step itself.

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

Every row ran with at least two batch orders, which agreed to within 0.25 ms (the table gives
order 1). Every TorchTPU row uses the `non_blocking` copy; with a plain `.to("tpu")` they were 0.9-3.0 ms
slower. Against JAX's
default attention, torch.compile takes 3.7 times as long per step and strict eager 3.1 times; the
4.6x in the introduction is torch.compile against the fastest row.

The losses agree: over the last 100 steps, three batch orders gave 1.38-1.45 in JAX and 1.38-1.45
in SingleTraceTrainer. DeferAndFuse landed inside that range on both orders I ran it on;
torch.compile did on order 1 but ended at 1.50 on order 11, where JAX and SingleTraceTrainer
gave 1.40 (one run each, so I can't say whether that is more than noise). Strict eager
ended higher, at 1.55 (1.41 when compiled at `-O2`); I didn't look into why.

<span class="only-light"><img src="/img/posts/20261202/loss_curves.png" alt="bf16 GPT training loss over 1,000 steps: JAX jit and SingleTraceTrainer curves overlap within the spread of three batch orders" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261202/loss_curves-dark.png" alt="bf16 GPT training loss over 1,000 steps: JAX jit and SingleTraceTrainer curves overlap within the spread of three batch orders" loading="lazy"></span>

What I would do, though everything here is one v5e chip and one small GPT:

- **If you keep PyTorch code,** train with `SingleTraceTrainer` and copy batches with
  `non_blocking=True` (the plain copy cost the trainer 3 ms per step here). For a forward pass,
  torch.compile and DeferAndFuse both make one program. Under torch.compile, write attention as
  plain operations. Before comparing against JAX, check whether your attention became a custom
  call: on this GPT one libtpu flag took the trainer from 14.7 to 12.2 ms, and at sequence 1024
  the same flag made it slower. The trainer section lists what doesn't trace yet.
- **If you write JAX,** `jax.jit` the whole step, choose the attention precision on purpose (it
  moved JAX from 12.7 to 10.2 ms here), and try splash attention once sequences get long.
- **In either,** count the programs per step in a profile before tuning anything, and check the
  defaults you are comparing (excess precision alone was 2x on a fused chain). The program count
  separated the one-program modes from the rest, but it didn't order the modes in between:
  DeferAndFuse, at 169 programs, beat torch.compile at 6.

Two questions stay open: why excess precision moves JAX by 1.3 ms and the trainer by 0.3 (so with
it on in both, JAX stays 4% ahead on matched code), and why SingleTraceTrainer slows down with batches already on the device. I
didn't measure v6e or multi-chip training. Four of the TorchTPU findings are upstream issues. All
four still show on 0.3.0: the GELU lowering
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
