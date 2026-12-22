# scan_object (1 success, 4 failures read)

**Instruction pattern.** Hold a named box/cube in one arm and a scanner in the other, then scan.

**Success strategy (ep00).** Top-down grasps; Gemini swapped arms when the cube turned out to be on the left. Once both were lifted, it moved the cube into the scanner snout's line of sight rather than rotating the scanner.

**Failure patterns (4).**
- Scanner aim/facing: 2 (ep06, ep09). Both objects were held side by side for 6 and 11 turns, but the scanner head never pointed at the box. Gemini either claimed it was aimed or alternated pitch/yaw/roll; the large wrist rotations then dropped an object.
- Grasp squeeze-out: 1 (ep01). Three empty closes pushed the box off the front edge.
- Approach knockover: 1 (ep07). The first descent seemingly pushed an edge box off the table (low confidence).

**Discrete-judgment failures.** 2 of 4, both about which way the scanner head faces. ep09 also believed the scanner was held for about 9 turns after it had dropped.

**Best Clef opportunity.** After each scanner-arm motion, ask where the scanner head points (at box / up / down / away). Steer Gemini to move the box into the beam, and add a same/different holding check against the post-grasp wrist view. Rated *possible* for ep06 and ep09.

**What depth code would fix instead.** Box height, centre and edge distance for grasp height and clearance; the held scanner's axis and offset from the box.
