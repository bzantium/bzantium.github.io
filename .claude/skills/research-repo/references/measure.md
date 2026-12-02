# Measuring so the numbers hold up

`template/bench/harness.py` implements the timing rules below; use it rather than timing by hand.

| Function | Measures | Use for |
|---|---|---|
| `timeit(fn, sync)` | latency: sync after every call, warm-ups discarded; median, min, max | one call as a user feels it |
| `timeit_pipelined(fn, sync, k)` | throughput: k calls, one sync, ms per call | training loops, anything that doesn't read results each step |
| `first_call(fn, sync)` | the first call, compile included | compile and retrace costs; run in a fresh process |
| `save(name, data, run)` / `failed(name, err, run)` | writes the result with `_run` settings and `_meta` provenance | every result, and every failure |


- **Warm passes.** TPU (XLA) compiles on first use, so the first pass includes compile time.
  Discard the first pass, then take the warm passes: at least one for a stable serving sweep, and
  several when timings are noisy (see the next rule). When
  first-call cost is the point (e.g. recompiles per shape), report it separately as "first call".
- **One machine, one version per comparison.** Record the hardware, software versions and every
  non-default flag or env var for each run, keyed by the run tag the result rows use (a file such
  as `results/env.tsv`, or columns in the results file). The common setup also goes at the top of
  `docs/results.md`.
- **Repeat and show spread.** Repeat warm runs that vary (seeds, noisy timings) and report median with
  min-max, or a band in the figure. Say how many repeats.
- **Synchronize before timing.** Async dispatch (JAX, TorchTPU, CUDA) returns before the device is
  done; pass a `sync` that waits (`block_until_ready()`, a device synchronize), and say so.
- **One process per workload and mode.** Caches, compiled programs and allocator state carry over
  inside a process; `scripts/run_all.sh` runs each benchmark in its own. Cold first-call numbers
  need empty compile caches.
- **Fair comparisons.** Each side runs the way its docs recommend, with its default settings
  unless the experiment is about a setting. Record every non-default flag in the run's env.
- **Check accuracy with speed.** A faster config needs a correctness or accuracy check on the same
  setup (a parity test against a reference, or a task score next to every throughput row).
- **Keep failed and dead-end runs.** They go in `results/` and `docs/results.md` with a line on
  why they failed; the interesting ones become sentences in the post.
- **Profile with a trace you can link.** Save XProf / profiler traces under `results/` and name
  the kernels or programs you quote exactly as they appear in the trace.
- **Rerun the README's Reproduce on a fresh machine** before publishing (and the post's "Try it
  yourself", if it has one), and state in the post what that run produced if it differs from the
  tables.
- **Headline numbers span runs.** A number the README or post leads with (a crossover, a
  speedup) comes from at least three runs, or is stated as the range the runs gave. On a machine
  without CPU pinning or with a shared accelerator, one run's exact value is not a result.
- **Every reduced run the README advertises works end to end.** If Reproduce offers a quick
  version (fewer sizes, one dtype), run it once and make sure `analysis/summary.py` and
  `analysis/plots.py` handle the smaller data (a missing crossover, one series) instead of
  crashing.
