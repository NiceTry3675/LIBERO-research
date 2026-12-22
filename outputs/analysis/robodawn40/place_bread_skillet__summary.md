# place_bread_skillet: summary (1 success, 5 failures read)

**Instruction pattern.** Put a named bread into a skillet. Some instructions say "hold the skillet in one arm" or "lifted skillet"; others say only "into the skillet". The checker evidently needs the skillet held and lifted with the bread in it in every case.

**Success strategy (ep00).** Bimanual: one arm grasps the handle, the other grasps the bread, and both lift. The skillet slipped once and was re-grasped. Success fired while the bread was still held over the lifted pan.

**Failure patterns.**
- 2 × drop/slip: ep06, where the skillet fell during a lift plus 90° yaw swing; ep03, where the bread dropped while the held skillet swung.
- 1 × handle grasp slip on lift (ep02).
- 1 × unexplained early stop (ep04).
- 1 × hidden success condition (ep08).

Four of the five failures ended within 7-9 turns at steps 25-31 of 500. The page gives no reason; an object leaving the table or the early-stop monitor are both possible. Yaw-swinging a skillet held by its handle tip appears in three episodes.

**Discrete-judgment failures.** One: ep08. After planner collisions, Gemini set the lifted skillet down (T11). It then put the bread in the table-top pan, called done, and fiddled the bread out of the pan.

**Best Clef opportunity.** None of note. The ep03 holding check ("is the bread still between the fingers?") was caught by Gemini one turn later and would not have changed the outcome. The ep08 fix is task knowledge in the prompt (keep the skillet lifted), not perception.

**What depth geometry code would fix instead.**
- Pick a handle grasp point nearer the pan's centre of mass, and avoid big yaw swings while holding.
- Check bread height against fingertip z to detect drops.
- Detect a skillet resting on the table when it should be lifted.
