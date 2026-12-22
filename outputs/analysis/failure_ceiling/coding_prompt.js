export const meta = {
  name: 'failure-ceiling-coding',
  description: 'Re-code the 80 baseline episodes with ground truth and count, per judgment type, how many failures a correct answer could flip',
  phases: [
    { title: 'Code', detail: 'one coder per task (all 10 episodes) plus two blind second coders over half the failures' },
    { title: 'Adjudicate', detail: 'resolve disagreements between first and second coders' },
    { title: 'Refute', detail: 'skeptics try to downgrade every likely/possible ceiling claim' },
  ],
}

const ROOT = '<저장소>'
const JTYPES = ['facing', 'identity', 'alignment', 'topple_watch', 'collision_risk', 'placement', 'held_state', 'task_condition', 'progress_stall']
const CAUSES = ['collision_knockover', 'localization_error', 'grasp_pose_error', 'unstable_grasp_slip', 'placement_error', 'orientation_error', 'identity_error', 'goal_misunderstanding', 'two_arm_coordination', 'reachability_planner', 'stuck_loop_no_strategy_change', 'slow_progress_turn_budget', 'sim_or_harness_artifact', 'other']
const DECISIVE = [...JTYPES, 'none_motion', 'none_physics', 'none_budget', 'none_reachability', 'none_other']
const NUL_INT = { type: ['integer', 'null'] }
const NUL_STR = { type: ['string', 'null'] }

const JUDGMENT = {
  type: 'object',
  properties: {
    type: { enum: JTYPES },
    ceiling: { enum: ['likely', 'possible', 'unlikely', 'none'] },
    turn: NUL_INT,
    already_available: { type: 'boolean' },
    visible: { enum: ['yes', 'partial', 'no', 'unknown'] },
    why: { type: 'string' },
  },
  required: ['type', 'ceiling', 'turn', 'already_available', 'visible', 'why'],
}
const EPISODE = {
  type: 'object',
  properties: {
    task: { type: 'string' },
    episode: { type: 'integer' },
    outcome: { enum: ['success', 'failure'] },
    primary_cause: { enum: [...CAUSES, 'none'] },
    secondary_causes: { type: 'array', items: { enum: CAUSES } },
    decisive_turn: NUL_INT,
    story: { type: 'string' },
    evidence: { type: 'string' },
    end_state: {
      type: 'object',
      properties: { facing_error_deg: { type: ['number', 'null'] }, off_table: NUL_STR, toppled: NUL_STR, goal_distance: NUL_STR },
      required: ['facing_error_deg', 'off_table', 'toppled', 'goal_distance'],
    },
    persistence: {
      type: 'object',
      properties: { dropped_own_judgment: { type: 'boolean' }, flip_flop: { type: 'boolean' }, retarget: { type: 'boolean' }, notes: { type: 'string' } },
      required: ['dropped_own_judgment', 'flip_flop', 'retarget', 'notes'],
    },
    recovered_errors: {
      type: 'array',
      items: { type: 'object', properties: { type: { enum: JTYPES }, turn: NUL_INT, note: { type: 'string' } }, required: ['type', 'turn', 'note'] },
    },
    judgments: { type: 'array', items: JUDGMENT },
    decisive_judgment: { enum: DECISIVE },
    confidence: { enum: ['high', 'medium', 'low'] },
  },
  required: ['task', 'episode', 'outcome', 'primary_cause', 'secondary_causes', 'decisive_turn', 'story', 'evidence', 'end_state', 'persistence', 'recovered_errors', 'judgments', 'decisive_judgment', 'confidence'],
}
const CODING = { type: 'object', properties: { episodes: { type: 'array', items: EPISODE } }, required: ['episodes'] }

const COMMON = `Working directory: ${ROOT}. Read the rubric at outputs/analysis/failure_ceiling/rubric.md first and follow it exactly; it defines every field, the judgment types and the ceiling levels.
Each episode has a digest (markdown) built from the run's trace: the instruction, the RoboTwin success checker, ground-truth object poses per turn (the robot never saw these), task metrics against the checker, gripper feedback, Gemini's commands and its scene/progress/plan text, and the replay-capture status. Read every digest in full. Open the full trace JSON (path in the digest) or the replay images whenever the digest is not enough, and always before you code a ceiling as likely or possible: check the turn, the scene state at that turn, the remaining turns and steps, and whether the scene was still recoverable.
Be strict: these ceilings are upper bounds that decide the next experiment. Quote ground-truth numbers in evidence and why.
For failures, give all nine judgment types (${JTYPES.join(', ')}), each exactly once. For successes, give only the types where an error was recovered or a correct answer would have saved several turns.
Do not read reports/, outputs/analysis/design_audit*, outputs/analysis/_oracle* or outputs/analysis/baseline_failures*; code from the episodes themselves.`

