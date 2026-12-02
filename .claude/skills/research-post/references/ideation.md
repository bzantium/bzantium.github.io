# Finding what to write about (Gate 0)

Read this when the user wants a post but has no topic yet ("what should I write next?", "any
글감 for this hardware?"). The goal is three to five candidate topics the user can choose from in
a minute, each grounded in something real, and one recommendation.

## Where candidates come from

Look outward first. A topic should come from what is new or unsettled in the field, not from
the user's own back catalogue.

1. **What changed in the tools and hardware the user works with.** Release notes and changelogs
   of the frameworks, compilers, serving stacks and accelerators: a new default, a new mode, a
   deprecation, a new chip or instance. "Does the new thing hold up?" is a natural experiment.
2. **What practitioners ask and nobody measured.** Issues, forum threads, papers and launch
   claims where the answer is an opinion, a vendor number or an old benchmark. A clean
   measurement of a disputed point is worth a post.
3. **What the available environment makes possible.** The hardware and accounts at hand decide
   which questions can be answered well; a topic that needs a machine they don't have is a
   parked idea, not a candidate.

**The user's past posts and repos are context, not a source.** Read them to learn the stack and
the reader, and to drop candidates that repeat what a post already covered. Do not seed
candidates from their loose ends (unanswered questions, parked threads, turned-off flags, open
PRs) unless the user asks for that ("지난 글 이어서", "follow-up", "parked threads 중에서"). When
they do ask, those loose ends become the first source, and every candidate grows from one (quote it with its path).

Use only the user's own files and public sources; never pull in an employer's systems or data.

## Shaping each candidate

For each one write: the main question in one line, the promise if it comes out the likely way,
the source it grew out of (a post section, an issue, a release note, with a URL or path), what is
already known and what this would add, the experiments in two or three lines, the hardware and a
rough compute estimate, the riskiest unknown and the first probe that would settle it, and the narrative style it would fit (from `blog-post`'s
`references/structure.md`). Prefer candidates that differ in kind (a follow-up, a comparison, an
explainer of a mechanism) over variations of one question, and merge a candidate that could be a section of another. Say for each candidate what is new
about it (a release, a claim, a paper, a date) so the user can see it isn't a rerun.

## Comparing and recommending

Score every candidate on the same criteria, in a table: new or unsettled in the field, adds
something not already measured (by others or in the user's past posts), answerable on the available environment within a reasonable
cap, has a falsifiable main question, interesting to the blog's readers. Recommend one and say
why in two lines; say what would make another one the better pick. If a candidate is really a
demo rather than a measurement, say so (the `research-demo` skill fits it better).

## Gate 0

Send the table, the recommendation, the assumptions you made (each with what changes if it is
wrong: a candidate drops out, the ranking flips, the size changes) and one question in Korean: which one (or a mix). Save the
candidates, with sources, in a file the user keeps (default `~/project/ideas/post-<date>.md`,
never inside the blog repo, which is public). When the user picks, the pick becomes Phase 0's
topic, and the others go into the companion repo's `docs/notes.md` as parked threads. Gate 0 is
the only stop before Gate A; it is skipped entirely when the user already brought a topic.

Before sending, have a fresh subagent read the gate message and the candidates file side by side
and list every claim that compares candidates ("only B is multimodal", "the cheapest", "unlike
A", "no other candidate needs ..."). Check each against every candidate's row: a claim of "only"
or "most" that another row contradicts is fixed or dropped, and the reason for the pick is
restated from the table's scores. The same pass checks that every number in the gate message
matches the candidates file.
