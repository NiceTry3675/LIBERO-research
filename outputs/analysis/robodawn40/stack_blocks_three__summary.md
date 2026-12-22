# stack_blocks_three (1 success, 4 failures)

**Instruction pattern.** "Stack red, green, blue bottom to top at the table centre", in several phrasings. Three cubes plus clutter.

**Success (ep00).** Red was placed at a self-chosen centre (0,-13). Green and blue were each released 3-5 cm above the stack. The order was never in doubt. Turns were lost to block x estimates jumping ~10 cm between turns (3 empty closes).

**Failure patterns.**
- grasp_point_or_pose_error ×2 (ep01, ep09): 5-8 empty closes on the first block, with x estimates oscillating ~10 cm and down45 descents truncated by the planner. ep09 ran out of turns holding blue.
- placement_position_error ×1 (ep02): Gemini saw red settle at (0,-17) but kept releasing green over (0,-13); green fell off three times.
- approach_collision_knockover ×1 (ep03): a low descent shot blue to the back table edge, beyond reach, followed by 11 empty closes.

**Discrete-judgment failures.** None. Order, identity and done were always right.

**Best Clef opportunity.** None. Every decisive error was metric (block centre, release point, clearance).

**Depth code instead.** Nearly everything:
- a stable 0.2 cm block centre in place of the oscillating estimates
- the actual base-block centre for releases (ep02)
- block height and clearance for descents (ep03)
