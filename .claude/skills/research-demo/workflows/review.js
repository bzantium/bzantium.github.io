export const meta = {
  name: 'research-demo-review',
  description: 'Independent reviewers find gaps in a demo design, build or polish; skeptics verify each gap',
  whenToUse: 'Called by the research-demo skill once per round, with stage design, build or polish',
  phases: [
    { title: 'Find', detail: 'one reviewer per lens (including scope, which argues for less), each reading the repo fresh' },
    { title: 'Merge', detail: 'merge duplicates across lenses and against known gaps' },
    { title: 'Verify', detail: 'skeptics try to refute each high or medium gap, in batches of up to 5 of the same kind' },
  ],
}

// args: { stage: 'design'|'build'|'polish', round: number, repo: string, skill?: string, known: string[] }
const A = args || {}
const SKILL = A.skill  // absolute path of the research-demo skill folder, for references/deliverables.md
const STAGE = A.stage
const REPO = A.repo
const KNOWN = Array.isArray(A.known) ? A.known : []
if (!['design', 'build', 'polish'].includes(STAGE) || !REPO) {
  throw new Error('args needs stage (design|build|polish) and repo (absolute path)')
}

const SEVERITY = `Severity scale:
- high: a success criterion fails or can't be checked, the pitch isn't visible in the scenario, a secret or content forbidden by the confidentiality terms leaks, untrusted input can reach something it shouldn't, a documented command doesn't run.
- medium: an obvious question the audience would ask is unanswered, a failure mode with no handling, a beat that works only sometimes, a claim the demo doesn't back up.
- low: polish, wording, an extra the demo doesn't need.
For scope gaps (work that drifted from the pitch):
- high: a beat or component takes a large share of the budget for a minor part of the story, or work that serves no beat is still being done.
- medium: a feature the audience wouldn't notice, or an idea that should be parked.
- low: a small trim.`

const KINDS = `kind is one of: feature (something a beat or criterion needs that is missing), bug (it does the wrong thing), reliability (works only sometimes, or fails badly), security (secrets, untrusted input, permissions, confidentiality), docs (README, comments, setup steps), story (the scenario, pitch, script or claims), scope (work to cut, fake or park because it has drifted from the pitch).`

const RULES = `Ground rules: do not edit any file. Do not call paid APIs, send messages, post, or touch anything outside the repo, except the commands listed under "Safe checks" in ${REPO}/docs/design.md. Never print secret values; if you find one, report its location only.`

const FILES = `Demo repo: ${REPO}. Read ${REPO}/docs/brief.md first (audience, pitch, scenario, success criteria, confidentiality terms), then what your lens needs among ${REPO}/docs/design.md, ${REPO}/docs/blockers.md, ${REPO}/docs/journal.md, the code, the README and repros/.`

const KNOWN_TEXT = KNOWN.length
  ? `Gaps already in the ledger (any status). Do not report these again, even reworded:\n${KNOWN.map(k => `- ${k}`).join('\n')}`
  : 'The ledger is empty.'

const SCOPE = `You pull the other way from the other reviewers: they look for what is missing, you look for what is more than the pitch needs. Read ${REPO}/docs/brief.md (pitch, beats, criteria), ${REPO}/docs/design.md (the serves column) and ${REPO}/docs/journal.md (spend by beat) if it exists. Report as kind "scope": components or features that serve no beat or criterion, work the audience would not notice, a beat taking a large share of the budget, parts that could be faked or stubbed without weakening the pitch, ideas that belong in "Parked ideas". For each, say what to cut, fake or park and what the demo loses (ideally nothing). Do not report missing work.`

