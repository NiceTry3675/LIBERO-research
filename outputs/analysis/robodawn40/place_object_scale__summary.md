# place_object_scale summary (1 success, 5 failures)

**Instruction pattern.** Pick one named object (a bell or a stapler) from clutter onto an electronic scale.

**Success strategy (ep00).** A top-down grasp, carry at z≈90, release a few cm above the platform centre. It was messy: the scale estimate drifted ~14 cm, the first release missed, and a green bottle was grabbed twice by mistake.

**Failure patterns.**
- 3 x placement off the platform (ep01, ep03, ep06). The descent stalled 2-4 cm short and Gemini released anyway onto the edge or bezel. The object slid or was knocked off.
- 1 x wrong object (ep02). The real bell was placed but did not register and was dragged off. Gemini then chased distractors for 30 turns.
- 1 x grasp pose (ep09): 11 empty closes from noisy x/y, and the bell rolled away.

**Discrete-judgment failures.** Only 1/5 is primary (ep02, object identity). But identity flip-flops cost 8-30 turns in 4/5 failures, each after Gemini had named the right object.

**Best Clef opportunity.** When Gemini retargets, run a same/different check of the new candidate crop against a reference crop of the target from T01. Also check the wrist view after each close ("what is between the fingers?"). Rated possible (ep01, ep02, ep03, ep06).

**What depth code would fix instead.** Set release height from the platform top, verify the centroid is on the platform after release, give object centroids for grasping (ep09), and track a knocked object.
