# stack_bowls_three summary (1 success, 4 failures)

**Instruction pattern.** Stack three identical bowls ("one by one", "bottom to top", and similar). Order and identity are free, so there is no real discrete choice.

**Success strategy (ep00).** Grasp each bowl's outer rim at z≈79. Move it over the stack, explicitly offsetting the gripper ~6 cm from the bowl centre. Release 4-7 cm above the stack. Gemini also recounted and refetched a lost bowl.

**Failure patterns.**
- 2 x placement offset (ep06, ep07). Gemini aligned the rim-holding gripper, not the bowl centre. In ep06 it ignored the offset it had used for the grasp; in ep07 its estimate of the stack centre drifted. The bowl landed on the rim and upset the stack.
- 1 x rim-grasp slip during transport (ep01; the episode ended at T04).
- 1 x unexplained (ep03). The trajectory was identical to the success, yet the episode ended as a failure right after the final release.

**Discrete-judgment failures.** None (0/4). Gemini counted the stack correctly and noticed misnesting within one turn.

**Best Clef opportunity.** None. What mattered was the bowl-centre offset, the stack centre and rim height, which are distances Clef reads poorly.

**What depth code would fix instead.** Measure the stack centre and the held bowl's centre (not the gripper's) and command the residual before release. Check rim height for the grasp. After release, verify the top bowl's height is consistent with nesting.
