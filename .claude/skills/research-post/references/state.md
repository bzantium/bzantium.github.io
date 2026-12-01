# State file templates

Copy these into the companion repo's `docs/` in Phase 0. Keep them short: they are for resuming
and for the reviewers, not for readers.

## docs/brief.md

```markdown
# Brief

- **Topic:** <one line>
- **Environment:** <hardware, accounts, tools>
- **Reader:** <who, what they already know>
- **Promise:** <the one sentence the reader should remember>
- **Main question:** <the question that pulls the reader through>
- **Narrative style:** <spine (+ borrowed style)>, because <why the material fits>
- **Hypotheses:**
  - H1: <a claim that the experiments can show false>
  - H2: ...
- **Structure:**

  | part | section | job | words |
  |---|---|---|---:|
  | <from the style's arc> | <...> | <...> | <...> |

- **One post or a series:** <one post, or how it splits>
- **Title candidates:** <3-4, recommended first>
- **Cover idea:** <the one idea the cover draws; two layout + surface pairs>
- **Out of scope:** <what the post won't cover>
- **Companion repo:** <working name until Gate A, then the approved name>

## Gate A

- **Approved:** <date, what the user approved or changed>
- **Compute cap:** <hardware> for at most <hours> h
```

## docs/plan.md

```markdown
# Experiment plan

| id | question (hypothesis) | setup | metric | repeats | est. h | status |
|---|---|---|---|---:|---:|---|
| E1 | H1: <...> | <workload, sizes, flags> | <what is measured> | 3 | 0.5 | open |
```

Status: `open`, `running`, `done` (with the results.md section), `dropped` (with a reason),
`needs approval` (outside the cap).

## docs/ledger.md

```markdown
# Review ledger

| id | stage | kind | sev | claim | action | status |
|---|---|---|---|---|---|---|
| E2-1 | experiments | experiment | high | <what is wrong or missing> | <what to do> | open |
```

Ids are `<P|E|D><round>-<n>` (plan, experiments, draft review); rounds are numbered across the
whole run, so ids never repeat. Status: `open`, `done` (with the commit or the plan id that closed
it), `needs approval` (an experiment outside the cap, for Gate B), `dropped` (with a reason).

## docs/journal.md

```markdown
# Journal

## Round <n>: <phase>, <date>

- **Ran:** <experiment ids>
- **Compute:** <hours this round> (total <h> of <cap> h)
- **Review:** <n> gaps confirmed (<high>/<medium>/<low>), <n> dropped by skeptics
- **Decisions:** <each judgment call, one line with the reason>
- **Next:** <the first thing the next round does>
```
