export const meta = {
  name: 'baseline-failure-analysis',
  description: 'Root-cause every failed RoboDawn baseline episode and judge where a fast decision model could help',
  phases: [
    { title: 'Analyse', detail: 'one analyst per task group reads traces and images of every failed episode' },
    { title: 'Synthesise', detail: 'skeptical synthesis: failure taxonomy and ranked decision-model insertion points' },
  ],
}

const S = '<임시 폴더>/failures'
const COMMON = `
Project: <저장소>. We study RoboDawn's harness on RoboTwin 2.0: Gemini 3.8 Flash controls a dual-arm robot with
discrete commands (move x/y/z cm, rotate, point down/forward/down45, gripper open/close, home), max 4 commands per turn, 45 turns max,
seeing 4 images per turn (agent_camera overview with grid and fingertip markers, top_camera map, left/right wrist cameras) plus text state
(fingertip positions, gripper opening). Episodes end on success, 45 turns (max_turns), or "object_fell" (a harness early stop when any tracked
object that started on the table falls below z=55, i.e. off the table). Failed baseline episodes (Gemini alone, unmodified harness) are listed below.

Tools: python3 ${S}/view.py <episode_dir> [--full-text] prints a compact per-turn view: commands, results, Gemini's scene/progress/plan,
fingertip positions and the TRUE simulator object positions (analysis only; the model never sees them). Images: <episode_dir>/turnNNN_{agent,top,left,right}_camera.png
are the observation BEFORE turn N's commands; final_*.png after the last command. Use the Read tool on PNGs to look at them; look at images at
least around the decisive turns and the end (the trace's last state is from BEFORE the last turn, so a fall during the last turn shows only in
final_*.png). Episode dirs are relative to <저장소>. Do not edit project files; scratch files go under ${S}/work/.

What a "fast decision model" can and cannot do (measured in this project, be realistic):
- Clef (Cloudflare decision model): answers typed questions (yes/no with P(yes), multiple choice with probabilities, ordinal score) about a
  text state + up to 4 images, ~2.5 s, ~$0.0007 per call; it cannot generate text, coordinates or commands.
  Measured: picking a step DIRECTION toward a target from images fails (near chance) in these randomized scenes, even with a top view or a
  crop; reading/doing arithmetic on coordinates in text is worse than code; "would closing now grasp the object?" from wrist+top crop: AUC 0.50;
  "fingertips within 2 cm of grasp point?": AUC 0.63; choosing among NUMBERED CANDIDATE POINTS drawn on the image: close to Gemini's accuracy;
  confidence is uncalibrated. In live runs it passed 42% of Gemini-written yes/no expectations and relayed closes after a pass were still mostly empty.
- Gemini 3.1 Flash-Lite (small generative VLM): binary yes/no answers, ~2.7 s median (p90 12 s), inconsistent on repeats; passed 61% of checks;
  relayed closes after its pass were empty 59% of the time (vs 65-75% for Gemini's own closes).
- Plain code can use: proprioception, gripper opening (detects empty close / held / lost), motion-planner reachability without moving
  (plan_only), projection of known 3D points onto the camera images, turn/step counts and history. Code and the decision model must NOT use the
  simulator's true object poses at run time (only the images).
A decision model can help only where the needed judgment is a discrete/semantic choice or an event check that it can actually make from
images/text; be honest when the bottleneck is metric perception, dexterity or physics that it cannot fix, and say when plain code would do.

For EACH failed episode decide: the primary cause (pick one from: localization_error, grasp_pose_error (xy roughly right but height/yaw/approach
wrong), unstable_grasp_slip, placement_error, goal_misunderstanding, two_arm_coordination, reachability_planner, collision_knockover,
stuck_loop_no_strategy_change, slow_progress_turn_budget, sim_or_harness_artifact, other) plus secondary causes; the first turn where an
unrecoverable or decisive error happened; how many turns were wasted in repeated failing attempts; a short evidence-based story (cite turns,
numbers: Gemini's estimate vs TRUE positions, gripper openings, planner failures, what the images show); the counterfactual fix (what
information or decision at which turn would most likely have saved it); and whether a fast decision model could supply that
(yes/partly/no) with the concrete question, inputs (which images/text), why you think it is or isn't within its measured ability, and whether
plain code would do it better. Also compare with the successful example episodes (if given) to state what success requires in the task.`