const LENSES = {
  design: [
    { key: 'showcase', ask: 'You are the audience named in the brief, and you have seen many demos. Is the pitch clear in one sentence? Does the scenario use what is different about this platform, or could it be built on any comparable tool? Does it replace something real, answer a known worry, or produce a number? Check the brief\'s research on comparable products: is it grounded in real uses with sources, and does the design follow from it? Report what would make you shrug.' },
    { key: 'feasibility', ask: 'You check feasibility. Can each component be built on the stated platform, versions and quotas within the budget? Look for features assumed but not documented, limits (timeouts, rate limits, sizes) the design ignores, assumptions with no spike in docs/blockers.md, and estimates that look optimistic. Read the platform docs and SDK source where you can.' },
    { key: 'security', ask: 'You are a security reviewer. Trace every secret from where it is stored to where it is used: can it reach model context, logs, the repo, or a third party? Trace every untrusted input (web pages, messages, files, webhooks): what can it make the system do or reach? Check the confidentiality terms in the brief against what the design stores, logs or shares. Report concrete paths, not generic advice.' },
    { key: 'story', ask: 'You check the story. Walk the scenario beat by beat as the audience would see it. Is each success criterion observable and checkable by running it? Does the payoff arrive before attention runs out (about 90 seconds)? What would the audience ask that the scenario does not answer?' },
    { key: 'scope', ask: SCOPE },
  ],
  build: [
    { key: 'function', ask: 'You check function. Read the code against the scenario and success criteria. Run the safe checks. For each criterion, decide from the code, tests and the journal\'s scenario runs whether it actually passes, and report any that fail, are untested, or pass only because something is faked that the pitch claims is real.' },
    { key: 'reliability', ask: 'You hunt fragility. Look for unhandled errors, missing timeouts and retries around network or model calls, race conditions, state that a second run inherits, nondeterminism that can break a beat, and failure modes listed in the design with no handling in the code. Check the journal: did the scenario pass on repeated runs or only once?' },
    { key: 'security', ask: 'You are a security reviewer. Look in the code, config, logs, git history (git log -p, cheap greps) and repros/ for secrets, tokens, cookies or personal data. Check that secrets reach the platform the way the design says and nowhere else. Check untrusted input paths in the code: prompt injection reaching tools, unvalidated webhooks, overly broad permissions or network access. Check the confidentiality terms against everything stored in the repo.' },
    { key: 'blockers', ask: 'You audit the blocker log. Does each blocker have a minimal repro that runs (check with safe checks only), versions, and a class? Is any workaround hiding a platform bug that should be classed "platform" and kept for feedback? Is any rescope quietly weakening the pitch, which should have been a "concept" blocker and a question to the user? Are there blockers visible in the journal or code (TODOs, hacks, disabled tests) that are not logged?' },
    { key: 'scope', ask: SCOPE },
  ],
  polish: [
    { key: 'fresh', blind: true, ask: `You are a developer who has never seen this project. Read ONLY ${REPO}/README.md and the files it tells you to open. Follow its setup and run steps as far as you can without real credentials or spending money (stop at the first step that needs them and judge whether it is clear). Report where you got stuck, guessed, or found the README disagreeing with the files.` },
    { key: 'claims', ask: 'You fact-check. For every claim in the README, the demo script and any feedback or post material in docs/ (numbers, "it replaces X", "it never does Y", what was tried), find its support in docs/journal.md, docs/blockers.md, test output or the code. Report claims with no support or that say more than the evidence.' },
    { key: 'security', ask: 'You do the final leak check before anything could be shared. Scan the repo and its git history for secrets, personal data and anything the confidentiality terms in the brief forbid (including in screenshots, recordings, logs and repros, by filename and any text you can read). Check that the README states the confidentiality status if terms apply. Report locations only, never values.' },
    { key: 'story', ask: `You review the deliverables approved in the brief (see "Deliverables" and the Gate A section) against ${SKILL ? SKILL + '/references/deliverables.md' : 'the definition of done you would expect for each'}: is each one done by its definition? For a demo script: is the pitch in the first beat, the payoff before the end, and every line shown or measured? For platform feedback: does it answer the team's questions, with repros, separating bugs, missing features and docs?` },
    { key: 'scope', ask: `${SCOPE} In polish, also look for README sections, deliverables or extras that were not approved or that the audience does not need.` },
  ],
}

const GAPS = {
  type: 'object',
  properties: {
    gaps: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          kind: { type: 'string', enum: ['feature', 'bug', 'reliability', 'security', 'docs', 'story', 'scope'] },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
          claim: { type: 'string', description: 'What is wrong or missing, in one or two sentences' },
          evidence: { type: 'string', description: 'File and line, the command and its output, or the doc that shows it' },
          action: { type: 'string', description: 'What to do about it, concretely' },
          lens: { type: 'string', description: 'Which lens or lenses reported it; when merging, keep every source lens, comma-separated' },
        },
        required: ['kind', 'severity', 'claim', 'evidence', 'action'],
      },
    },
  },
  required: ['gaps'],
}

