# hanging_mug: summary (1 success, 9 failures)

**Instruction pattern.** Pick a mug (named by colour, material or size), spin it, set it down in the middle, and hang it on a rack ("medium-sized", "slanted rods", "flat back").

**Success (ep00).** The left arm grasps the rim, spins the mug and sets it down. The right arm grasps the rim, points forward, applies the demo tilt (roll +9, pitch +55, yaw +26) and releases about 6 cm in front of the post.

**Failures (9):**
- Placement: 4 (ep01, 02, 04, 07). Released after claiming the handle was "looped around the peg", and the mug fell. These were near misses from replayed demo deltas.
- Grasp point: 2 (ep05, 09).
- Knockover: 1 (ep08).
- Hook-state misjudgment: 1 (ep03).
- Handle facing: 1 (ep06).

21 empty closes in total; fallen mugs often rolled out of reach.

**Discrete failures (2):**
- ep03: Gemini claimed the handle was hooked while its own coordinates put the peg 12 cm away.
- ep06: the handle faced away. Gemini's fix was a mid-air 170° pitch flip, and the mug slipped.

Object-identity drift (ep01, 04, 05, 09) cost only a few turns.

**Best Clef opportunity: weak.** Veto the release with "is the handle on the rod?". Only ep03 is a gross miss, so a flip is unlikely.

**Depth code would fix more:**
- the rim position before closing
- persistent mug tracking
- the peg pose, to re-offset the demo deltas (ep02 noticed the offset but did not apply it)
- the gripper-to-peg distance before release
- reach checks
