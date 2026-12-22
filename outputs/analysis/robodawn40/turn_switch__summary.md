# turn_switch: 1 success, 4 failures

**Instruction pattern.** Press a described switch (an upright light-switch plate, often yawed 25–40 deg) with a named arm. No grasp is needed.

**Success (ep02, right arm, switch at x≈21, y≈14).** The gripper closed into a poker, advanced at z=94 to y≈4.5, lowered to z≈80 and pushed forward 5 cm into the plate. The switch toggled on contact in turn 2.

**Failure patterns.**
- Could not get the fingertip down to rocker height in front of the switch: 3 (ep00/05/09).
  - Descents stall at z≈84–89 with "could not reach", or land on the switch top.
  - Gemini cycles orientations and homes the arm 5–10 times.
  - The approach that worked in ep02 stalls here: likely an IK limit for close, low targets.
- Reached the plate, but every push stalled on the bezel, frame or screws: 1 (ep01). Its target alternated between the upper and lower rocker and a "gray base button".

**Discrete failures.** None decisive.
- ep00: three times called the real switch a "white box" and chased a blue soap (identity; dropped its own judgment).
- ep01: part-choice flips (which half of the rocker).
- ep09: a one-turn identity slip.

**Best Clef opportunity.** A weak one: lock the target identity among detected candidates (ep00, unlikely to flip).

**Depth code instead.**
- Plate position, yaw normal and rocker height.
- A reachable pre-push pose about 4 cm out along the normal, then a push along it.
- An IK pre-check.
