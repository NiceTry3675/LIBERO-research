# place_shoe: summary (1 success, 4 failures read)

**Instruction pattern.** "Grab the <described> shoe and place it on the mat", sometimes naming the arm. Exactly one shoe is present, among distractors, some of them shoe-like (pink container, black elongated tool).

**Success strategy (ep00).** Collar grasp, then transport to the mat. The first release left the toe overhanging; Gemini re-grasped and centred the shoe body. At success the shoe lay **along y with the toe toward the robot**, perpendicular to the mat's long side, which the success episode's own final frame shows.

**Failure patterns.**
- 4 × final_orientation_or_facing_error (ep05, ep06, ep07, ep08).

In every failure the shoe reached the mat by T06-T07, but Gemini rotated it to lie "horizontally along the mat's long axis (x)". When success did not fire it blamed centring or an imagined lift-height rule (z >= 95). In ep06 it twice rotated an along-y shoe back to horizontal. Then:
- ep07 and ep08 changed the target to a non-shoe distractor, 6-10 identity flip-flops each. ep08 T29 says "the white shoe is the only shoe" and retargets the pink object on T30.
- About 35 turns per episode went on re-placements and identity hunts.

**Discrete-judgment failures.** 4/4 are facing_orientation_semantic. The required pose is hidden: the instruction never states it. ep07 and ep08 add object_identity flip-flops as a secondary cause.

**Best Clef opportunity.** After a release without success, ask Clef for a same/different comparison of the mat crop against a goal crop from a success or demo final frame: same / rotated 90° / toe reversed. Rated possible in all four. It would also stop the identity hunts, because the failure is attributed to pose rather than object.

**What depth geometry code would fix instead.** It can measure the shoe's long-axis angle and centre on the mat (90° vs 0°, and centring within the ±2 cm y tolerance). It cannot tell which end is the toe. A prompt note stating the goal pose may fix most of this without Clef.
