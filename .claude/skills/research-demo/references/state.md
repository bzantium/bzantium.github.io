# State file templates

Copy these into the demo repo's `docs/` in Phase 0. Keep them short: they are for resuming and for
the reviewers, not for an audience.

## docs/brief.md

```markdown
# Brief

- **Idea:** <one line>
- **Platform and access:** <platform, SDK and version, project/account ids (no secrets), quotas, docs location>
- **Audience:** <who will see it, what they care about; "only me" is a valid answer>
- **Pitch:** <the one sentence the audience should remember>
- **Why this platform:** <the platform differences the demo exercises; what a comparable tool couldn't do>
- **What comparable products are used for:** <3-6 findings with sources>
- **What the research changed:** <for each finding that mattered: the pitch, beat or design choice it changed>
- **Scenario (story beats):**
  1. <a moment the audience sees>
  2. ...
- **Success criteria:**
  - S1: <observable, checkable by running the scenario>
  - S2: ...
- **Deliverables:** <chosen at Gate A, from references/deliverables.md>
- **Confidentiality terms:** <verbatim or close, with the source; "none" if none>
- **Budget:** <API cost or quota, compute, calendar time>
- **Non-goals:** <what the demo won't do>
- **Repo:** <working name until Gate A, then the approved name>

## Gate A

- **Approved:** <date, what the user approved or changed>
- **Budget cap:** <...>
- **Deliverables:** <...>
```

## docs/design.md

```markdown
# Design

## Components
| component | job | serves (beat / criterion) | platform feature used |
|---|---|---|---|

## Secrets and data flow
<for each secret: stored where → reaches what → never reaches what (model context, logs, repo, the agent's shell)>

## Trust boundaries
<for each untrusted input (web pages, messages, files, webhooks): enters where → can reach what → what stops it. Name concrete injection and exfiltration paths, including through destinations the design allows (a chat channel, an allowlisted site), not generic advice.>

## Failure modes
| failure | what the user sees | handling |
|---|---|---|

## Milestones
| id | milestone | beats | status |
|---|---|---|---|
| M0 | walking skeleton: the whole scenario end to end, crude | all | open |

## Safe checks
<commands reviewers may run without spending real budget or touching anything external: tests, dry runs, one cheap call>
```

## docs/blockers.md

```markdown
# Blockers and risks

| id | type | summary | repro | tried | class | status |
|---|---|---|---|---|---|---|
| R1 | risk | <assumption the design rests on> | <probe> | <result> | - | confirmed / refuted |
| K1 | blocker | <what stopped progress> | repros/K1.py | <attempts> | workaround / rescope / concept / platform | open / worked around / resolved / reported |
```

Risks (R) are found and probed in Phase 1; blockers (K) are hit during the build. `platform`
blockers keep their repro even after a workaround: they are the raw material for platform
feedback.

## docs/ledger.md

```markdown
# Review ledger

| id | stage | kind | sev | claim | action | status |
|---|---|---|---|---|---|---|
| B2-1 | build | reliability | high | <what is wrong or missing> | <what to do> | open |
```

Ids are `<D|B|P><round>-<n>` (design, build, polish review); rounds are numbered across the whole
run, so ids never repeat. Status: `open`, `done` (with the commit), `dropped` (with a reason),
`needs approval` (outside the budget or terms, for Gate B).

## docs/journal.md

```markdown
# Journal

## Round <n>: <phase>, <date>

- **Built:** <milestones or fixes>
- **Scenario runs:** <n runs; S1 pass/fail, S2 pass/fail, ...>
- **Spend:** <this round> (total <x> of <cap>; by beat: ...)
- **Blockers:** <new or changed, with ids>
- **Review:** <n> gaps confirmed (<high>/<medium>/<low>), <n> dropped by skeptics
- **Decisions:** <each judgment call, one line with the reason>
- **Next:** <the first thing the next round does>
```

## docs/notes.md: Parked ideas

```markdown
## Parked ideas

### <idea>

- **Seen so far:** <what prompted it>
- **Why parked:** <how it falls outside this demo's pitch>
- **Own demo?** <could it carry one, for which audience>
```
