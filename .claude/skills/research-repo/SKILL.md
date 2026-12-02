---
name: research-repo
description: Set up and maintain the companion code repo for an experiment-based post on bzantium.github.io, so every number traces to a run and the repo can go public. Use when starting the repo for a new set of experiments, writing or running benchmarks, turning raw results into tables and figures, writing or fixing the repo README, or checking a repo before it goes public. Ships a template (timing harness with provenance, raw JSON to TSV to AUTO tables in docs/results.md, plotkit figures and cover, run script, secret check, CPU pipeline test).
---

# The companion code repo

A post built on experiments has a public code repo next to it. The post tells the story; the repo
holds everything needed to check and rerun it. Talk to the user in Korean; code, README, commits
and PRs are in English, with the same punctuation rules as posts (no "·", no em dash).

This skill is used on its own (a README fix, a pre-public check) and by `research-post`, which
calls it in Phase 0 (scaffold), Phase 1 (measurement design), Phase 2 (runs and results) and
Phase 4 (README and going public). Writing the post is `blog-post`; figures and covers are
`plotkit`.

Reference files:

- `references/measure.md`: how to measure so the numbers hold up, and the harness functions.
- `references/readme.md`: what good companion READMEs do, the section order, README rules.
- `references/publish.md`: the checklist before the repo goes public.

## Start from the template

The template is this skill's `template/` folder (the source is `~/project/skills/research-repo`,
with a synced copy in the blog repo's `.claude/skills/`; `~/.claude/skills/research-repo` links to
the source on the user's machines):

```bash
cp -r <this skill's folder>/template ~/project/<slug>
cd ~/project/<slug> && git init && sed -i "s/SLUG/<slug>/g" pyproject.toml README.md
uv sync --group dev && uv run pytest -q          # the CPU pipeline test must pass before real work
```

Then replace the placeholders in CAPITALS (README, `docs/results.md`, `pyproject.toml`, `LICENSE`
year) and `bench/example.py` with the real workloads. Keep the example's pattern.

## Layout

```
README.md            results at a glance (figure + table), reproduce, references, license
docs/results.md      every measured number, one place; the post and README quote only from here
docs/guide.md        the long version of "Reproduce" (optional)
docs/known_issues.md what still breaks, and the workaround if any
docs/notes.md        working notes (or archive/ for old material)
docs/figures/        name.png + name-dark.png from analysis/plots.py; cover PNGs from analysis/cover.py
bench/harness.py     timing and provenance (see references/measure.md)
bench/<workload>.py  one script per workload, each saving through harness.save / harness.failed
analysis/summary.py  raw JSON -> results/*.tsv -> AUTO tables in docs/results.md
analysis/plots.py    figures from results/*.tsv with plotkit (pinned by tag in pyproject.toml)
analysis/cover.py    the post's cover candidates and a contact sheet (plotkit covers)
scripts/run_all.sh   one run tag: every workload in its own process, then summary.py
scripts/check_secrets.sh  before going public
results/raw/<tag>/   what the benchmarks wrote, never edited by hand
results/*.tsv        tables with a source column; results/env.tsv is provenance per file
patches/             changes not yet released upstream, with the PR they belong to
tests/               the pipeline test, plus a test that shows the post's main claim if possible
```

When `research-post` runs the loop, its state files (`docs/brief.md`, `plan.md`, `ledger.md`,
`journal.md`) live in `docs/` too; move them to `archive/` before going public, or keep `brief.md`
as the design note if it reads well.

## How a number gets from a run to the post

1. A workload calls `harness.save(name, data, run=...)`. The JSON has the numbers, `_run` (the
   settings that vary: size, mode, dtype) and `_meta` (git SHA, time, platform, versions, the env
   vars that change behavior). A crash calls `harness.failed(...)`, so the dead end is recorded.
2. `scripts/run_all.sh` sets `RUN_TAG` (hardware and date, e.g. `v5e-2026-12-01`) and writes to
   `results/raw/$RUN_TAG/`, one process per workload.
3. `analysis/summary.py results/raw/<tag> ...` builds one TSV per table (each row's `source` names
   its run and file), `results/env.tsv`, and replaces each `<!-- AUTO:name -->` block in
   `docs/results.md`. Text outside the blocks is written by hand: the setup, what each table
   shows, why runs failed.
4. `analysis/plots.py` reads only the TSVs.
5. The post and the README quote `docs/results.md`. A number with no row there doesn't go in.

Commit raw results with the code that produced them (the SHA in `_meta` should match a commit).
Large traces and dumps stay out of git (`.gitignore`) and are linked from `docs/results.md`.

## Rules

- **Never type a number by hand** into `docs/results.md`, a TSV, a figure or the README.
- **Keep failed runs.** They are data, and the reviews in `research-post` look for them.
- **One commit per step that changes numbers**, with the run tag in the message.
- **Pin what you depend on:** plotkit by tag, framework versions in `docs/results.md`'s setup.
- **The README always has "Reproduce"**, run as written from a fresh clone before publishing. If
  the post has a "Try it yourself" section, it uses the same commands.
- **Nothing private in the repo:** no host names, local paths or tokens in results or logs
  (`references/publish.md`).
- **Going public is the user's decision.** Run the publish checklist, report, and wait.
