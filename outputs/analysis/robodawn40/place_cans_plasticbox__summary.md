# place_cans_plasticbox (1 success read, 5 failures)

**Instruction pattern:** "Grab/pick <can A> and <can B> (together), then place/drop them in the <plasticbox>". The cans start one on each side and the box sits in the centre.

**Success (ep02, 14 turns):** Each arm grasped its own can, including one that had been knocked over and was grasped lying down. The arms placed in turn: the first can was dropped from about 10 cm, that arm went home, and the second can was released *next to* the first.

**Failure patterns:**
- 3 placement_position_error:
  - ep01 and ep07 lowered the second can onto or right beside the upright first can. The box was shoved or tipped and both cans spilled; ep07 apparently blew up the physics.
  - ep09 released the second can outside the box after the planner cut its moves short, then later tilted the box on a re-placement.
- 1 approach_collision_knockover (ep04): a can was toppled and then lost, apparently rolling off the table.
- 1 hidden_or_misread_success_condition (ep00): both cans visibly in the box but done was rejected. The cause is unverified. One possibility is a per-side slot requirement, since the success run had the cans split left/right while ep00 had them front/back.
- Decision kinds: 4 geometric, 1 unclear.

**Discrete-judgment failures:** none were primary. Secondary ones:
- ep01: after the spill, the left arm chased distractor cans for 16 turns.
- ep09: the labels of the two cans were swapped repeatedly.
- ep04: Gemini treated a toppled can as upright for 2 turns.

**Best Clef opportunity:** ep04, a topple check comparing the can with its turn-1 image (same/different), rated possible. Depth could answer it too. The second is ep01, identity of candidate cans against turn-1 reference crops (unlikely).

**What depth geometry code would fix instead:**
- Measure where the first can sits in the box and target the free half.
- Cap the descent so the held can's bottom stays above the first can's top.
- Check that the gripper's xy is inside the box footprint before opening.
- Detect a toppled can from its height.
