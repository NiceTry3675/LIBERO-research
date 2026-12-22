# move_playingcard_away: summary (1 success, 1 failure)

**Instruction pattern.** Grab the playing-card box (described as "black box with smooth surface" or "small box for playingcards") and move it off the table or relocate it, usually with the right arm. The checker appears to need the box well off to the side; in ep00 it was released at x≈35.

**Success strategy (ep00, 6 turns).** The right arm pointed down, descended once to z≈77.5 and closed at opening 0.67. It lifted to z≈98 and carried the box +30 cm in x. At T06 Gemini misread the scene: it believed the gripper was empty and opened it. Because the box was already far to the right, that release still counted. The clean first grasp is what made it work.

**Failure patterns (1).**
- ep04 (grasp_point_or_pose_error): 8 empty closes on the flat, angled box near the forward reach limit. The box-centre estimate wandered about 13 cm in y and the box was nudged. Point-down vs down45 switching and planner-truncated descents added to it.

**Discrete-judgment failures.** None decisive. Two brief identity jumps to another box at (+25,+20) each cost 2 turns. In ep00 the holding-state misread was harmless.

**Best Clef opportunity.** None. The failure is cm-level localisation and grasp-yaw alignment, where Clef is weak.

**What depth geometry code would fix instead.**
- Track the box's centre and long-axis yaw from depth, which removes the estimate drift.
- Give the approach a grasp height and yaw across the narrow side.
- Check reach before choosing point-down vs down45.
