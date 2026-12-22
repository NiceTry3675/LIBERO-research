# handover_mic: summary (1 success, 3 failures read)

**Instruction pattern.** "Grab/hold the <described> microphone and hand it over / pass it to the other arm". There is one mic, plus mic-like or upright distractors.

**Success strategy (ep01).** The right arm grasps top-down and lifts the mic, then uses point forward plus yaw +45 to reach the handover pose (2,-6,~103). The left arm approaches diagonally at yaw -45, closes on the stem, and the right arm opens. Success fired only once the receiving arm held the mic at height with the right arm moved well away. ep01 itself lost about 30 turns: on T12 Gemini decided the held mic was "standing upright on the table" and opened the left gripper; on T16 it admitted that opening had dropped the mic.

**Failure patterns.**
- 2 × state_tracking_error / holding_state (ep03, ep07). Gemini decided the mic held in mid-air was lying on the table, opened the holding gripper, and the episode ended within one turn.
- 1 × grasp_point_or_pose_error (ep00): five empty mid-air closes with the left gripper 5-12 cm too high or jammed against the right hand.

**Discrete-judgment failures.** Two, both holding_state. Including ep01's T12, the same misread occurs in 3 of 4 episodes. In each, Gemini's previous turn, backed by gripper feedback ("something is between them"), had it right.

**Best Clef opportunity.** A holding check before any `gripper open` on an arm last reported as holding. Compare the fingertip crop now against the crop just after the grasp (same/different), or ask "held by left/right/on table". Rated likely for ep03 and possible for ep07; it would also have saved about 30 turns in ep01.

**What code would fix instead.** Proprioception alone can veto these opens: gripper opening > 0 after a close means something is held. Depth can confirm the mic is at hand height, not table height. The ep00 mid-air alignment (fingertip vs handle offset) is a depth/geometry problem, not a Clef one.