const tasks = args.tasks
const double = args.double

function promptA(t) {
  const list = t.episodes.map(e => `- episode ${e.episode} (${e.outcome}): ${e.digest}`).join('\n')
  return `You are coding one task of a robot-manipulation baseline for a success-ceiling analysis.
${COMMON}
Task: ${t.task}. Code all 10 episodes below. Read the successful episodes too: they show what this task needs and what motion competence Gemini has, which you need when judging whether a correct answer would have been enough.
${list}
Return every episode.`
}

function promptB(list) {
  const lines = list.map(e => `- ${e.task} episode ${e.episode}: ${e.digest}`).join('\n')
  return `You are an independent second coder of robot-manipulation failures for a success-ceiling analysis. Another coder codes the same episodes separately; you cannot see their work and must not look for it.
${COMMON}
All episodes below are failures. To judge what each task needs, you may read digests of successful episodes of the same task (outputs/analysis/failure_ceiling/digests/<task>__eNN.md; outputs/analysis/failure_ceiling/episodes.json lists outcomes).
${lines}
Return every episode.`
}

phase('Code')
const thunks = [
  ...tasks.map(t => () => agent(promptA(t), { label: `code:${t.task}`, phase: 'Code', schema: CODING })),
  ...double.map((list, i) => () => agent(promptB(list), { label: `second-coder:${i + 1}`, phase: 'Code', schema: CODING })),
]
const coded = await parallel(thunks)
const aRes = coded.slice(0, tasks.length)
const bRes = coded.slice(tasks.length)
tasks.forEach((t, i) => { if (!aRes[i]) log(`first coding missing for ${t.task}`) })

const key = e => `${e.task}#${e.episode}`
const A = {}, B = {}
aRes.filter(Boolean).forEach(r => r.episodes.forEach(e => { A[key(e)] = e }))
bRes.filter(Boolean).forEach(r => r.episodes.forEach(e => { B[key(e)] = e }))
log(`first coding: ${Object.keys(A).length} episodes; second coding: ${Object.keys(B).length} failures`)

const level = c => (c === 'likely' ? 'likely' : c === 'possible' ? 'possible' : 'no')
const ceilOf = (e, t) => { const j = (e.judgments || []).find(x => x.type === t); return j ? j.ceiling : 'none' }
const disputes = []
for (const k of Object.keys(B)) {
  const a = A[k], b = B[k]
  if (!a) continue
  const fields = []
  for (const t of JTYPES) if (level(ceilOf(a, t)) !== level(ceilOf(b, t))) fields.push(t)
  if (a.decisive_judgment !== b.decisive_judgment) fields.push('decisive_judgment')
  if (!fields.length) continue
  const show = e => ({
    primary_cause: e.primary_cause, decisive_turn: e.decisive_turn, decisive_judgment: e.decisive_judgment, story: e.story,
    judgments: (e.judgments || []).filter(j => fields.includes(j.type)),
  })
  disputes.push({ task: a.task, episode: a.episode, digest: `outputs/analysis/failure_ceiling/digests/${a.task}__e${String(a.episode).padStart(2, '0')}.md`, fields, coder_1: show(a), coder_2: show(b) })
}
log(`${disputes.length} double-coded episodes have disagreements`)

phase('Adjudicate')
const ADJ = {
  type: 'object',
  properties: {
    decisions: {
      type: 'array',
      items: {
        type: 'object',
        properties: { task: { type: 'string' }, episode: { type: 'integer' }, field: { type: 'string' }, final: { type: 'string' }, reason: { type: 'string' } },
        required: ['task', 'episode', 'field', 'final', 'reason'],
      },
    },
  },
  required: ['decisions'],
}
let adjudication = { decisions: [] }
if (disputes.length) {
  adjudication = (await agent(`You adjudicate disagreements between two independent coders of robot-manipulation failures (success-ceiling analysis).
Working directory: ${ROOT}. Read outputs/analysis/failure_ceiling/rubric.md first. For each disputed episode, read its digest and, where needed, the trace JSON and replay images, then decide each disputed field yourself from the evidence. Neither coder is presumed right. Be strict: a ceiling of likely or possible needs a recoverable scene, enough turns left and a plausible path to success once Gemini knows the answer.
For a judgment-type field, final is one of likely, possible, unlikely, none. For decisive_judgment, final is one of ${DECISIVE.join(', ')}.
Disputes (JSON):
${JSON.stringify(disputes, null, 1)}
Return one decision per disputed field.`, { label: 'adjudicate', phase: 'Adjudicate', schema: ADJ })) || { decisions: [] }
}

