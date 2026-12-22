# pick_dual_bottles: 1 success, 9 failures

**Instruction pattern.** Grab two named bottles at once, one per arm (red-cap/brown on the left, green on the right), with distractor bottles on the table.

**Success (ep08).** Inward yaw and small nudges at z~87, and both closes caught a bottle first try. The arms then lifted, retracted to y~-5 and moved inward to x~±15. Success fired only after that last inward move, so the demo hold pose seems to be part of the success check.

**Failure patterns.**
- Approach knockover: 5 (ep00/02/04/07/09).
- Grasp pose: 1 (ep01).
- Slip in transport: 1 (ep03).
- Holding-state error: 1 (ep05).
- Misread success condition: 1 (ep06).

Every failure toppled a bottle; the success did not. In ep02/05/06/07 both bottles were finally held above z~95 but at |x|=22–41, and success never fired. Gemini believed the checker needs z≥95 and |x|≥20. Lying bottles cost 5–12 empty closes per episode.

**Discrete failures.**
- ep05: Gemini opened a gripper still holding a bottle (opening 0.70, state "still holding"). The hand-over that followed swapped the arms.
- Upright/lying flip-flops in ep01/02/07/09 kept changing the grasp plan. They were secondary.

**Best Clef opportunity.**
- Holding check (wrist view vs post-grasp frame) before any gripper-open command (ep05, possible).
- Upright/lying vs turn-1 crop (ep02, possible).

**Depth code instead.**
- Approach clearance (the dominant cause).
- Bottle height, for upright vs lying.
- Distance to the demo hold pose.
- A rule on the existing holding flag.