const VERDICT = {
  type: 'object',
  properties: {
    real: { type: 'boolean' },
    severity: { type: 'string', enum: ['high', 'medium', 'low'] },
    reason: { type: 'string' },
  },
  required: ['real', 'severity', 'reason'],
}

phase('Find')
const found = await parallel(LENSES[STAGE].map(l => () =>
  agent(`Review round ${A.round ?? '?'} of a demo project, stage "${STAGE}".

${l.ask}

${l.blind ? 'Open only the files named above.' : FILES}

${RULES}

${KNOWN_TEXT}

${SEVERITY}
${KINDS}

Report only gaps you checked against the files yourself, with evidence someone else can find. Fewer real gaps beat many guesses.`,
    { label: `find:${l.key}`, phase: 'Find', schema: GAPS })
    .then(r => (r ? r.gaps.map(g => ({ ...g, lens: l.key })) : []))))
const all = found.filter(Boolean).flat()
log(`${all.length} candidate gaps from ${LENSES[STAGE].length} lenses`)
if (!all.length) return { gaps: [], dropped: 0, unverified: 0 }

// Barrier on purpose: merging needs every lens's findings at once.
phase('Merge')
const merged = await agent(`Merge these review findings from several reviewers. Combine findings that describe the same problem and have the same kind (keep the clearest wording, the highest severity, and all evidence). Never merge findings of different kinds: a "scope" finding that argues for less work on the same component as a "feature" finding that argues for more must stay as two findings, so the session can weigh both. Remove any that repeat a gap already in the ledger. Keep everything else unchanged.

${KNOWN_TEXT}

Findings (JSON):
${JSON.stringify(all, null, 1)}`, { label: 'merge', phase: 'Merge', schema: GAPS, effort: 'low' })
const gaps = merged ? merged.gaps : all

phase('Verify')
// Verify in batches: gaps of the same kind share files, so one skeptic can check several at once.
// Low gaps are kept unverified. A batch holds at most BATCH gaps.
const BATCH = 5
const toCheck = gaps.map((g, i) => ({ ...g, idx: i })).filter(g => g.severity !== 'low')
const lows = gaps.filter(g => g.severity === 'low').map(g => ({ ...g, verified: false }))
const byKind = {}
for (const g of toCheck) (byKind[g.kind] = byKind[g.kind] || []).push(g)
const batches = []
for (const k of Object.keys(byKind)) for (let i = 0; i < byKind[k].length; i += BATCH) batches.push(byKind[k].slice(i, i + BATCH))

const VERDICTS = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: { idx: { type: 'number' }, ...VERDICT.properties },
        required: ['idx', ...VERDICT.required],
      },
    },
  },
  required: ['verdicts'],
}

const batchResults = await parallel(batches.map((b, j) => () =>
  agent(`Reviewers reported these gaps in a demo project (stage "${STAGE}"). Try to refute each one separately: read the files and decide whether it is real and whether it matters for the pitch and success criteria in ${REPO}/docs/brief.md. Judge every gap on its own evidence; one being real or false says nothing about the others. Default to real=false if you cannot confirm it in the files. If it is real, you may lower or raise its severity. Return one verdict per gap, using its idx.

${FILES}

${RULES}

${SEVERITY}

Gaps (JSON):
${JSON.stringify(b, null, 1)}`, { label: `verify:${b[0].kind}:${j + 1}`, phase: 'Verify', schema: VERDICTS })
    .then(r => {
      const got = new Map(((r && r.verdicts) || []).map(v => [v.idx, v]))
      return b.map(g => {
        const { idx, ...gap } = g
        const v = got.get(idx)
        if (!v) return { ...gap, verified: false, verdict: 'unverified: the verifier failed' }  // keep it
        return v.real ? { ...gap, severity: v.severity, verified: true, verdict: v.reason } : null
      })
    })))
const checked = [...batchResults.filter(Boolean).flat(), ...lows]
const confirmed = checked.filter(Boolean)
const unverified = confirmed.filter(g => g.verdict === 'unverified: the verifier failed').length
const order = { high: 0, medium: 1, low: 2 }
confirmed.sort((a, b) => order[a.severity] - order[b.severity])
log(`${confirmed.length} gaps kept (${unverified} unverified because a verifier failed), ${gaps.length - confirmed.length} refuted`)
return { gaps: confirmed, dropped: gaps.length - confirmed.length, unverified }
