# Coding rubric: success ceiling per judgment type (8-task baseline, 80 episodes)

## Purpose

Gemini 3.8 Flash plans every turn of these episodes. We are deciding which judgments a fast decision model (Clef: yes/no,
choice and ordinal questions about images, ~0.3 s) should take over or check. Earlier tests measured how accurately Clef
answers each judgment. Nobody measured how many of our failures a *correct* answer would have turned into successes.
That number is the ceiling. Your coding sets it.

## Sources (in this order of trust)

1. The ground truth in the digest (object poses from the simulator, gripper openings). The robot never saw it.
2. The harness feedback lines (`fingers closed fully: nothing between them`, `fingers stopped at opening X: something is
   between them`, planner refusals). These are truthful.
3. The replay images (`<replay>/images/c<idx>_<camera>.jpg`, one set per turn start; `meta.json` lists captures with
   `turn`). Only valid before the turn where the digest says the replay stops matching the run.
4. The full trace JSON (`prompt`, `reply`, `memory`) when the digest's shortened text is not enough.
5. Gemini's own scene/progress text. **Not truthful.** Use it for what Gemini believed, never for what was true.

For put_bottles_dustbin and place_bread_basket the bottles and breads have no ground-truth poses; rely on 2-5 and say
so in `evidence`. Do not read `reports/`, `outputs/analysis/design_audit*`, `outputs/analysis/_oracle*` or
`outputs/analysis/baseline_failures*`: code from the episode, not from earlier opinions.

## Fields for every episode

- `primary_cause` (failures; `none` for successes) and `secondary_causes`, from this list:
  `collision_knockover` (approach or motion tipped, pushed or flung an object before or during grasp),
  `localization_error` (wrong metric estimate of where an object or target is), `grasp_pose_error` (wrong grasp point
  or orientation; empty closes, slips at close), `unstable_grasp_slip` (held then lost during transport),
  `placement_error` (reached the target but released at the wrong place/height), `orientation_error` (object ended at
  the wrong facing/rotation), `identity_error` (worked on the wrong object or confused two objects),
  `goal_misunderstanding` (misread the instruction or a hidden checker condition), `two_arm_coordination`,
  `reachability_planner` (planner refusals blocked the plan), `stuck_loop_no_strategy_change`,
  `slow_progress_turn_budget` (was making progress but ran out of turns), `sim_or_harness_artifact`, `other`.
- `decisive_turn`: the turn after which success became unlikely (failures).
- `story`: 3-6 sentences, turn numbers, what happened. `evidence`: ground-truth numbers that support the story.
- `end_state`: facing error in degrees if the task has a facing goal (use the digest's yaw about vertical), whether a
  task object left the table (turn), what was toppled, distance to the goal at the end.
- `persistence` (all episodes, success and failure alike, so the rates can be compared):
  - `dropped_own_judgment`: Gemini stated a correct fact or plan about the scene (verified against ground truth) and
    later contradicted or ignored it without new evidence.
  - `flip_flop`: Gemini's plan or belief about the same thing alternated back and forth at least twice.
  - `retarget`: Gemini switched which physical object it treated as the task object (or the target location) at least
    once, right or wrong.
- `recovered_errors`: judgment errors that happened but were later corrected (type from the list below, turn).

## Judgment types

Code every type for every failure. For successes, fill only types where a correct answer would have saved several
turns or where an error was recovered; leave the rest out.

| type | the question a fast model would answer |
|---|---|
| `facing` | Is the object turned the right way (shoe toe direction, QR face toward the robot)? |
| `identity` | Is this the instructed object, the same one as at turn 1, and not a look-alike? |
| `alignment` | Are the fingertips over the intended grasp point right now (before a close)? |
| `topple_watch` | Has an object tipped, been pushed or moved compared with a reference image? (after the fact) |
| `collision_risk` | Will the next motion hit or push an object? (before the motion) |
| `placement` | Before release: is the held object over or inside the target at a safe height? After release: is it in place? |
| `held_state` | Is the object still in the gripper (beyond what the opening reading already says)? |
| `task_condition` | A hidden checker condition (hold zone, grippers open/closed at the end, retract) — task information, not perception |
| `progress_stall` | Is the robot repeating a failing action without progress, so it should change strategy? |

For each type give:

- `ceiling`:
  - `likely`: if at `turn` Gemini had been told the correct answer as one short reliable sentence, it would more likely
    than not have succeeded, given the remaining turns and steps, whether the scene was still recoverable, and the
    motion competence Gemini showed in this episode.
  - `possible`: a real but minority chance (about 20-50%); other things would also have had to go right.
  - `unlikely`: the judgment was relevant, but even a correct answer would probably not have saved the episode (the
    object was already off the table, other errors dominate, too few turns left).
  - `none`: no moment where this judgment mattered.
- `turn`: when the answer would have been needed.
- `already_available`: true if the same information was already in Gemini's prompt in plain words (for example the
  gripper feedback already said the close was empty). A ceiling with `already_available` true is not something a new
  checker adds; it means Gemini ignored information it had.
- `visible`: could a fast model see the answer in the robot's cameras at that moment (`yes`, `partial`, `no`,
  `unknown`)? For example a shoe toe hidden under the gripper is `no`.
- `why`: one or two sentences with turn numbers and ground-truth numbers.

Then `decisive_judgment`: the single judgment type whose correct answer would most plausibly have flipped the
episode, or one of `none_motion` (execution/motion skill, no judgment fixes it), `none_physics`, `none_budget`,
`none_reachability`, `none_other`. Successes: `none_other`.

Be strict. A ceiling is an upper bound we will use to decide what to build; inflated `likely` codes waste the next
experiment. Recovering after a topple or after a shoe has left the table is not success unless the scene shows it was
still possible. Detecting a failure only to stop early is not a success and does not count.