const SCHEMA = {
  type: 'object',
  properties: {
    task_notes: { type: 'string', description: 'what success requires in these tasks and how successful episodes did it' },
    episodes: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          task: { type: 'string' }, set: { type: 'string' }, episode: { type: 'integer' }, ended: { type: 'string' },
          primary_cause: { type: 'string' }, secondary_causes: { type: 'array', items: { type: 'string' } },
          decisive_turn: { type: 'integer' }, wasted_turns: { type: 'integer' },
          story: { type: 'string' }, evidence: { type: 'string' },
          counterfactual_fix: { type: 'string' },
          decision_model: {
            type: 'object',
            properties: {
              could_help: { type: 'string', enum: ['yes', 'partly', 'no'] },
              question: { type: 'string' }, inputs: { type: 'string' },
              reasoning: { type: 'string' }, code_alternative: { type: 'string' },
            },
            required: ['could_help', 'question', 'inputs', 'reasoning', 'code_alternative'],
          },
        },
        required: ['task', 'set', 'episode', 'ended', 'primary_cause', 'secondary_causes', 'decisive_turn', 'wasted_turns', 'story',
                   'evidence', 'counterfactual_fix', 'decision_model'],
      },
    },
    patterns: { type: 'string', description: 'cross-episode patterns in this group' },
  },
  required: ['task_notes', 'episodes', 'patterns'],
}

const groups = args
const keys = Object.keys(groups)
phase('Analyse')
const analyses = await parallel(keys.map(g => () =>
  agent(`${COMMON}

YOUR GROUP: ${g} (tasks ${groups[g].tasks.join(', ')}). Analyse EVERY failed episode below (do not skip any), then the patterns.
Failed episodes (skeleton from code: closes = gripper closes with a result, empty = closes on nothing, planner_fail = moves the planner could
not reach, turns_with_lost_object = turns where the state said a held object was LOST, max_lift_cm = largest rise of each object's z):
${JSON.stringify(groups[g].failed, null, 1)}
Successful example episodes of the same tasks for comparison: ${JSON.stringify(groups[g].successful_examples)}`,
    { label: `analyse:${g}`, phase: 'Analyse', schema: SCHEMA })))

const done = analyses.map((a, i) => a ? { group: keys[i], ...a } : null).filter(Boolean)
const total = done.reduce((n, a) => n + a.episodes.length, 0)
log(`${total} episodes analysed in ${done.length} groups`)

phase('Synthesise')
const SYN = {
  type: 'object',
  properties: {
    taxonomy: { type: 'array', items: { type: 'object', properties: {
      cause: { type: 'string' }, eval_count: { type: 'integer' }, dev_count: { type: 'integer' }, tasks: { type: 'string' },
      mechanism: { type: 'string' }, example_episodes: { type: 'string' } }, required: ['cause', 'eval_count', 'dev_count', 'tasks', 'mechanism', 'example_episodes'] } },
    turn_sinks: { type: 'string', description: 'where the wasted turns go, with numbers' },
    insertion_points: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' }, judgment: { type: 'string', description: 'the exact decision/check the fast model makes' },
      inputs: { type: 'string' }, who_else: { type: 'string', description: 'could code or Gemini do it instead; why the fast model' },
      episodes_addressed: { type: 'string' }, potential: { type: 'string', description: 'successes plausibly recovered and turns saved, with uncertainty' },
      feasibility: { type: 'string', enum: ['high', 'medium', 'low'] }, feasibility_reason: { type: 'string' },
      how_to_test: { type: 'string' } }, required: ['name', 'judgment', 'inputs', 'who_else', 'episodes_addressed', 'potential', 'feasibility', 'feasibility_reason', 'how_to_test'] } },
    not_addressable: { type: 'string', description: 'failure mass a decision model cannot help with, and what would instead' },
    doubts: { type: 'string', description: 'analyst claims you rejected or downgraded and why' },
  },
  required: ['taxonomy', 'turn_sinks', 'insertion_points', 'not_addressable', 'doubts'],
}
const synthesis = await agent(`${COMMON}

You are the skeptical synthesiser. Below are per-episode analyses of ALL failed baseline episodes (43 evaluation, 7 development).
1. Build the failure taxonomy with counts (evaluation and dev separately), merging near-duplicate cause labels, with the mechanism.
2. Quantify where wasted turns go.
3. Rank insertion points where a FAST DECISION MODEL could complement Gemini, most valuable first. Be strict: downgrade any analyst claim that
   needs metric perception or capabilities the measurements above rule out, and prefer plain code where code suffices. Spot-check at least 5
   claims against the traces/images yourself (view.py, Read on PNGs) before accepting them, especially the ones you rank highest.
4. State the failure mass that a decision model cannot address, and what would address it instead.
5. List the analyst claims you rejected or downgraded.

ANALYSES:
${JSON.stringify(done, null, 1)}`, { label: 'synthesise', phase: 'Synthesise', schema: SYN })

return { analyses: done, synthesis }
