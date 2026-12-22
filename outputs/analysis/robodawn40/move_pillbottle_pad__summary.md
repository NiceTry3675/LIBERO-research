# move_pillbottle_pad (1 success, 7 failures)

**Instruction pattern.** "Pick/move the <colour/texture> bottle onto the pad", sometimes naming the arm. There is one small, tall, light bottle, a blue pad and clutter.

**Success (ep00).** Pointed down, centred over the upright bottle, descended in 4-5 cm steps, closed once high on the body (z~83), and placed it upright on the pad. What mattered: exact centring and never sweeping at bottle-top height.

**Failure patterns.**
- approach_collision_knockover ×6 (ep01, 02, 03, 06, 07, 08)
- grasp_point_or_pose_error ×1 (ep09: 10 empty closes, then a knockover)

Every failure ended with the bottle lying down. Gemini then grasped and released it lying on the pad again and again (up to 6 cycles). The checker apparently needs it upright (hidden condition). Gemini said so itself, yet kept releasing it lying (dropped_own_judgment ×4), and the planner rejected its pitch/roll attempts. Bottle and pad positions drifted turn to turn (flip-flop ×4), and it "waited for the checker" with the bottle lying ×3.

**Discrete-judgment failures.** 1 (ep01): an upright bottle was read as "lying", leading to a low side descent that knocked it over.

**Best Clef opportunity.** Weak: "upright or lying?" before a descent (ep01, possible). Depth answers the same from height.

**Depth code instead.** Bottle top height for safe travel and grasp z (ep02/06/07/08). Stable bottle and pad centres (ep07/09). An upright check from height.
