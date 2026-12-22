# place_bread_basket: summary (1 success, 5 failures read)

**Instruction pattern.** Put one or two breads, named by appearance ("golden crust", "soft surface", "medium-sized loaf"), into a basket. Scenes have many distractors and several bread-like items.

**Success strategy (ep01).** Both arms descend top-down. After each empty close Gemini re-localises the bread rather than re-closing in place, and it releases only when directly above the basket.

**Failure patterns.**
- 2 × wrong_object_or_order (ep04, ep05)
- 1 × approach_collision_knockover (ep00)
- 1 × grasp_point_or_pose_error with a slip (ep03)
- 1 × unexplained early termination after all three candidates were placed (ep08)

In three episodes, once the second bread was gone or not found, Gemini spent 20-35 turns on searches, false `done` calls (2-5 per episode) and waits.

**Discrete-judgment failures.** Both are object_identity, with heavy flip-flopping:
- ep05: Gemini correctly located the displaced second toast on T10, then retargeted on T11 to an object behind the noodle cup. The arm sweep toward that object lost the toast. It then alternated about 10 times between that object and a speaker it had itself called "not bread".
- ep04: the target moved through at least eight candidates (pot, white dish, basket).

**Best Clef opportunity.** ep05 T10→T11: "Which marked candidate is the second bread?" Use depth-segmented boxes plus the T01 reference crop, triggered when the target estimate jumps by more than 10 cm, then lock the target. Rated possible. ep04 is the same question, with lower confidence about which item was the real target.

**What depth code would fix instead.**
- Detect that a target blob vanished or jumped after an approach (ep00, ep03, ep05 T09).
- Give accurate grasp centres to cut the empty closes (7 in ep08).
- Flag the reach limit at y > 15 before Gemini loops there (ep04, ep05).
