# Deliverables

Recommend a set at Gate A from the audience and the user's goal; build only what was approved.
None is required. Each one below says when it fits and what "done" means.

## Repo and README

Fits almost always. Done when:

- The README opens with the pitch and a screenshot or short recording of the scenario.
- "Run it" lists prerequisites, the environment variables (names only, never values), and the
  commands, and works as written from a fresh clone.
- "How it works" is the design's components and data flow in a few lines, with a diagram if it
  helps.
- "What's faked" lists every stub, seed or fixed account, so nobody mistakes it for the real thing.
- "Limits" lists known failure modes and open blockers.
- If confidentiality terms apply, the README says the repo is private and why, at the top.

## Demo video script and recording

Fits when the audience will watch rather than run it (a platform showcase, a talk, a post).
Done when:

- A script of 60-90 seconds: one line per beat with what is on screen and what is said or
  captioned, the pitch stated in the first beat, the payoff (the number, the replaced thing, the
  guard working) before the end.
- Every claim in the script is something the recording shows or the journal measured.
- The recording is one real run of the scenario, not a mock-up; cuts are fine, staging the result
  is not. Note which run it was in the journal.
- Nothing on screen leaks secrets, personal data, or content the terms forbid.

## Platform feedback

Fits when the platform team asked for feedback (early access, trusted testers, a beta) or the
blockers include `platform` items worth reporting. Done when:

- It answers the team's own questions first, if they asked any, each with what happened in this
  build.
- Each problem has the repro, versions, what was expected, what happened, and the workaround, in
  that order. Link or attach `repros/`.
- It separates bugs, missing features and confusing docs or API design.
- It includes what worked well, briefly; teams use that to decide what not to change.
- It is a draft for the user to send. Who it goes to, and whether it goes, is the user's call.

## Material for a later post

Fits when the user may write about it once allowed. Done when `docs/post-material.md` holds: the
pitch, the story of the build (what was tried, what broke, what changed), the numbers with where
each came from, the best screenshots or clips with paths, quotes from the journal worth keeping,
and the confidentiality status (when it can be published). A blog skill takes it from there.
