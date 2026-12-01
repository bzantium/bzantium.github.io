#!/usr/bin/env bash
# Run every benchmark for one run tag, then rebuild the tables.
#   RUN_TAG=v5e-2026-12-01 bash scripts/run_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
: "${RUN_TAG:?set RUN_TAG, e.g. <hardware>-<date>}"
export RUN_TAG
export GIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
export BENCH_OUT="results/raw/$RUN_TAG"
mkdir -p "$BENCH_OUT"
# One process per workload, so a crash or a warm cache in one can't affect the next.
for b in bench/example.py; do
  echo "== $b"
  (cd bench && BENCH_OUT="../$BENCH_OUT" python "$(basename "$b")") 2>&1 | tee "$BENCH_OUT/$(basename "$b" .py).log" \
    || echo "FAILED: $b (kept in $BENCH_OUT)"
done
python analysis/summary.py "$BENCH_OUT"
