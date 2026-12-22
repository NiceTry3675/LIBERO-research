# dump_bin_bigbin: 1 success, 4 failures

**Instruction pattern.** Pick up the small table bin and pour its balls into the big bag, which sits off-table on the left (x≈-40). The bin starts left or right of centre.

**Success (ep00, bin at x≈-22).** The left arm pointed down, yawed to straddle the near wall and pinched the rim (0.19). It carried the bin over the bag and tilted it in 20–25 deg roll/pitch steps until the balls fell. The rim grasp leaves the wrist free to invert.

**Failure patterns.**
- Pour inversion blocked by planner/joint limits: 3 (ep02/04/06). Rolls were refused, or overshot and swung the arm 10–26 cm. ep02 and ep04 ended early.
- Approach knockover: 1 (ep03). The left arm descended onto a right-side bin's rim at its reach limit.

When the bin is on the right (ep03, ep06), Gemini first picks the left arm, which cannot reach x>+10. The empty close knocks the bin. ep06 recovered with a right-arm grasp plus a table hand-over, but the resulting body grasp could not invert.

**Discrete failures.** None were decisive. Arm choice is a secondary discrete error that code answers from the bin's x. Gemini always knew balls remained, so it never claimed done.

**Best Clef opportunity.** None. The blockers are wrist kinematics and reach.

**Depth code instead.**
- Arm choice by bin x (right arm plus hand-over when x>+8).
- Rim grasp point.
- A scripted, reachable pour pose and inversion sequence in place of ad-hoc roll and pitch.
