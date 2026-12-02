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
- **Cover idea:** <the one idea the cover draws, as a relation; its message line (not the title); five or six picture ideas, the three to draw>
- **Out of scope:** <what the post won't cover>
- **Companion repo:** <working name until Gate A, then the approved name>

## Gate A

- **Approved:** <date, what the user approved or changed>
- **Compute cap:** <hardware> for at most <hours> h
```

## docs/plan.md

```markdown
# Experiment plan

| id | question (hypothesis) | serves | thread | setup | metric | repeats | est. h | status |
|---|---|---|---|---|---|---:|---:|---|
| E1 | H1: <...> | <post section or sentence> | T1 | <workload, sizes, flags> | <what is measured> | 3 | 0.5 | open |
```

`serves` names where the result lands in the post; an experiment without one isn't run. `thread`
groups an experiment with its follow-ups (a follow-up keeps its parent's thread), so depth and
compute per thread can be counted.

Status: `open`, `running`, `done` (with the results.md section), `dropped` (with a reason),
`parked` (moved to Parked threads), `needs approval` (outside the cap).

## docs/ledger.md

```markdown
# Review ledger

| id | stage | kind | sev | claim | action | status |
|---|---|---|---|---|---|---|
| E2-1 | experiments | experiment | high | <what is wrong or missing> | <what to do> | open |
```

Ids are `<P|E|D><round>-<n>` (plan, experiments, draft review); rounds are numbered across the
whole run, so ids never repeat. Status: `open`, `done` (with the commit or the plan id that closed
it; a `scope` gap is done with the plan ids it closed or parked), `needs approval` (an experiment
outside the cap, for Gate B), `dropped` (with a reason).

## docs/journal.md

```markdown
# Journal

## Round <n>: <phase>, <date>

- **Ran:** <experiment ids>
- **Compute:** <hours this round> (total <h> of <cap> h; by thread: T1 <h>, T2 <h>)
- **Review:** <n> gaps confirmed (<high>/<medium>/<low>), <n> dropped by skeptics
- **Decisions:** <each judgment call, one line with the reason; threads closed or parked>
- **Next:** <the first thing the next round does>
```

## docs/notes.md: Parked threads

```markdown
## Parked threads

### <question>

- **Seen so far:** <what the runs showed, with result ids>
- **Next experiment:** <what would answer it>
- **Why parked:** <how it falls outside this post's promise>
- **Own post?** <could it carry a post of its own, and for which reader>
```

