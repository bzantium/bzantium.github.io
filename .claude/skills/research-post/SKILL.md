---
name: research-post
description: Run the whole loop from a topic and an experiment environment to a finished blog post on bzantium.github.io and its companion code repo, autonomously between two user checkpoints. Use when the user gives a topic (글감) plus the hardware or environment to run it on and wants the post and repo produced end to end, or asks to continue such a run. Refines the topic, designs and runs experiments, finds missing experiments and wrong claims with an independent review workflow each round, writes and revises the post with the blog-post skill, and loops until the reviews come back dry or the approved compute budget is spent.
---

# From a topic to a finished post and repo

The user's loop by hand was: topic and environment → refine the topic and confirm → design and
run experiments → find missing experiments → run them → write → find wrong claims or missing
experiments → fix and rerun → ... This skill runs that loop itself. The user is asked twice:

- **Gate A**, after the topic is refined: the brief, the experiment plan and a compute cap.
- **Gate B**, at the end: the preview, the PRs and what is still open.

Between the gates, don't ask. Decide, record the decision in the journal, and keep going. Talk to
the user in Korean; the post, the repo, commits and PRs are in English.

This skill drives the others: `research-repo` (the companion repo, measurement, results pipeline,
README, going public), `blog-post` (structure, style, site) and `plotkit` (figures and the cover). Read their files when a phase says so; don't restate them.

## State lives in the companion repo

Everything needed to resume is in files, so a new session (or another machine) can pick up the run
by reading them. Create these in the companion repo's `docs/` at the start (templates in
`references/state.md`):

| File | What it holds |
|---|---|
| `docs/brief.md` | Topic, reader, promise, main question, narrative style, hypotheses, title candidates, cover idea, what's out of scope. Gate A's approval and compute cap are recorded here. |
| `docs/plan.md` | The experiment matrix: id, question it answers, `serves` (the post section it feeds), `thread`, setup, metric, repeats, compute estimate, status. |
| `docs/ledger.md` | Every gap the reviews found: id, round, kind, severity, claim, action, status (open, done, dropped with a reason). |
| `docs/journal.md` | One entry per round: what ran, compute used so far, review result, decisions taken without asking. |
| `docs/results.md` | Every measured number, built by `research-repo`'s results pipeline. |

The post draft lives in the blog repo on a branch, never in the code repo. Commit state files at
the end of every round, so a crash loses at most one round.

To resume: read the five files, find the last journal entry, continue from its "next" line.

## Phase 0: intake

From the user's message, collect: the topic, the environment (hardware, accounts, MCP tools such
as Colab, any repo or code to start from), and constraints they stated. Check the environment
works (a trivial run on the hardware) before planning around it. Create the companion repo
locally (`~/project/<working-slug>`) from `research-repo`'s template (its pipeline test must
pass), and add the state files. It goes to GitHub, as a private repo, only after Gate A approves its name; if the
name changes, rename the folder and update the paths in the state files before anything else.

## Phase 1: refine the topic and design the experiments

1. **Read around the topic**: official docs, the source code involved, prior posts and papers.
   The point is to know what is already known, so the post adds something.
2. **Write the brief.** Reader, promise, main question, the narrative style from `blog-post`'s
   `references/structure.md` (with why the material fits it), the structure table that follows
   the style's arc, and one post or a series. The brief replaces blog-post's step 2 guideline, so
   it has everything that guideline has. List the hypotheses the experiments
   test; each must be able to come out false.
3. **Design the experiments** in `docs/plan.md`: for each hypothesis, the measurement that decides
   it, which sentence or section of the post it feeds (the `serves` column), its `thread` (a follow-up
   keeps its parent's), the baseline, the controls, the repeats (measurement rules in `research-repo`'s
   `references/measure.md`). Add
   what a skeptical expert would ask for first (the obvious baseline, the other framework's
   recommended mode, a second size or load).
4. **Estimate compute**: hardware, hours per experiment, total, with a margin for the follow-up
   experiments the reviews will add (plan on about 50% more).
5. **Review the plan** before Gate A: run the review workflow at stage `plan` (below) and fold in
   what survives.

### Gate A

Send one Korean summary and wait: the refined topic and promise, the reader, the narrative style,
the structure table, title candidates, the experiment list (one line each), the compute cap you propose (hardware and
hours), the companion repo's name, and what is out of scope. If the session has PushNotification, notify the user.

Record the answer in `docs/brief.md`: what was approved, the cap, any changes. From here on, every
experiment within the cap and on approved hardware runs without asking. Anything outside it
(more hours, different hardware, a paid service) stops the run and asks.

## Phase 2: the experiment loop

Repeat until the exit condition:

1. **Run** the open experiments in `docs/plan.md`. Long runs go in the background; you are notified
   when they finish. Use `research-repo`'s pipeline: `RUN_TAG=<hw>-<date> bash scripts/run_all.sh`
   writes `results/raw/<tag>/`, the TSVs, `results/env.tsv` and the AUTO tables in
   `docs/results.md`. Add the compute used to the journal.
2. **Look at the results yourself first.** Did each hypothesis hold? Anything strange (a number
   too good, a curve with a kink) is a gap: investigate it now, before review, within the depth
   limit in "Staying on the promise".
3. **Review**: run the review workflow at stage `experiments`. Add the confirmed gaps to the ledger.
4. **Act on the gaps.** `experiment` gaps go into the plan only if they pass the tests in "Staying
   on the promise" and fit the cap; ones outside the cap are marked "needs approval" and wait for
   Gate B. `scope` gaps close or park what they name. `text` and `figure` gaps wait for the draft.
   `code` gaps are fixed now.
5. **Journal** the round and commit.

