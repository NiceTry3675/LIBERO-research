# stack_blocks_two (1 success, 1 failure)

**Instruction:** move the red block to the center, then put the green block on top. The order is explicit.

**Success (ep00, 19 turns):**
1. The right arm places red at about (0,-13) and homes.
2. The left arm grasps green after two y-offset empty closes and a yaw match.
3. It carries green above red, aligns in 1-2 cm steps and releases about 2 cm above red.

Order and arm-by-side were trivial for Gemini.

**Failures:**
- Stack fell off after release: 1 (ep09, low confidence).
  - Green was held directly over red (T11 frame) and released about 2 cm above, twice.
  - Both times it ended 11-13 cm in front of red.
  - The first release followed a +30° yaw while holding.
  - Gemini then claimed it had "missed" green and repeated the identical release.
  - The physical cause (tumble, finger drag or yaw mismatch) is not visible.

**Discrete-judgment failures:** none. Order, object and holding state were correct. The post-hoc "missed green" claim changed no action.

**Best Clef opportunity:** none. A post-release "is green on red?" check would repeat what Gemini saw the next turn. Pre-release alignment is fine geometry, where Clef is weak.

**Depth code instead:**
- Measure red's top height and green's relative yaw before release, so the release is near contact with matched yaw.
- Measure green's height after release, to diagnose the fall rather than repeat it.
