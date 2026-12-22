# shake_bottle_horizontally: summary (1 success, 1 failure read)

**Instruction pattern.** "Grip/hold the <described> bottle and shake it horizontally/sideways", sometimes naming the arm. The bottle lies on its side among upright distractors.

**Success strategy (ep00).**
- Top-down approach with the left arm.
- Four empty closes, each nudging the rolling bottle forward. Gemini re-localised it every time and switched to point down45 for y > 0.
- The fifth close held, and success fired immediately on a 3 cm lift plus ±x shake.

**Failure patterns.** 1 × reachability_or_planner_loop (ep02):
- The right arm started with `rotate roll -85` instead of `point down`, so the planner produced partial moves with sideways drift.
- The fingertips pushed the bottle about 18 cm and knocked a distractor bottle over.
- No close was attempted before the episode ended at T12. The early stop is unexplained; the trace shows no done or fall message.

**Discrete-judgment failures.** None. Both episodes turn on geometry and reachability around a rolling cylinder.

**Best Clef opportunity.** None. The decisions that mattered were approach pose and fine alignment, where Clef is weak. A topple check on distractors would only have flagged the knock-over, not prevented the failure.

**What depth geometry code would fix instead.**
- Track the bottle's axis and centre after every contact, since it rolls 5-10 cm per bump.
- Generate a grasp across the bottle axis at the measured centre.
- Choose point down vs down45 from the target y, instead of letting Gemini use raw roll rotations.