Exit when a review round finds no high or medium `experiment` gap, or after 4 experiment rounds
in the whole run (a return from Phase 3 counts against the same 4), or when the cap is reached.
If the results contradict the promise (the main claim turns out false), that is a new story, not
a gap: stop and ask, with what was found and a proposed new promise.

## Staying on the promise

Experiments narrow. A surprising number invites a follow-up, the follow-up invites another, and a
reviewer can always name one more case. Each step looks reasonable; together they turn a post
about the main question into a study of one corner of it. These rules keep the loop on the
promise in `docs/brief.md`:

- **Every experiment serves something.** Its `serves` entry in `docs/plan.md` names a hypothesis
  and the sentence or section of the post it feeds. No entry, no run.
- **Would the post change?** Before adding an experiment, write down what the post would say if
  it came out each way. If both outcomes leave the post the same, don't run it.
- **Two levels of "why".** Following a surprise, run at most two levels of follow-up experiments
  on the same question (the surprise, then its cause). Going deeper is allowed only if the answer
  would change the promise, and that stops the run to ask (Phase 2's exit rule).
- **Stop at diminishing returns.** When two experiments in a row on the same thread change no
  sentence in the brief's structure, close the thread.
- **Watch the spend per thread.** Track compute per thread in the journal. When one thread passes
  30% of the cap, write down why it is still worth it, or close it.
- **Park, don't chase.** An interesting thread that doesn't serve this post goes to
  `docs/notes.md` under "Parked threads": the question, what was seen, the next experiment, and
  why it might be its own post. Gate B lists them.
- **The scope reviewer pulls the other way.** The review workflow's `scope` lens looks for work
  that has drifted from the promise; its gaps close or park that work, and they count like any
  other gap.

## Phase 3: write, review, rewrite

1. **Draft** with `blog-post`, steps 3-6 (draft, figures, revise in three passes, verify). Gate A
   already covered its step 2: the brief is the guideline. The cover follows the brief's cover
   idea with plotkit's cover layouts, with no title on it; make three candidates (A, B, C on one
   contact sheet) and pick one, keeping the others for Gate B.
2. **Review**: run the review workflow at stage `draft`.
3. **Act on the gaps**: fix `text`, `figure` and `code` gaps; `scope` gaps cut what they name, move
   it to the repo's docs, or park it; `experiment` gaps go back to Phase 2 (within the cap, and
   only if they pass "Staying on the promise"), then the affected sections are rewritten and
   re-verified. When a `scope` gap and an `experiment` gap name the same work, decide between them
   with the "would the post change?" test and journal the decision.
4. **Journal** and commit.

Exit when a draft review finds no high or medium gap, or after 3 rounds. Remaining low gaps are
listed for Gate B, not fixed by force.

## Phase 4: finish

1. Companion repo: README per `research-repo`'s `references/readme.md`, its publish checklist,
   figures and cover regenerated from scripts, the README's Reproduce run as written from a fresh
   clone (and the post's "Try it yourself", if the post has one).
2. Preview (blog-post step 7): both themes and phone width. If this machine can't run Jekyll,
   say so at Gate B and give the command to run it where it can.
3. Blog: branch, PR, `/code-review`, fix every finding (blog-post step 8, without merging).
4. Draft the LinkedIn post (blog-post step 9).

### Gate B

One Korean report: the PR links, the preview (or how to open it), the cover candidates, a short
history of the rounds (what the reviews caught and what changed), compute used against the cap,
open items ("needs approval" experiments, low gaps left), parked threads (possible next posts),
and the LinkedIn draft. Making the repo
public, merging and posting all wait for the user.

## The review workflow

Every review runs `workflows/review.js` in this skill's folder, so reviewers are independent of
the session that did the work and each finding is checked by a skeptic before it costs anything:

```
Workflow({ scriptPath: "<this skill's folder>/workflows/review.js",
           args: { stage: "plan" | "experiments" | "draft", round: <n>,
                   repo: "<abs path of companion repo>", post: "<abs path of draft or null>",
                   skill: "<abs path of the blog-post skill folder>",
                   known: [<one line per gap already in the ledger, any status>] } })
```

It returns `{ gaps: [...], dropped: <n>, unverified: <n> }`. Every stage includes a `scope` lens
that argues for less work, against the others that argue for more. A gap whose verifier failed is kept
with `verified: false`; check it yourself before acting on it. Each gap has `kind` (experiment, text, figure, code, scope),
`severity` (high, medium, low), `claim` (what is wrong or missing), `evidence` (file and line, or
the number), `action` (what to do) and `cost` (compute, for experiments). Give each a ledger id
(`<P|E|D><round>-<n>`; rounds are numbered across the whole run, see `references/state.md`).
Passing `known` keeps old gaps from coming back as new ones.

What counts as a gap, by severity (the reviewers get the same scale):

- **high**: the promise or a headline claim isn't supported, a comparison is unfair or
  confounded, a number is wrong, a command doesn't run.
- **medium**: an obvious question a knowledgeable reader would ask is unanswered (a missing
  baseline, size, load or repeat), a claim says more than the data, a mechanism is asserted
  without evidence.
- **low**: wording, a nicer figure, an extra that the post doesn't need.

## Judgment calls you make alone

Record each in the journal with one line of reasoning:

- Which of two reasonable experiment designs to run (pick the one closer to how practitioners use
  the tool).
- Dropping a gap as out of scope for the promise.
- Closing or parking a thread under "Staying on the promise".
- Cutting a section that the data no longer supports.
- Re-running a noisy measurement with more repeats.

Never decide alone: spending past the cap or on other hardware, changing the promise, making
anything public, merging, posting.
