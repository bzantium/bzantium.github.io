export const meta = {
  name: 'research-post-review',
  description: 'Independent reviewers find gaps in a research post plan, its experiments or its draft; skeptics verify each gap',
  whenToUse: 'Called by the research-post skill once per round, with stage plan, experiments or draft',
  phases: [
    { title: 'Find', detail: 'one reviewer per lens (including scope, which argues for less), each reading the files fresh' },
    { title: 'Merge', detail: 'merge duplicates across lenses and against known gaps' },
    { title: 'Verify', detail: 'skeptics try to refute each high or medium gap, in batches of up to 5 of the same kind' },
  ],
}

// args: { stage: 'plan'|'experiments'|'draft', round: number, repo: string, post: string|null,
//         skill: string (absolute path of the blog-post skill folder), known: string[] }
const A = args || {}
const STAGE = A.stage
const REPO = A.repo
const POST = A.post
const KNOWN = Array.isArray(A.known) ? A.known : []
const SKILL = A.skill
const POSTS_DIR = POST ? POST.replace(/[^/]+$/, '') : null  // the blog repo's _posts/, next to the draft
const POST_FILE = POST ? POST.split('/').pop() : null
if (!['plan', 'experiments', 'draft'].includes(STAGE) || !REPO) {
  throw new Error('args needs stage (plan|experiments|draft) and repo (absolute path)')
}
if (STAGE === 'draft' && !POST) throw new Error('stage draft needs post (absolute path of the draft)')
if (STAGE === 'draft' && !SKILL) throw new Error('stage draft needs skill (absolute path of the blog-post skill folder)')

const SEVERITY = `Severity scale:
- high: the promise or a headline claim isn't supported, a comparison is unfair or confounded, a number is wrong, a command doesn't run.
- medium: an obvious question a knowledgeable reader would ask is unanswered (a missing baseline, size, load or repeat), a claim says more than the data, a mechanism is asserted without evidence.
- low: wording, a nicer figure, an extra that the post doesn't need.
For scope gaps (work that drifted from the promise):
- high: a thread spends a large share of the compute cap, or a section a large share of the post, on a minor point; or experiments no post sentence uses are still being run.
- medium: a follow-up more than two levels deep on one question, or a side question that should be parked.
- low: a small trim.`

const KINDS = `kind is one of: experiment (needs a new or repeated measurement), text (the post's wording or structure), figure (a chart, diagram or cover), code (the companion repo's code, scripts, README or commands), scope (work to close, cut or park because it has drifted from the promise).`

const SCOPE_PLAN = `You pull the other way from the other reviewers: they look for what is missing, you look for what is more than the promise needs. Read ${REPO}/docs/brief.md (the promise and structure) and ${REPO}/docs/plan.md (the serves and thread columns). Nothing has run yet, so judge the plan only. Report as kind "scope": experiments with no serves entry, experiments whose result would not change any sentence of the post whichever way it comes out, threads planned deeper than two levels, side questions that belong in "Parked threads". For each, say what to cut or park and what the post loses (ideally nothing). Do not report missing work.`

const SCOPE = `You pull the other way from the other reviewers: they look for what is missing, you look for what has drifted from the promise in brief.md. Read ${REPO}/docs/brief.md (the promise and structure), ${REPO}/docs/plan.md (the serves and thread columns) and ${REPO}/docs/journal.md (compute by thread). Report as kind "scope": experiments or threads whose result would not change any sentence of the post, follow-ups more than two levels deep on one question, a thread taking a large share of compute for a small part of the story, interesting side questions that belong in "Parked threads" instead. For each, say what to close, cut or park and what the post loses (ideally nothing). Do not report missing work.`

const FILES = `Companion repo: ${REPO}. Read ${REPO}/docs/brief.md first (reader, promise, hypotheses, narrative style), then what your lens needs among ${REPO}/docs/plan.md, ${REPO}/docs/results.md, ${REPO}/results/, ${REPO}/results/env.tsv, the benchmark and analysis code.${POST ? ` The post draft: ${POST}.` : ''}`

const KNOWN_TEXT = KNOWN.length
  ? `Gaps already in the ledger (any status). Do not report these again, even reworded:\n${KNOWN.map(k => `- ${k}`).join('\n')}`
  : 'The ledger is empty.'

