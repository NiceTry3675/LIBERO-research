# blocks_ranking_rgb (1 success read, 2 failures)

**Instruction pattern:** "Arrange red, green, blue blocks from left to right in a row" (or "place red on the left, then green to its right, then blue"). Three cubes are scattered, some at y>0, where the arms need point down45.

**Success (ep00, 16 turns):** Gemini chose a row at y≈-14 with about 8.5 cm spacing (red -8.5, green 0, blue +8.5). Each block went with the nearer arm, and each arm went home after placing. The order and x slots were never in doubt.

**Failure patterns:**
- 1 reachability_or_planner_loop (ep08). Red and blue were placed by T14. The green block at y≈+3 then took 28 turns because of a cycle: reach the block, call it "occluded", home the arm to look, re-approach (6 times). It was grasped only at T44.
- 1 grasp_point_or_pose_error (ep09). Point-down45 closes landed too high (4 empty closes). There were the same home-and-look retreats, plus a 2-turn detour to a blue cup.
- Both failures were geometric and both ran out of turns. Order, colour and left-right were always right.

**Discrete-judgment failures:** none. The ranking judgment itself (colour, order, x slot) was correct in all 3 episodes. The only identity slip was ep09's blue cup, which Gemini fixed the next turn.

**Best Clef opportunity:** none. The decisive steps were fine alignment and grasp height near the reach limit, where Clef is weak.

**What depth geometry code would fix instead:**
- A stable block centre, which removes the ±3-6 cm estimate swings.
- Telling Gemini the block's position while the arm occludes it, which removes the "home to look" loop that burned about 15 turns per episode.
- A grasp-height and orientation rule for point-down45 at y>0.
