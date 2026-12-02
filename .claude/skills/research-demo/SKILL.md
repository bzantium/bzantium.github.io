---
name: research-demo
description: Plan, build and polish a working demo or small product on a platform, API or SDK (often a new, beta or early-access one), autonomously between two user checkpoints, with independent design, build and polish reviews and a blocker log. Use whenever the user wants to build a demo, prototype, showcase, proof of concept, sample app or "something to show" on a tool or API, wants to try out new access they were given (an EAP, a trusted-tester program, a beta), asks to turn an idea list into a working build, asks what they could build with a platform or access they have (it then proposes candidates first), or asks to continue such a build, even if they never say "demo". Researches what comparable products are actually used for, designs the scenario and success criteria, spikes the riskiest unknowns before committing, builds in rounds with reviews that check function, reliability, security and scope, tracks blockers with minimal repros, and finishes with the deliverables the user picks (repo and README, a demo video script, platform feedback, material for a later post).
---

# From an idea to a working demo

The loop by hand is: idea and platform → find what's worth showing → design → hit blockers →
work around or rescope → build → find what breaks → fix → polish. This skill runs that loop
itself. The user is asked twice:

- **Gate 0**, only when the user has no idea yet: three to five candidates and a recommendation
  (see "Finding what to build"). Skipped when they brought an idea or an idea list.
- **Gate A**, after design: the brief, the design, the spike results, the budget and the
  deliverables.
- **Gate B**, at the end: the working demo, the deliverables and what is still open.

Between the gates, don't ask. Decide, record the decision in the journal, and keep going. The one
exception is a blocker that changes the concept (see "Blockers"). Talk to the user in their
language; the repo, code, commits and docs are in English.

Not every demo has the same audience or the same deliverables. A demo might be for a platform
team, a conference talk, users, or only the user. Ask nothing about this up front that the
user's message already answers, and choose the deliverables at Gate A, not by default.

## State lives in the demo repo

Everything needed to resume is in files, so a new session can pick up the build by reading them.
Create these in the repo's `docs/` at the start (templates in `references/state.md`):

| File | What it holds |
|---|---|
| `docs/brief.md` | The pitch, audience, why this platform, success criteria, the scenario's story beats, deliverables, constraints (confidentiality, budget), non-goals. Gate A's approval is recorded here. |
| `docs/design.md` | Architecture, components, secret and data flow, trust boundaries, failure modes, milestones, safe checks reviewers may run. |
| `docs/blockers.md` | Every blocker and risk: repro, what was tried, workaround, class, status. |
| `docs/ledger.md` | Every gap the reviews found: id, round, kind, severity, claim, action, status. |
| `docs/journal.md` | One entry per round: what was built, spend so far, scenario runs, review result, decisions. |

Commit state files at the end of every round. To resume: read the five files, find the last
journal entry, continue from its "next" line.

## Confidentiality

Early-access platforms usually come with terms: no public posts, no shared output, sometimes no
naming the feature. Record the terms in `docs/brief.md` at intake, verbatim where possible, and
treat them as hard limits for the whole run: the repo stays private, nothing is posted, and
demo output, screenshots and logs stay local or in the private repo. When the terms are unclear,
assume the strict reading and list the question for Gate A.

## Finding what to build (only without an idea)

