# stack_bowls_two (1 success, 2 failures)

**Instruction pattern.** "Stack bowl A (colour/rim description) on top of bowl B". The two bowls look similar.

**Success (ep00).** The right arm moved the base bowl to centre by its rim. The left arm (down45) grasped the top bowl's rim and released it over the base, keeping the ~5 cm rim-to-centre offset. 9 turns. What mattered: which bowl goes on top, rim grasp, offset-aware placement.

**Failure patterns.**
- approach_collision_knockover ×1 (ep02): the first travel move swept a tall white bottle away, and the rim grasp closed empty. With the bowl hidden by the arm, Gemini re-placed both bowls on the right. Terminated at T03, probably by the fall monitor. Low confidence.
- placement_position_error ×1 (ep06): the gripper holding the bowl's rim was centred over the base, so the bowl landed beside it. The bowl had already been dropped once during pitch/roll reach hacks.

**Discrete-judgment failures.** None decisive. ep06 had a one-turn held-bowl identity swap (T05), reverted at T06 with no effect.

**Best Clef opportunity.** None.

**Depth code instead.**
- bowl centre and rim, so the release is offset correctly (ep06)
- clearance from tall distractors on travel (ep02)
- a stable base-bowl centre in place of 5-10 cm turn-to-turn jumps
