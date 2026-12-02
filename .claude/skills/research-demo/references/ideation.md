# Finding what to build (Gate 0)

Read this when the user has a platform or access but no idea yet ("what should I build with
this?", "any ideas for the EAP?"). The goal is three to five candidates the user can choose from
in a minute, each grounded in something real, and one recommendation.

## Where candidates come from

Look in this order; the first sources are the ones a generic brainstorm misses.

1. **What the platform team asked for.** Program emails, the EAP or beta announcement, feedback
   questions, office-hours notes, the features they call out as new. A demo that answers the
   team's own questions gets read.
2. **What the platform does that comparable tools don't.** Its docs, SDK, changelog and limits
   (Phase 1 step 1). Each difference is a seed: what becomes possible, or cheaper, or safer.
3. **What people already do with the nearest equivalents.** For a new feature, search the same
   capability from other vendors and open source (see `showcase.md`): launch posts, customer
   stories, community projects that kept running, and complaints. A real use moved onto this
   platform, with its known complaint answered, is a strong candidate.

**The user's past work is context, not a source.** Read their repos, posts and talks to learn
what they can build, what they care about and what they have already shown, and drop
candidates that repeat it. Do not seed candidates from their existing projects (reusing a
repo, extending a past demo or post) unless the user asks for that ("기존 프로젝트로",
"follow-up to my talk"). Never pull in an employer's systems or data.

## Shaping each candidate

For each one write: a one-line pitch, the platform differences it uses, the real use or
complaint it comes from (with a source URL), what it replaces, the number it could show, the
riskiest unknown and the first probe that would settle it, and a rough size (days, spend).
When the user gave a format (a 5-minute live slot, a video, a booth), size every candidate to it
and name its fallback if the live part fails. When a feature is new or under early access, say
which parts are missing from public docs. Prefer candidates that differ in kind (an
always-on agent, a monitoring job, a benchmark) over variations of one idea, and merge a candidate that could be a section of another; the user's first
reaction is often "too narrow", so cover the range before narrowing.

## Comparing and recommending

Score every candidate on the same criteria, in a table: uses what's different, replaces
something real, answers a known worry, has a number, works on camera with fake or own data, fits
the time and access available, serves the team's ask (when there is one). Recommend one and say
why in two lines; say what would make another one the better pick.

## Gate 0

Send the table, the recommendation, the assumptions you made (each with what changes if it is
wrong: a candidate drops out, the ranking flips, the size changes) and one question: which one (or a mix). Save the candidates,
with sources, in a file the user keeps (default `~/project/ideas/demo-<platform>-<date>.md`,
never inside a public repo). When the user picks, the pick becomes Phase 0's idea, and the
others go into the demo repo's `docs/notes.md` as parked ideas. Gate 0 is the only stop before
Gate A; it is skipped entirely when the user already brought an idea.

Before sending, have a fresh subagent read the gate message and the candidates file side by side
and list every claim that compares candidates ("only B is multimodal", "the cheapest", "unlike
A", "no other candidate needs ..."). Check each against every candidate's row: a claim of "only"
or "most" that another row contradicts is fixed or dropped, and the reason for the pick is
restated from the table's scores. The same pass checks that every number in the gate message
matches the candidates file.