const LENSES = {
  plan: [
    { key: 'method', ask: 'You are a skeptical methodologist. Will each planned experiment actually decide its hypothesis? Look for confounds, missing controls, unfair comparisons (a framework not used the way its docs recommend, different settings on each side), too few repeats, and hypotheses that cannot come out false.' },
    { key: 'coverage', ask: 'You are an expert reader of this topic. What would you ask for first that the plan does not measure: the obvious baseline, a second size or load, the other side\'s recommended mode, the case practitioners actually run? Only gaps that matter for the promise.' },
    { key: 'feasibility', ask: 'You check feasibility. Can each experiment run on the stated environment within its estimate? Look for memory limits, missing features, steps that need hardware or access not listed, estimates that look optimistic. Check versions and docs where you can.' },
    { key: 'promise', ask: 'You check the story. If every experiment succeeds, does the post keep its promise and answer its main question in the chosen narrative style? What result would the post need that no experiment produces?' },
    { key: 'scope', ask: SCOPE_PLAN },
  ],
  experiments: [
    { key: 'method', ask: 'You are a skeptical methodologist. Read the results and the code that produced them. Look for confounds (warm vs cold, different versions or flags across a comparison, unsynchronized timing), unfair comparisons, too few repeats for the spread, and conclusions the numbers do not support.' },
    { key: 'coverage', ask: 'You are an expert reader of this topic. Given the promise and what has been measured so far, what would you still demand before believing the main claim? Only gaps that matter for the promise.' },
    { key: 'repro', ask: 'You check reproducibility and traceability. Does every number in docs/results.md trace to a raw file in results/ and a run tag in env.tsv? Do generated tables match the raw data (recompute a few)? Can the scripts be rerun from the README as written? Run cheap checks yourself (recompute a mean, run a script with --help or on CPU); do not start hardware runs.' },
    { key: 'anomaly', ask: 'You hunt anomalies. Look for numbers that are too good, kinks or jumps in a sweep, variance larger than the effect, results that disagree with the docs or with each other. Each anomaly is a gap until explained, but say which post sentence it threatens; an anomaly that touches none is low.' },
    { key: 'scope', ask: SCOPE },
  ],
  draft: [
    { key: 'facts', ask: 'You fact-check. For every claim in the post, captions and alt text included (numbers, causes, comparisons, conditions, the order things were tried), find its support in docs/results.md, results/, or the notes. The brief is the plan, not evidence. Report claims with no support or that say more than the data.' },
    { key: 'reader', blind: true, ask: `You are the post's reader, as described in the brief's Reader line, and you know nothing else. Read ONLY ${POST} and the line starting "- **Reader:**" in ${REPO}/docs/brief.md; do not open anything else in the brief, the results or the code. Report where you got lost: undefined terms, skipped steps, a figure you could not read, a title or TL;DR that does not match the body, a weak ending, a question you were left with.` },
    { key: 'expert', ask: 'You are a skeptical expert on this topic reading the published post. What would you reply in a comment: an experiment the post should have run, a fairer setting, an alternative explanation not ruled out, a claim that holds only on this hardware? Check the repo before claiming something is missing.' },
    { key: 'craft', ask: `You check the post against the blog-post skill: ${SKILL}/SKILL.md (rules), ${SKILL}/references/structure.md (the chosen narrative style's arc and pitfalls), ${SKILL}/references/style.md (voice, numbers, tables, figures, the pre-publish checklist) and ${SKILL}/references/site.md (front matter, cover, markup). Any "·" or em dash is high. Check the headings against structure.md's "Headings": list every heading of the other posts (grep -HE "^#{2,3} " ${POSTS_DIR}*.md | grep -v "${POST_FILE}", so the draft's own headings are not in the list) and report any this draft reuses (other than "Further reading" and "Try it yourself") or any heading that names a role ("The setup", "Where it ended up") instead of the content; also report an opening or ending that copies an earlier post's moves without the material calling for them. If the post has a Try it yourself section, check that it fits the rule in structure.md ("When a post gets Try it yourself", including its large-machine recipe exception) and that its commands match the repo README and scripts; if it has none, check that it ends with the code link line to the README's #reproduce section. Open the cover image named in the front matter (image:, a path under ${POSTS_DIR}../) and check it against site.md's "Cover image": its title, subtitle or a phrase from them drawn on the cover is medium (kind figure), and so are a cover with no message line, a message that doesn't state a finding, and a cover that would fit another post just as well.` },
    { key: 'scope', ask: `${SCOPE} In the draft, also look for sections, tables or figures that do not serve the promise (a corner studied in more depth than the story needs), which should be cut or moved to the repo's docs.` },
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
          kind: { type: 'string', enum: ['experiment', 'text', 'figure', 'code', 'scope'] },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
          claim: { type: 'string', description: 'What is wrong or missing, in one or two sentences' },
          evidence: { type: 'string', description: 'File and line, the number, or the command that shows it' },
          action: { type: 'string', description: 'What to do about it, concretely' },
          lens: { type: 'string', description: 'Which lens or lenses reported it; when merging, keep every source lens, comma-separated' },
          cost: { type: 'string', description: 'For experiment gaps: hardware and estimated hours; otherwise empty' },
        },
        required: ['kind', 'severity', 'claim', 'evidence', 'action', 'cost'],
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
  agent(`Review round ${A.round ?? '?'} of a blog post project, stage "${STAGE}".

${l.ask}

${l.blind ? 'Open only the files named above.' : FILES}

${KNOWN_TEXT}

${SEVERITY}
${KINDS}

Report only gaps you checked against the files yourself, with evidence a reader can find. Fewer real gaps beat many guesses. Do not edit any file.`,
    { label: `find:${l.key}`, phase: 'Find', schema: GAPS })
    .then(r => (r ? r.gaps.map(g => ({ ...g, lens: l.key })) : []))))
const all = found.filter(Boolean).flat()
log(`${all.length} candidate gaps from ${LENSES[STAGE].length} lenses`)
if (!all.length) return { gaps: [], dropped: 0 }

// Barrier on purpose: merging needs every lens's findings at once.
phase('Merge')
const merged = await agent(`Merge these review findings from several reviewers. Combine findings that describe the same problem and have the same kind (keep the clearest wording, the highest severity, and all evidence). Never merge findings of different kinds: a "scope" finding that argues for less work on the same experiment as an "experiment" finding that argues for more must stay as two findings, so the session can weigh both. Remove any that repeat a gap already in the ledger. Keep everything else unchanged.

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
  agent(`Reviewers reported these gaps in a blog post project (stage "${STAGE}"). Try to refute each one separately: read the files and decide whether it is real and whether it matters for the post's promise in ${REPO}/docs/brief.md. Judge every gap on its own evidence; one being real or false says nothing about the others. Default to real=false if you cannot confirm it in the files. If it is real, you may lower or raise its severity. Return one verdict per gap, using its idx.

${FILES}

${SEVERITY}

Gaps (JSON):
${JSON.stringify(b, null, 1)}

Do not edit any file.`, { label: `verify:${b[0].kind}:${j + 1}`, phase: 'Verify', schema: VERDICTS })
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
