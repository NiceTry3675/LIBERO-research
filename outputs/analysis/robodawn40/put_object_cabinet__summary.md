# put_object_cabinet (1 success read, 4 failures)

**Instruction pattern:** "Open/pull out the <cabinet>'s drawer and set the <object> inside (with the other arm)". This is bimanual: one arm grasps the object, the other pitches -90, grasps the bottom-drawer handle at z≈88 and pulls about 10-14 cm toward -y.

**Success (ep01, 10 turns):** The object arm grasped and lifted first. The other arm opened the drawer and then released the handle and moved aside. The object was dropped from about 2 cm above the cavity.

**Failure patterns (4 failures, each a different cause):**
- ep00, grasp_point_or_pose_error: 3 empty closes on a soap bar whose estimated position jittered 4-7 cm each turn. The episode ended at T11.
- ep04, state_tracking_error/holding_state: the box spanned the full finger width (close stopped at 1.00). After the open+lift+retract batch at T17 the drawer was empty. Gemini then flip-flopped on whether it held anything and grasped an amber soap by mistake.
- ep06, hidden_or_misread_success_condition: Gemini first dropped the correct stapler for a beige cube (T3→T4). It later did place the stapler in the drawer, but the checker never fired. Gemini then misread "other arm" and the drawer-open conditions.
- ep07, drop_or_slip_during_transport: the braided bread slipped 3 times at near-full finger openings.
- Decision kinds: 1 geometric, 1 discrete, 1 unclear, 1 execution_physics.

**Discrete-judgment failures:**
- ep04: holding state, primary.
- ep06: object identity (stapler vs cube), secondary, and Gemini had it right at T3.
- ep07: Gemini reported "held" one turn after a drop.

**Best Clef opportunity:** ep04 release verification (possible). After an open+lift, compare with the post-placement image whether the box is still in the drawer or moved with the gripper, before any further arm motion.

**What depth geometry code would fix instead:**
- A stable object centre and size, which ends the localization jitter in ep00.
- Measuring object width against the max gripper opening to choose the grasp axis (ep04, ep07).
- Object xy against the drawer-cavity centre at release (ep06).
