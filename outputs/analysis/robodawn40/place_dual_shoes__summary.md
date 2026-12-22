# place_dual_shoes summary (1 success, 7 failures)

**Instruction pattern.** Put both shoes of a pair into a shoe box, tips pointing left (-x).

**Success strategy (ep03).** Each arm grasped its shoe from above. The left shoe went in with yaw +50, the right shoe with yaw **+90**. A rejected `done` led to straightening the ~10 deg-off top shoe, which registered success.

**Failure patterns.**
- 4 x facing error (ep00, ep01, ep08, ep09). The second shoe was released tip-right. In-box 180 deg regrasps then failed on reach limits and slips.
- 3 x approach knockover (ep02, ep04, ep07). The knocked shoe ended at the back of the table. In ep04 an hourglass was grasped instead of the shoe; ep02 and ep04 sent repeated false `done`s; ep07 had 12 empty closes.

**Discrete-judgment failures: 4/7, all facing.** The right arm turned yaw -90 instead of +90 and asserted "tip left" without checking. In ep09 Gemini rotated -180 and then +180 (dropping its own correct call), and its later per-shoe facing reports flip-flopped.

**Best Clef opportunity.** After each yaw rotation while holding, and before release, ask: "toe points left/right/toward/away?" If the answer is not left, rotate 180 in the air. Rated likely for ep01, ep08 and ep09, possible for ep00.

**What depth code would fix instead.** Shoe long axis and collar end (a partial facing cue), locating a displaced shoe (ep02, ep04), and descent clearance (the knockovers).
