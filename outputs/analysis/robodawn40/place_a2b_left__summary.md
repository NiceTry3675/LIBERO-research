# place_a2b_left (1 success read, 1 failure)

**Instruction pattern:** "Place/set <object A> to the left of / on the left side of <object B> (using the left arm)". This is a single pick-and-place relative to a reference object.

**Success (ep00, 30 turns):**
- The phone grasp took 24 turns. Gemini kept confusing the long and short axes when setting yaw, and there were 4 empty closes.
- It placed the phone about 11 cm left of the stapler with a y offset of about 3.5 cm, and no success fired.
- Gemini judged that the phone had to line up with the stapler's y. The checker fired during its re-grasp descent, which suggests a tight hidden y or distance tolerance.

**Failure patterns (1 failure, ep08):**
- placement_position_error, geometric. The bread was set down left of the phone 4 times, 6-13 cm away, and none counted.
- Gemini's phone-centre estimate drifted by ±4 cm in y between turns, so each re-placement chased a different target.
- Also an early slip during transport and 2 empty closes.

**Discrete-judgment failures:** none. Left vs right was always right. The episode was lost on the metric tolerance.

**Best Clef opportunity:** none. "Is A directly left of B within the checker's tolerance" is a distance reading, which is Clef's weak spot.

**What depth geometry code would fix instead:** measure both object centres (to about 0.2 cm) and compute the release point as B's centre minus about 10 cm in x with matching y. That would likely have turned ep08 into a success and saved most of ep00's re-placement turns.