// final codes: first coding, with adjudicated fields replaced
const FINAL = JSON.parse(JSON.stringify(A))
for (const d of adjudication.decisions) {
  const e = FINAL[`${d.task}#${d.episode}`]
  if (!e) continue
  if (d.field === 'decisive_judgment') { e.decisive_judgment = d.final; continue }
  const j = (e.judgments || []).find(x => x.type === d.field)
  if (j) { j.ceiling = d.final; j.why = `${j.why} [adjudicated: ${d.reason}]` }
  else e.judgments.push({ type: d.field, ceiling: d.final, turn: null, already_available: false, visible: 'unknown', why: `[adjudicated: ${d.reason}]` })
}

phase('Refute')
const claims = []
for (const e of Object.values(FINAL)) {
  if (e.outcome !== 'failure') continue
  for (const j of e.judgments || []) {
    if (j.ceiling === 'likely' || j.ceiling === 'possible') {
      claims.push({ task: e.task, episode: e.episode, digest: `outputs/analysis/failure_ceiling/digests/${e.task}__e${String(e.episode).padStart(2, '0')}.md`,
        type: j.type, ceiling: j.ceiling, turn: j.turn, already_available: j.already_available, visible: j.visible, why: j.why })
    }
  }
}
claims.sort((x, y) => (x.task + x.episode).localeCompare(y.task + y.episode))
log(`${claims.length} likely/possible claims go to the skeptics`)
const VERD = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: { task: { type: 'string' }, episode: { type: 'integer' }, type: { type: 'string' }, verdict: { enum: ['keep', 'possible', 'unlikely'] }, reason: { type: 'string' } },
        required: ['task', 'episode', 'type', 'verdict', 'reason'],
      },
    },
  },
  required: ['verdicts'],
}
const half = Math.ceil(claims.length / 2)
const groups = claims.length ? [claims.slice(0, half), claims.slice(half)].filter(g => g.length) : []
const skeptic = (await parallel(groups.map((g, i) => () => agent(`You are a skeptic reviewing success-ceiling claims about robot-manipulation failures. Each claim says that if Gemini (the planner) had been given the correct answer to one judgment at one turn, the failed episode would likely (or possibly) have succeeded.
Working directory: ${ROOT}. Read outputs/analysis/failure_ceiling/rubric.md first. Try to REFUTE each claim from the digest, the trace JSON and the replay images. Ask: was the scene still recoverable at that turn; were there enough turns and steps left; would Gemini, given this one fact, have acted correctly, judging by its motion competence in this episode and the task's successful episodes; would a different error (motion, planner, another object) still have sunk it; was the information already in Gemini's prompt (then a new checker adds nothing, though the ceiling may stand); is the claimed turn right.
verdict: keep (the level stands), possible (a likely claim downgraded to possible, or a possible claim confirmed at possible), unlikely (refuted). If you are unsure whether a likely claim holds, downgrade it.
Claims (JSON):
${JSON.stringify(g, null, 1)}
Return one verdict per claim.`, { label: `skeptic:${i + 1}`, phase: 'Refute', schema: VERD })))).filter(Boolean)

const verdicts = skeptic.flatMap(s => s.verdicts)
const POST = JSON.parse(JSON.stringify(FINAL))
for (const v of verdicts) {
  const e = POST[`${v.task}#${v.episode}`]
  const j = e && (e.judgments || []).find(x => x.type === v.type)
  if (!j) continue
  if (v.verdict === 'unlikely') j.ceiling = 'unlikely'
  else if (v.verdict === 'possible') j.ceiling = 'possible'
  j.skeptic = `${v.verdict}: ${v.reason}`
}
log(`skeptics returned ${verdicts.length} verdicts for ${claims.length} claims`)

return { first: A, second: B, disputes, adjudication, claims, verdicts, final: FINAL, post_skeptic: POST }