When the user has a platform or access but no idea ("what could I build with this?"), propose
before planning: read `references/ideation.md`, gather candidates from what the platform team
asked for, what the platform does differently, and what people do with the nearest equivalents
(the user's past projects are context for avoiding repeats, and a source only when they ask); compare three to five on one table, recommend one, and stop at Gate 0.
Their pick is the idea Phase 0 starts from. An idea list the user wrote goes straight to Phase 0,
which picks among it.

## Phase 0: intake

From the user's message and context (earlier conversation, emails or docs they pointed to),
collect: the idea or idea list, the platform and what access exists (keys, projects, quotas,
SDK versions, where the docs are), the audience if stated, constraints (terms, budget, deadline).

Then prove access works before designing anything: install the SDK, make the smallest real call
with the user's credentials (read from the environment, never pasted into chat or files), and
note the versions. If access fails, that is the first blocker.

Create the repo locally (`~/project/<working-slug>`, git init, `.gitignore` covering secrets and
local output) and the state files. It goes to the remote as a private repo only after Gate A
approves its name.

## Phase 1: find what's worth showing, then design

1. **Read the platform**: its docs, SDK source, examples, changelog, known limits. Note what it
   can do that comparable tools can't; a demo that doesn't use those differences could have been
   built anywhere and won't interest anyone.
2. **Research what comparable products are actually used for.** For a new or early-access
   feature, searching its own name finds little. Search the closest equivalents from other
   vendors and open source instead, and look for real uses with outcomes: launch posts, customer
   stories, case studies, popular community projects, and what people complained about. Read
   `references/showcase.md` for what tends to make a demo worth showing.
3. **Write the brief**: the one-line pitch, the audience and what they care about, which
   research findings changed the pitch or design and how (a finding that changed nothing is
   background, not research), which platform differences the demo exercises, and **success criteria** that can be checked by running the
   scenario (an observable outcome, not "works well"). The scenario is a short sequence of story
   beats, each one a moment the audience sees. List non-goals.
4. **Write the design**: components, where secrets live and how they reach the platform, where
   untrusted input enters (web pages, messages, files) and what it can reach, failure modes and
   what the user sees for each, milestones (a walking skeleton that runs the whole scenario
   badly first, then one milestone per beat), and "safe checks": the commands reviewers may run
   (tests, a dry run, a single cheap call) without spending real budget or touching anything
   external.
5. **Spike the riskiest unknowns.** For each assumption the design rests on that the docs don't
   settle (a feature works as described, a limit is high enough, a login flow can be automated),
   run the cheapest probe that decides it. Record each in `docs/blockers.md` as a risk with the
   probe's result. Run now every probe that doesn't need what you lack: inspecting the installed
   SDK's source for a method or its defaults, reading the rate-limit or quota page, a local test
   of a library, a docs check. Only probes that need credentials or access you don't have yet
   may stay planned, and each says what it needs. A design that passes review but rests on an untested assumption fails in week
   two; finding that out now costs minutes.
6. **Estimate the budget**: API cost or quota, compute, calendar time, with a margin for rework
   (plan on about 50% more). Propose it as a **cap** the user approves (for example "USD 30 of
   API spend, 2 weeks"), not only an estimate: the cap is what lets the build run without asking.
7. **Review the design**: run the review workflow at stage `design` (below) and fold in what
   survives. Folding in means every state file agrees with the revised design: when a fix changes
   how something works (where a secret lives, what guards a beat), search the brief, design,
   blockers and notes for the old version and update or delete it. Stale text in one file is how
   the next session rebuilds the design the review rejected. Decisions count too: a changed fallback, ordering or
   "ask vs. proceed" rule must read the same everywhere. Then have one fresh subagent read all
   the state files and `gate_a.md` side by side and list every place they disagree; fix those
   before sending Gate A.

### Gate A

Send one summary and wait: the pitch, the audience, the scenario's beats, the success criteria,
the platform differences it uses, what the research found comparable products are used for,
the architecture in a few lines, the spike results and open risks, the budget you propose, the
deliverables you recommend (from "Deliverables", with why), the repo's name, the confidentiality
terms as you understood them, and the non-goals. Point to the state files by their real
absolute paths, the ones you created, so the user can open them. End with the questions only
the user can answer: an assumption that would change the design if wrong (stack, slot length,
whether a staged step is acceptable on stage, who sees the output) is a question, not a
footnote; don't name a path you intend to
use later as if it already exists. If the session has PushNotification, notify the user.

Record the answer in `docs/brief.md`. From here on, work within the budget, the approved design
and the terms runs without asking. Anything outside it (more spend, a paid service, a real
account or real personal data not approved, a public action) stops the run and asks.

## Phase 2: the build loop

Repeat until the exit condition:

1. **Build** the next milestone from `docs/design.md`. Walking skeleton first: the whole
   scenario, end to end, crude, before any beat is made good.
2. **Run the scenario yourself** after every milestone, start to finish, the way the audience
   would see it. Check each success criterion and note pass or fail in the journal. Run it more
   than once when the platform is nondeterministic (an agent, a model, a browser); a demo that
   works one time in three doesn't work.
3. **Log blockers as you hit them** (protocol below).
4. **Review**: run the review workflow at stage `build`. Add the confirmed gaps to the ledger.
5. **Act on the gaps.** Fix `bug`, `reliability` and `security` gaps now; `feature` gaps only if
   they serve a beat (see "Staying on the pitch"); `scope` gaps cut or park what they name;
   `story` and `docs` gaps wait for polish unless they block a beat.
6. **Journal** the round and commit.

Exit when every success criterion passes on 3 scenario runs in a row and a review round finds no
high or medium gap, or after 5 build rounds, or when the budget is reached.

## Blockers

A blocker is anything that stops progress on the scenario: an API that errors, a limit, a missing
feature, docs that are wrong, a login wall, a flaky result. Handle each the same way, so time is
bounded and every blocker leaves something useful behind:

Give each distinct problem its own row in `docs/blockers.md`, even one you worked around in a
minute (a renamed argument, a wrong default): the small ones are what platform feedback is made
of, and folding them into a bigger blocker hides them.

1. **Timebox.** Two real attempts, or about an hour, whichever comes first.
2. **Minimal repro.** Strip it to the smallest call or script that shows it, with versions and the
   exact error. Save it under `repros/`. A good repro is what turns a frustration into a fix, a
   workaround, or useful feedback to the platform team.
3. **Check what's known**: docs, changelog, issue trackers, the SDK source.
4. **Classify** in `docs/blockers.md`:
   - `workaround`: a different path reaches the same beat. Take it; note the cost.
   - `rescope`: the beat changes but the pitch survives. Change it, journal why.
   - `concept`: the pitch itself can't be delivered. Stop and ask, with the repro, what was
     tried, and one or two alternative pitches.
   - `platform`: a bug, a gap or confusing behavior in the platform. Work around it if you can,
     and keep the repro: it is the raw material of platform feedback.

## Staying on the pitch

Builds sprawl. A working feature invites a nicer one, a reviewer can always name one more case,
and a clever workaround becomes its own project. These rules keep the build on the pitch:

- **Every piece serves a beat.** A component, feature or fix names the beat or success criterion
  it serves. No beat, no build.
- **Would the audience notice?** Before adding something, say what the demo looks like with and
  without it. If the audience can't tell, don't build it.
- **Fake what isn't the point.** Seed data, a stub for a service the demo only mentions, a fixed
  account: fine, as long as the README says so and nothing the pitch claims is faked.
- **Watch the spend per beat.** When one beat passes 30% of the budget, write down why it is still
  worth it, or rescope it.
- **Park, don't chase.** Good ideas that don't serve this demo go to `docs/notes.md` under
  "Parked ideas", with why they might be their own demo. Gate B lists them.

## Phase 3: polish and deliverables

1. **Reliability**: fixtures and seeds so the scenario runs the same way each time where the
   platform allows; clear behavior on each failure mode in the design.
2. **Fresh clone**: the README's setup and run steps work as written from a fresh clone with only
   the documented secrets set.
3. **Secret and terms scan**: no keys, tokens, cookies or personal data in the repo or its
   history; nothing the confidentiality terms forbid in any file meant to be shared later.
4. **Deliverables** approved at Gate A, using `references/deliverables.md`.
5. **Review**: run the review workflow at stage `polish`; fix what survives; journal and commit.

Exit when a polish review finds no high or medium gap, or after 3 rounds. Remaining low gaps are
listed for Gate B, not fixed by force.

### Gate B

One summary: how to run the demo (or a recording of a run), each success criterion with its
result, the deliverables, a short history of the rounds (what the reviews caught, what changed),
the blockers and how each ended, spend against the budget, open items, and parked ideas.
Making the repo public, sending feedback, posting and publishing all wait for the user.

## The review workflow

Every review runs `workflows/review.js` in this skill's folder, so reviewers are independent of
the session that did the work and each finding is checked by a skeptic before it costs anything
(skeptics take findings in batches of up to five of the same kind, judging each separately):

```
Workflow({ scriptPath: "<this skill's folder>/workflows/review.js",
           args: { stage: "design" | "build" | "polish", round: <n>,
                   repo: "<abs path of the demo repo>", skill: "<this skill's folder>",
                   known: [<one line per gap already in the ledger, any status>] } })
```

It returns `{ gaps: [...], dropped: <n>, unverified: <n> }`. Every stage includes a `scope` lens
that argues for less work, against the others that argue for more. A gap whose verifier failed is
kept with `verified: false`; check it yourself before acting on it. Each gap has `kind` (feature,
bug, reliability, security, docs, story, scope), `severity`, `claim`, `evidence`, `action`.
Give each a ledger id (`<D|B|P><round>-<n>`; rounds are numbered across the whole run). Passing
`known` keeps old gaps from coming back as new ones.

Severity, as the reviewers use it:

- **high**: a success criterion fails or can't be checked, the pitch isn't visible in the
  scenario, a secret or forbidden content leaks, untrusted input can reach something it
  shouldn't, a documented command doesn't run.
- **medium**: an obvious question the audience would ask is unanswered, a failure mode with no
  handling, a beat that works only sometimes, a claim the demo doesn't back up.
- **low**: polish, wording, an extra the demo doesn't need.

If the session cannot run workflows, run the same lenses as separate subagents, each with the
lens text from `workflows/review.js`, then verify the high and medium findings with skeptic
subagents. Batching is fine: give one skeptic up to five findings of the same kind (they share
files), ask for a separate verdict on each, and keep any finding it returns no verdict for as
unverified. Don't skip verification to save cost; batch instead. Reviewers find plausible
problems that aren't there, and an unverified finding folded into the design costs more than the
check. If verification truly can't run, mark every finding unverified in the ledger and say so
at Gate A.

Keep review artifacts (each lens's findings, verdicts) in the repo under `docs/reviews/<id>/`,
not in temporary folders elsewhere: they are part of the record, and files outside the repo are
lost or left behind.

## Judgment calls you make alone

Record each in the journal with one line of reasoning:

- Which of two reasonable designs to build (pick the one closer to how the platform's docs
  recommend using it).
- Taking a workaround, or rescoping a beat without changing the pitch.
- Dropping a gap as off-pitch; parking an idea.
- Faking a part the pitch doesn't depend on.

Never decide alone: spending past the budget, changing the pitch, using real accounts or personal
data not approved at Gate A, anything public (repo visibility, posts, videos), sending anything to
the platform team or anyone else.
