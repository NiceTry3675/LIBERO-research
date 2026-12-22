# place_can_basket (1 success, 4 failures)

**Instruction:** put the <can> in the <basket>; the other arm lifts the basket. Cluttered scenes; the arm is sometimes named.

**Success (ep00, 12 turns):**
1. Left arm points straight down over the can and closes at z≈80 (0.56).
2. Lifts 15 cm, routes y-first around the reach limit, and releases low over the basket.
3. Rotates yaw 90, closes on the near basket wall and lifts.

What mattered: a top-down approach and a low release.

**Failures:**
- Approach knockover: 2.
  - ep03: the down45 descent tipped the can; 40 turns went to a lying can at the reach limit.
  - ep06: the point-down descent hit a light can, which rolled to the front edge; the episode ended at T05.
- Slip during transport after a weak down45 grasp (0.38): 1 (ep01). The re-grasp took 35 turns.
- Early end right after a high release over the rim, reason not shown: 1 (ep04, low confidence).

**Discrete-judgment failures:** none were decisive.
- ep03 made two detours to other objects called "the actual can".
- ep01 and ep03 swung the can estimate by 5-10 cm every turn.

These are localisation problems, not option choices.

**Best Clef opportunity:** none. A topple check would only repeat what Gemini reported the next turn.

**Depth code instead:**
- Track can centre and tilt.
- Check descent clearance.
- Set release height.
- Give yaw for lying cans from the measured axis.
