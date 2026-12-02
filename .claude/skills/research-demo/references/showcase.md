# What makes a demo worth showing

Read this in Phase 1, before writing the brief. These patterns come from what platform teams
put in launch posts and showcases, and from what people actually adopt.

## Finding real uses when the feature is new

A feature in early access has no search results of its own. Search for the nearest equivalents
instead: the same capability from other vendors, open source projects that do it by hand, and
the infrastructure people build today that the feature would replace. Look for:

- **Launch posts and customer stories** for the equivalents: which customers were named, what
  they did, what number they reported.
- **Community projects that took off**: what people built and kept running, not one-off toys.
- **Complaints**: the security worry, the flaky part, the setup pain. A demo that answers a known
  complaint is more convincing than one that shows a known strength.
- **Comparisons and studies**: where the approach loses to the old way (speed, reliability,
  cost) is as useful as where it wins.

Treat vendor pages and SEO blogs as claims, not evidence. Prefer named customers and numbers.

## Patterns that make the cut

- **It uses what's different.** The demo leans on what this platform does that the alternatives
  don't. If the same demo could be built on any comparable tool, it shows the category, not the
  platform.
- **It replaces something real.** "We deleted the VM, the cron job and the glue script" or "this
  used to take a person an hour a day" beats a new toy. Name what it replaces.
- **It composes.** Platform teams like demos that combine two of their products, each doing what
  it is best at.
- **It answers the known worry.** For agents that is usually safety: secrets, untrusted input,
  runaway actions. Showing the guard working is a strong beat.
- **It has a number.** Latency, cost, time saved, steps removed, success rate over N runs.
  Measure it; don't estimate it.
- **It reads in 60-90 seconds.** A viewer should get the pitch from the first beat and see the
  payoff before the end. If explaining the setup takes longer than showing the result, cut setup.
- **It works on camera.** Reliable enough to record in one take; nondeterminism handled by
  fixtures, retries, or choosing a scenario where variation doesn't matter.

## Warning signs

- The pitch needs the word "basically" or a paragraph of context.
- The impressive part is the prompt, not the platform.
- The demo only works with the author's own accounts or data and couldn't be shown.
- Every beat is a variation of the same capability.
- It needs a feature the platform doesn't have yet (a `concept` blocker in disguise).
