# place_phone_stand (1 success read, 6 failures)

**Instruction pattern:** "Set the <phone description> on the <stand description>". One arm picks a flat phone, turns it upright and releases it onto a stand about 30 cm forward.

**Success (ep00, 7 turns):** The arm matched yaw, grasped at the phone centre (opening 0.79), lifted and rolled about +63 deg to upright. It released about 4.5 cm in front of the stand centre with a short drop.

**Failure patterns:**
- 5 placement_position_error (ep01, ep05, ep06, ep07, ep08). The release point was wrong relative to the stand: ep06 released over the stand centre, and the others slipped off the lip. The phone ended flat on the table near or behind the stand. Re-grasping it there failed every time: the closes were empty, and near y≈20 the planner could not reach.
- 1 grasp_point_or_pose_error (ep09): 14 empty closes, too high and with yaw re-chosen about 20 times.
- All 6 were geometric. There were 47 empty closes in total.

**Discrete-judgment failures:** none were primary.
- ep08 kept switching the target stand between the real stand and a brown distractor at x≈+27 (8 switches). At T30 this made it home the left arm and change arms. It was secondary, because the phone had already been dropped.
- ep05 briefly claimed the phone "is standing" in the stand.
- ep07 claimed after the drop that the phone had never been grasped.

**Best Clef opportunity:** ep08 target identity, choosing among candidate boxes ("which object is the angled brown phonestand"). Its flip_likelihood is unlikely.

**What depth geometry code would fix instead:**
- A stand-relative release point: stand front edge plus a fixed offset, and the release height.
- Re-grasping the flat phone: its centre, its long-axis yaw, and the true fingertip height above the table.

These cover essentially all 6 failures.
