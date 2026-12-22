# RoboDawn 40-task failure reading: instructions for each reader

## Background

The RoboDawn harness lets Gemini 3.8 Flash control a dual-arm robot in RoboTwin 2.0 (domain-randomized scenes).
- Each turn the model sees 4 images (head camera, top camera, two wrist cameras) and a text state.
- It replies with scene / progress / plan text and 1-4 discrete commands:
  - `<arm> move x/y/z ±cm`
  - `rotate roll/pitch/yaw ±deg`
  - `point down/forward/down45`
  - `gripper open/close/0..1`
  - `home`, `wait`, `done`
- World frame is in cm: +x right, +y forward (away from the robot), +z up. The table top is at z ≈ 64.
- An episode ends on success, 45 turns, 3× `done`, an object falling off, or the step budget.
- Gripper feedback appears after each close:
  - "fingers closed fully: nothing between them" means an empty close.
  - "fingers stopped at opening X: something is between them" means probably grasped.

Earlier we analysed 10 other tasks. There, the 43 failures were mostly geometric:
- 17 approach collisions that knocked the object over before a grasp
- 14 grasp-point or grasp-pose errors with repeated empty closes
- 5 placement errors
- 3 hidden success conditions
- 3 harness artifacts
- 1 slip

**The question now:** across the remaining tasks, how many failures hinge on a discrete judgment instead? By that we mean which object, which order, which side or facing, which part, whether a state was reached, whether to declare done, or whether something is still held. We also want to know whether Gemini had the right judgment earlier and later dropped or reversed it.

**Why we ask.** The project has two components besides Gemini:
- **Clef**, a fast discriminative model. You give it a question and options, and it returns a probability per option (~0.7 s, very cheap).
  - Good at: choosing among candidates that someone else drew or listed; same/different comparison of the current image against a reference image (e.g. "has the object toppled compared with the start", AUC 0.97).
  - Bad at: reading distances, choosing motion directions, fine alignment before a close (AUC ~0.6).
- **Depth-based geometry code**, which measures object centre, height and size to ~0.2 cm when it tracks the right object.

We need honest evidence of where Clef, as opposed to code or Gemini itself, could change an outcome. "No Clef opportunity" is a valid and probably common answer. Do not force one.

## Reading procedure

1. **Open your own tab.** Call `mcp__Claude_Browser__preview_start` with `url` set to your first episode's URL, and keep the returned `tabId`. Pass that `tabId` on every browser call, and never act on other tabs (other readers are using them).
   - If the browser tools are not available to you, stop immediately and report that.
2. **Read each episode.**
   - Navigate your tab to `https://robodawn.top/results/#/episodes/robotwin/<task>/ep<NN>@<turns>`. The `@<turns>` makes the page render every turn's trace.
   - Run `mcp__Claude_Browser__javascript_tool` (action `javascript_exec`, your `tabId`) with the exact contents of `outputs/analysis/robodawn40/_extract.js`. Read that file once at the start.
   - It returns the header and instruction, `TURNS_RENDERED`, a compact per-turn trace (`#Tnn scene / progress / plan / result line / commands with feedback`), and the last turn's commands.
   - If the text is "Loading…" or `TURNS_RENDERED` is far below the turn count, wait a few seconds and run it once more.
3. **Access rules.** The site blocks non-browser clients, so read it only the way a visitor would.
   - Open one episode at a time.
   - Read only the rendered page.
   - Do not call `fetch`/XHR, do not request `episode.json` or image URLs directly, do not download files, and do not visit other sites.
   - Screenshots (`computer` screenshot or zoom with your `tabId`) are optional and only for cases where the text is insufficient. If they fail, continue text-only.
4. **Read each task's success episode first** when one is listed, so you know what a working strategy looks like.

## Output

After each episode, immediately append one JSON line to `outputs/analysis/robodawn40/<task>.jsonl`. Use Bash with a heredoc, or Write if the file is new, and do not overwrite lines already written. Do not modify any other files.

### Failure episode fields

| Field | Content |
|---|---|
| `task` | task name |
| `episode` | episode number |
| `turns` | number of turns |
| `outcome` | `"failure"` |
| `instruction` | the task instruction |
| `end_state` | one sentence on the final situation |
| `primary_cause` | one of the causes listed below |
| `secondary_causes` | list of causes from the same set |
| `decisive_turn` | the turn where the episode was effectively lost |
| `decision_kind` | `geometric` (where, how far, grasp pose, approach path), `discrete`, `execution_physics` (slip, ejection, unavoidable dynamics), `harness`, or `unclear` |
| `discrete_type` | only when `discrete`; one of the types listed below |
| `dropped_own_judgment` | `{"value": bool, "turns": "...", "what": "..."}`: Gemini stated the correct fact or plan earlier, then acted against it |
| `flip_flop` | `{"value": bool, "what": "..."}`: repeated reversal of the same decision |
| `false_done` | bool: Gemini claimed completion or sent `done` while the goal was unmet |
| `topple_or_drop` | `{"value": bool, "turn": n or null}` |
| `empty_closes` | count of "closed fully: nothing between them" |
| `irreversible_turn` | first turn after which success looked unreachable, or `null` |
| `clef_opportunity` | `null`, or the object described below |
| `evidence` | 1-3 short items, `"Tnn: what happened"`; paraphrase, and quote at most 15 words |
| `confidence` | `high`, `medium` or `low` |

**`primary_cause`** is one of:
- `approach_collision_knockover`
- `grasp_point_or_pose_error`
- `placement_position_error`
- `final_orientation_or_facing_error`
- `wrong_object_or_order`
- `false_completion`
- `hidden_or_misread_success_condition`
- `drop_or_slip_during_transport`
- `state_tracking_error` (believed holding, placed or done when not; lost track of the subgoal)
- `reachability_or_planner_loop`
- `harness_or_sim_artifact`
- `other:<short>`

**`discrete_type`** is one of:
- `object_identity`
- `order_sequence`
- `facing_orientation_semantic` (e.g. which way a shoe tip or QR code faces)
- `part_choice`
- `state_or_done_judgment`
- `holding_state`
- `subgoal_tracking`
- `other:<short>`

**`clef_opportunity`**, when not `null`, has these fields:

| Field | Content |
|---|---|
| `question` | the question to ask Clef |
| `options` | list of answer options |
| `when` | the trigger, e.g. "after each yaw rotation while holding" |
| `inputs` | which camera views to use, and the reference image for a same/different question |
| `system_action` | what the system would do with the answer |
| `flip_likelihood` | `likely`, `possible` or `unlikely`: would the episode plausibly have succeeded |
| `depth_code_could_answer` | `yes`, `partly` or `no`, with the reason |
| `gemini_already_had_it` | notes |

### Success episode fields

Write one line per success episode with `task`, `episode`, `turns`, `outcome: "success"`, `instruction`, and `strategy`: 2-3 sentences on how it succeeded and which judgments mattered.

### Task summary

After finishing a task, write `outputs/analysis/robodawn40/<task>__summary.md` (under 250 words) covering:
- the instruction pattern
- the success strategy
- failure patterns with counts
- the discrete-judgment failures
- the best Clef opportunity for the task (or "none")
- what depth geometry code would fix instead

## Final reply

Keep the final reply under 400 words. For each task, give one compact line:
- number of failures read
- `primary_cause` counts
- `decision_kind` counts
- `discrete_type` counts
- number of episodes with `dropped_own_judgment`, `flip_flop`, `false_done`
- number of `clef_opportunity` entries rated `likely` and `possible`

Then list the 2-3 strongest Clef opportunities in your group with their episode ids, and anything surprising.
