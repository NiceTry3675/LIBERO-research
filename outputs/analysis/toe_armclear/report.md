# Shoe toe with the arm clear (toe_armclear)

Pre-registered reading (fixed 2026-10-13, before any answer): primary = Clef 4-way accuracy, TOP+AGENT (TOP beside it), on kept arm-clear items with margin >= 10 deg, event-weighted (1 / kept items of the (episode, shoe)), pre and post pooled. **reads the toe when visible** if >= 0.85, **does not** if <= 0.70, else **partial**. Also per pre/post and per task, with 95% intervals by resampling (episode, shoe) units.

Crops are placed from run-time information only: the shoe's depth blob (robot-masked noise-free height map) gives the centre and size. Which blob is the shoe was chosen with the true shoe position, standing in for the planner's choice of target object; nothing else of the true pose places a crop.

Item rule beyond the fixed design: a run-time robot-cover rule (at most 2% of the shoe blob's points on robot pixels in the top and the agent camera, no robot-only height-map cell within 2 cm of the blob) was added after the first QA sheets and before any answer, because the fingertip rule let the forearm lie over the toe of one kept item. Removed captures: [('eval_baseline/place_dual_shoes/2|c006|right_shoe', 'pre', {'robot_gap': 8.0, 'top': 0.0, 'agent': 0.4401}), ('eval_baseline/place_dual_shoes/3|c002|right_shoe', 'pre', {'robot_gap': 9.4, 'top': 0.0, 'agent': 0.2901}), ('eval_baseline/place_dual_shoes/3|c008|left_shoe', 'pre', {'robot_gap': 4.3, 'top': 0.0093, 'agent': 0.62}), ('eval_baseline/place_dual_shoes/3|c009|left_shoe', 'pre', {'robot_gap': 4.6, 'top': 0.0139, 'agent': 0.4485}), ('eval_baseline/place_dual_shoes/3|c010|left_shoe', 'pre', {'robot_gap': 3.8, 'top': 0.055, 'agent': 0.9424}), ('eval_baseline/place_dual_shoes/3|c015|left_shoe', 'pre', {'robot_gap': 8.7, 'top': 0.0, 'agent': 0.0864}), ('eval_baseline/place_dual_shoes/3|c018|left_shoe', 'pre', {'robot_gap': 9.2, 'top': 0.0, 'agent': 0.1686}), ('eval_baseline/place_shoe/2|c011|shoe', 'post', {'robot_gap': 0.5, 'top': 0.002, 'agent': 0.0}), ('eval_baseline/place_shoe/2|c012|shoe', 'post', {'robot_gap': 0.5, 'top': 0.0288, 'agent': 0.0165}), ('eval_baseline/place_shoe/2|c019|shoe', 'post', {'robot_gap': 0.5, 'top': 0.0372, 'agent': 0.0411}), ('eval_baseline/place_shoe/2|c030|shoe', 'post', {'robot_gap': 0.5, 'top': 0.006, 'agent': 0.0}), ('eval_baseline/place_shoe/4|c034|shoe', 'post', {'robot_gap': 0.5, 'top': 0.0, 'agent': 0.7112}), ('eval_baseline/place_shoe/9|c004|shoe', 'pre', {'robot_gap': 0.5, 'top': 0.0045, 'agent': 0.009}), ('eval_baseline/place_shoe/9|c007|shoe', 'pre', {'robot_gap': 0.5, 'top': 0.5184, 'agent': 0.0057})].

Other notes on the design as run:
- Replay validity is toe_code.py's rule, turn <= the divergence turn (the start of the divergence turn comes before its first differing outcome); kept items at the divergence turn itself: 0.
- One more item condition, the shoe on the table (centre >= table - 5 cm): it removed 1 shoe-capture(s).
- Crop QA (segmentation, analysis only, never a filter): kept crops with less than all of the shoe's pixels inside or the shoe within 5 crop px of the edge: [('eval_baseline/place_shoe/1|c000|shoe', 'top', 0.9991, 0.0)].
- Clef gets the 320 px crops as JPEG quality 90 (the release gate's transport); Gemini gets the PNG.

## Items

- candidate captures 68, kept items 33 (28 (episode, shoe) units, 19 episodes); clear margin 23 items.
- kept by task/phase: place_shoe pre 9 (clear 7), place_shoe post 3 (clear 2), place_dual_shoes pre 20 (clear 13), place_dual_shoes post 1 (clear 1)
- kept truth buckets {'right': 6, 'up': 7, 'left': 14, 'down': 6}; skipped shoe-captures {'arm within 12 cm': 117, 'held': 64, 'after the divergence turn': 576, 'robot over the shoe in a crop (run-time cover rule)': 14, 'not upright': 19, 'off the table': 1}
- Clef answers 66 (cap 66); Gemini answers 23 (errors 0).

## Reading

- primary, Clef TOP+AGENT, clear margin, pooled: 0.898 [0.74, 1.00] (n=23, units=21)
- Clef TOP, same items: 0.932 [0.81, 1.00] (n=23, units=21) (by the same thresholds: reads)
- reading: **reads the toe when visible**

## 4-way accuracy (event-weighted; [95% interval over (episode, shoe) units])

| condition | clear, pooled | clear, pre | clear, post | clear, place_shoe | clear, place_dual_shoes | all margins, pooled | all margins, pre | all margins, post |
|---|---|---|---|---|---|---|---|---|
| Clef TOP+AGENT | 0.898 [0.74, 1.00] (n=23, units=21) | 0.892 [0.73, 1.00] (n=20, units=20) | 1.000 [1.00, 1.00] (n=3, units=2) | 0.860 [0.58, 1.00] (n=9, units=8) | 0.920 [0.75, 1.00] (n=14, units=13) | 0.863 [0.72, 0.97] (n=33, units=28) | 0.873 [0.73, 0.99] (n=29, units=28) | 0.700 [0.00, 1.00] (n=4, units=3) |
| Clef TOP | 0.932 [0.81, 1.00] (n=23, units=21) | 0.946 [0.83, 1.00] (n=20, units=20) | 0.714 [0.50, 1.00] (n=3, units=2) | 0.953 [0.85, 1.00] (n=9, units=8) | 0.920 [0.75, 1.00] (n=14, units=13) | 0.887 [0.77, 0.98] (n=33, units=28) | 0.911 [0.80, 1.00] (n=29, units=28) | 0.500 [0.00, 1.00] (n=4, units=3) |
| depth H (noise-free) | 0.975 [0.92, 1.00] (n=23, units=21) | 1.000 [1.00, 1.00] (n=20, units=20) | 0.571 [0.00, 1.00] (n=3, units=2) | 1.000 [1.00, 1.00] (n=9, units=8) | 0.960 [0.88, 1.00] (n=14, units=13) | 0.964 [0.91, 1.00] (n=33, units=28) | 0.981 [0.94, 1.00] (n=29, units=28) | 0.700 [0.00, 1.00] (n=4, units=3) |
| depth W | 0.076 [0.00, 0.19] (n=23, units=21) | 0.054 [0.00, 0.16] (n=20, units=20) | 0.429 [0.00, 1.00] (n=3, units=2) | 0.140 [0.00, 0.42] (n=9, units=8) | 0.040 [0.00, 0.12] (n=14, units=13) | 0.054 [0.00, 0.14] (n=33, units=28) | 0.038 [0.00, 0.12] (n=29, units=28) | 0.300 [0.00, 1.00] (n=4, units=3) |
| depth M | 0.975 [0.92, 1.00] (n=23, units=21) | 1.000 [1.00, 1.00] (n=20, units=20) | 0.571 [0.00, 1.00] (n=3, units=2) | 1.000 [1.00, 1.00] (n=9, units=8) | 0.960 [0.88, 1.00] (n=14, units=13) | 0.964 [0.91, 1.00] (n=33, units=28) | 0.981 [0.94, 1.00] (n=29, units=28) | 0.700 [0.00, 1.00] (n=4, units=3) |
| depth H, noise 0.5 cm (mean of 3) | 0.975 [0.92, 1.00] (n=23, units=21) | 1.000 [1.00, 1.00] (n=20, units=20) | 0.571 [0.00, 1.00] (n=3, units=2) | 1.000 [1.00, 1.00] (n=9, units=8) | 0.960 [0.88, 1.00] (n=14, units=13) | 0.964 [0.91, 1.00] (n=33, units=28) | 0.981 [0.94, 1.00] (n=29, units=28) | 0.700 [0.00, 1.00] (n=4, units=3) |
| depth H, noise 1.0 cm (mean of 3) | 0.975 [0.92, 1.00] (n=23, units=21) | 1.000 [1.00, 1.00] (n=20, units=20) | 0.571 [0.00, 1.00] (n=3, units=2) | 1.000 [1.00, 1.00] (n=9, units=8) | 0.960 [0.88, 1.00] (n=14, units=13) | 0.964 [0.91, 1.00] (n=33, units=28) | 0.981 [0.94, 1.00] (n=29, units=28) | 0.700 [0.00, 1.00] (n=4, units=3) |
| majority bucket (left, in sample) | 0.432 [0.20, 0.64] (n=23, units=21) | 0.459 [0.24, 0.67] (n=20, units=20) | 0.000 [0.00, 0.00] (n=3, units=2) | 0.488 [0.14, 0.86] (n=9, units=8) | 0.400 [0.15, 0.69] (n=14, units=13) | 0.440 [0.25, 0.62] (n=33, units=28) | 0.449 [0.26, 0.64] (n=29, units=28) | 0.300 [0.00, 1.00] (n=4, units=3) |
| per-task majority (in sample) | 0.432 [0.20, 0.64] (n=23, units=21) | 0.459 [0.24, 0.67] (n=20, units=20) | 0.000 [0.00, 0.00] (n=3, units=2) | 0.488 [0.14, 0.86] (n=9, units=8) | 0.400 [0.15, 0.69] (n=14, units=13) | 0.440 [0.25, 0.62] (n=33, units=28) | 0.449 [0.26, 0.64] (n=29, units=28) | 0.300 [0.00, 1.00] (n=4, units=3) |

Depth rules by sign along the blob's axis (toe_code.py's metric), clear items: H 0.975, W 0.076, M 0.975; H with noise 0.5 cm 0.975, 1.0 cm 0.975

- Clef TOP confusion (truth, answer), clear items: {('down', 'down'): 5, ('left', 'left'): 9, ('right', 'down'): 1, ('right', 'left'): 1, ('right', 'right'): 4, ('up', 'up'): 3}; 180-degree flips 1/23
- Clef TOP+AGENT confusion (truth, answer), clear items: {('down', 'down'): 5, ('left', 'left'): 7, ('left', 'up'): 2, ('right', 'right'): 6, ('up', 'up'): 3}; 180-degree flips 0/23

## Gemini 3.8 Flash on the TOP crop (its items only)

- 23 items (pre 20, post 3); no parsable word 0
- Gemini 1.000 [1.00, 1.00] (n=23, units=21); Clef TOP on the same items 0.932 [0.81, 1.00] (n=23, units=21); Clef TOP+AGENT 0.898 [0.74, 1.00] (n=23, units=21); depth H 0.975 [0.92, 1.00] (n=23, units=21)

## Depth control check against toe_code.py

- matched 81 of 81 toe_code rows by (task, episode, turn, shoe); sign agreement H 81, W 81, M 81 of 81; toe_code sign-ok {'H': 77, 'W': 5, 'M': 77}, here {'H': 77, 'W': 5, 'M': 77}
- disagreements {'H': [], 'W': [], 'M': []}; only in toe_code []; only here [['place_shoe', 9, 6, 'shoe']]

## Gate use (secondary, exploratory): read with the arm clear, carry by the gripper's rotation

- Reading: the last arm-clear capture of the shoe between its previous release (or the start) and this grasp. Its Clef reading is the answer on the kept item of its event unit (the capture itself when kept, else the earlier kept item whose toe yaw is within 20 deg), so no extra calls; depth H is computed on the reading capture itself.
- Rotation (proprioception only): R = R_grip(release preopen) R_grip(grasp preclose)^T, from the arm's quat_wxyz in the capture states, checked against the stored approach / finger_axis vectors. The design's literal rotation (reading capture -> release) also counts the gripper's turns before it holds the shoe; carrying the true toe with it gives a median error of 88.3 deg and the wrong bucket on 20/20 events, against 5.3 deg and 2/20 for the grasp -> release rotation used here.
- The design's event set is every P0 event whose shoe has a 'pre' item earlier in the episode. Events of a later hold are carried from the reading after the shoe's previous release ('post'), not across a release and re-grasp; they are reported apart, and the events with no reading are listed at the end.

### spec set: first hold of the shoe, 'pre' reading: 16 events (4 wrong-facing at release, 14 episodes)

| reading | n | 4-way acc | left/not-left acc (0.5) | AUC P(not left) |
|---|---|---|---|---|
| truth propagated (oracle reading) | 16 | 0.938 | 1.000 | 1.000 |
| Clef read + gripper rotation | 16 | 0.812 | 0.812 | 1.000 |
| depth H read + gripper rotation | 16 | 0.938 | 1.000 | 1.000 |
| P0 release-moment Clef (existing) | 16 | 0.438 | 0.562 | 0.750 |

| event | truth at release (margin) | read capture (phase) | grip yaw change | Clef carried argmax, P(not left) | depth H carried | truth carried | P0 P(not left) |
|---|---|---|---|---|---|---|---|
| eval_baseline/place_dual_shoes/0 rel c9 left | left (42.2) | c0 (pre) | 179.1 | left, 0.41 | left | left | 0.25 |
| eval_baseline/place_dual_shoes/0 rel c14 right | left (38.1) | c1 (pre) | 51.9 | left, 0.23 | left | left | 0.10 |
| eval_baseline/place_dual_shoes/1 rel c10 left | left (43.3) | c0 (pre) | 55.2 | down, 0.66 | left | left | 0.81 |
| eval_baseline/place_dual_shoes/2 rel c9 left | up (7.8) | c0 (pre) | -0.4 | up, 0.95 | up | up | 0.87 |
| eval_baseline/place_dual_shoes/3 rel c14 right | right (40.5) | c1 (pre) | -91.6 | right, 0.90 | right | right | 0.10 |
| eval_baseline/place_dual_shoes/4 rel c33 right | left (43.7) | c2 (pre) | -45.5 | up, 0.75 | left | left | 0.66 |
| eval_baseline/place_dual_shoes/5 rel c54 right | left (38.4) | c2 (pre) | -1.6 | left, 0.30 | left | left | 0.71 |
| eval_baseline/place_dual_shoes/7 rel c9 left | left (40.0) | c0 (pre) | -0.3 | left, 0.20 | left | left | 0.70 |
| eval_baseline/place_dual_shoes/8 rel c6 left | left (43.4) | c0 (pre) | -0.0 | left, 0.09 | left | left | 0.34 |
| eval_baseline/place_dual_shoes/8 rel c12 right | up (43.0) | c7 (pre) | -0.0 | up, 0.97 | up | up | 0.81 |
| eval_baseline/place_shoe/0 rel c9 left | left (32.7) | c0 (pre) | -89.8 | left, 0.18 | left | left | 0.07 |
| eval_baseline/place_shoe/1 rel c6 right | left (44.6) | c0 (pre) | 1.1 | left, 0.12 | left | left | 0.76 |
| eval_baseline/place_shoe/2 rel c6 right | left (20.5) | c0 (pre) | -1.2 | left, 0.23 | left | left | 0.73 |
| eval_baseline/place_shoe/4 rel c8 left | right (4.3) | c0 (pre) | -89.5 | right, 0.89 | up | up | 0.91 |
| eval_baseline/place_shoe/6 rel c8 right | left (44.6) | c0 (pre) | 88.8 | left, 0.11 | left | left | 0.41 |
| eval_baseline/place_shoe/7 rel c7 right | left (18.9) | c0 (pre) | -1.9 | up, 0.69 | left | left | 0.29 |

- truth-propagation error median 5.3 deg; pushed >= 20 deg between the reading and the grasp: 1; axis check (quaternion columns vs stored approach / finger axes) max 0.39 deg

### later holds, 'post' reading after the previous release: 4 events (1 wrong-facing at release, 3 episodes)

| reading | n | 4-way acc | left/not-left acc (0.5) | AUC P(not left) |
|---|---|---|---|---|
| truth propagated (oracle reading) | 4 | 0.750 | 0.750 | 0.833 |
| Clef read + gripper rotation | 4 | 0.750 | 0.500 | 1.000 |
| depth H read + gripper rotation | 4 | 0.750 | 0.750 | 0.833 |
| P0 release-moment Clef (existing) | 4 | 0.750 | 0.500 | 1.000 |

| event | truth at release (margin) | read capture (phase) | grip yaw change | Clef carried argmax, P(not left) | depth H carried | truth carried | P0 P(not left) |
|---|---|---|---|---|---|---|---|
| eval_baseline/place_dual_shoes/7 rel c34 left | left (39.7) | c11 (post) | 0.2 | left, 0.20 | left | left | 0.78 |
| eval_baseline/place_shoe/2 rel c26 right | left (5.6) | c18 (post) | 89.8 | down, 0.88 | down | down | 0.60 |
| eval_baseline/place_shoe/4 rel c31 left | right (44.6) | c26 (post) | -20.3 | right, 0.92 | right | right | 0.91 |
| eval_baseline/place_shoe/4 rel c38 left | left (43.6) | c33 (post) | 179.0 | left, 0.65 | left | left | 0.14 |

- truth-propagation error median 4.0 deg; pushed >= 20 deg between the reading and the grasp: 0; axis check (quaternion columns vs stored approach / finger axes) max 0.38 deg

- events without a reading: 6: eval_baseline/place_dual_shoes/7 rel c38 left (truth left, later hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp); eval_baseline/place_shoe/0 rel c16 left (truth left, later hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp); eval_baseline/place_shoe/4 rel c19 left (truth right, later hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp); eval_baseline/place_shoe/4 rel c23 left (truth right, later hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp); eval_baseline/place_shoe/7 rel c14 right (truth left, later hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp); eval_baseline/place_shoe/8 rel c11 left (truth right, first hold: no arm-clear capture of the shoe between its previous release (or the start) and this grasp)

