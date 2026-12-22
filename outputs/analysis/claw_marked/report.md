# Claw-machine test with the grasp spot drawn (marked)

Pre-registered reading (fixed 2026-10-13 before any answer; Clef, all tracked items, marked condition):

- A: AUC of P(stay), <= 1.5 vs 3-8 cm, >= 0.85
- B: 3-8 cm, forced rule: good >= 80% and bad <= 10%
- C: AUC of P(stay), <= 1.5 vs 3-8 cm, <= 0.70
- D: 3-8 cm, forced rule: good not at least 10 pp above the unmarked good on the same items
- reads the mark: A and B, and neither C nor D; does not read the mark: C or D, and not (A and B); partial: otherwise (including A, B and D together).

Reported, not part of the reading: P(yes) of the in question, the p0.5 rule, Gemini, the test half alone, occlusion strata.

Items 242 (tracked targets, both halves), approaches 51; by bin {'1.5-3': 48, '<1.5': 115, '3-8': 53, '8-15': 26}. Clef marked answers: dir 242, in 242; unmarked (retest img_table) 242; both conditions 242. Rates weight every approach equally (ap = approaches, it = items); brackets are 95% intervals over approaches.

Marks (render --check-all, 242 items; drawn pixels back-projected to the table): |drawn cross-to-ring distance - dist| max 0.10 cm; drawn ring radius 1.49-1.55 cm; cross centre inside the drawn ring disagrees with dist <= 1.5 cm on 0 items. Rings reaching past the crop edge: 1 (eval_baseline/rotate_qrcode/1/left/c53, 15.0 cm, 75% of the ring in the crop); ring centre outside the crop: 0.

## Reading (all items with both conditions)

- AUC of P(stay), <= 1.5 vs 3-8 cm: marked 1.00 [1.00, 1.00] (115/53), unmarked 0.61 [0.49, 0.74] (115/53)
- 3-8 cm forced: marked good 98.3% [95%, 100%], bad 0.8% [0%, 3%]; unmarked good 73.1%, bad 17.8% (24 approaches, 53 items)
- A holds; B holds; C no; D no
- reading: **reads the mark**

## Alignment AUC, all items

| score | <= 1.5 vs 3-8 cm | <= 1.5 vs 1.5-3 cm |
|---|---|---|
| Clef unmarked P(stay) | 0.61 [0.49, 0.74] (115/53) | 0.49 [0.37, 0.62] (115/48) |
| Clef marked P(stay) (dir) | 1.00 [1.00, 1.00] (115/53) | 0.97 [0.93, 0.99] (115/48) |
| Clef marked P(yes) (in) | 1.00 [1.00, 1.00] (115/53) | 0.93 [0.87, 0.97] (115/48) |

Mean P(stay) / P(yes) by bin (unweighted):

| score | <1.5 | 1.5-3 | 3-8 | 8-15 |
|---|---|---|---|---|
| unmarked P(stay) | 0.35 (115) | 0.36 (48) | 0.30 (53) | 0.20 (26) |
| marked P(stay) | 0.75 (115) | 0.28 (48) | 0.09 (53) | 0.03 (26) |
| marked P(yes) | 0.72 (115) | 0.23 (48) | 0.03 (53) | 0.01 (26) |

## Alignment AUC, test half

| score | <= 1.5 vs 3-8 cm | <= 1.5 vs 1.5-3 cm |
|---|---|---|
| Clef unmarked P(stay) | 0.70 [0.55, 0.85] (73/31) | 0.56 [0.38, 0.73] (73/27) |
| Clef marked P(stay) (dir) | 1.00 [1.00, 1.00] (73/31) | 0.97 [0.92, 1.00] (73/27) |
| Clef marked P(yes) (in) | 1.00 [1.00, 1.00] (73/31) | 0.94 [0.87, 0.98] (73/27) |

## Direction by bin, all items

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef unmarked / forced | good 0% / bad 96% / neutral 3% (51 ap, 115 it) | good 35% / bad 42% / neutral 23% (24 ap, 48 it) | good 73% / bad 18% / neutral 9%; good [58%, 87%] (24 ap, 53 it) | good 90% / bad 8% / neutral 2% (17 ap, 26 it) |
| Clef marked / forced | good 1% / bad 87% / neutral 13% (51 ap, 115 it) | good 90% / bad 6% / neutral 4% (24 ap, 48 it) | good 98% / bad 1% / neutral 1%; good [95%, 100%] (24 ap, 53 it) | good 100% / bad 0% (17 ap, 26 it) |
| Clef unmarked / p0.5 | good 0% / bad 88% / neutral 3% / stay_ok 8% (51 ap, 115 it) | good 30% / bad 36% / neutral 23% / stall 10% (24 ap, 48 it) | good 68% / bad 15% / neutral 9% / stall 8%; good [52%, 83%] (24 ap, 53 it) | good 88% / bad 6% / neutral 2% / stall 4% (17 ap, 26 it) |
| Clef marked / p0.5 | good 1% / bad 2% / neutral 2% / stay_ok 96% (51 ap, 115 it) | good 77% / bad 2% / neutral 4% / stall 17% (24 ap, 48 it) | good 98% / bad 1% / neutral 1%; good [95%, 100%] (24 ap, 53 it) | good 100% / bad 0% (17 ap, 26 it) |

## Direction by bin, test half

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef unmarked / forced | good 1% / bad 95% / neutral 5% (31 ap, 73 it) | good 35% / bad 29% / neutral 35% (13 ap, 27 it) | good 66% / bad 28% / neutral 6%; good [44%, 85%] (13 ap, 31 it) | good 93% / bad 3% / neutral 3% (10 ap, 16 it) |
| Clef marked / forced | good 1% / bad 90% / neutral 9% (31 ap, 73 it) | good 85% / bad 12% / neutral 4% (13 ap, 27 it) | good 97% / bad 2% / neutral 2%; good [91%, 100%] (13 ap, 31 it) | good 100% / bad 0% (10 ap, 16 it) |
| Clef unmarked / p0.5 | good 1% / bad 87% / neutral 5% / stay_ok 8% (31 ap, 73 it) | good 29% / bad 22% / neutral 35% / stall 14% (13 ap, 27 it) | good 66% / bad 24% / neutral 6% / stall 4%; good [44%, 85%] (13 ap, 31 it) | good 90% / bad 0% / neutral 3% / stall 7% (10 ap, 16 it) |
| Clef marked / p0.5 | good 1% / bad 2% / neutral 1% / stay_ok 96% (31 ap, 73 it) | good 81% / bad 4% / neutral 4% / stall 12% (13 ap, 27 it) | good 97% / bad 2% / neutral 2%; good [91%, 100%] (13 ap, 31 it) | good 100% / bad 0% (10 ap, 16 it) |

## Gemini 3.8 Flash, marked against unmarked (paired items)

73 items answered in both (of 73 unmarked); no parsable word (scored as stay, as in the retest): unmarked 0, marked 0; marked errors 0.

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Gemini unmarked | good 0% / bad 58% / neutral 5% / stay_ok 37% (19 ap, 23 it) | good 27% / bad 12% / neutral 35% / stall 27% (13 ap, 19 it) | good 77% / bad 8% / stall 15% (13 ap, 18 it) | good 95% / bad 0% / stall 5% (10 ap, 13 it) |
| Gemini marked | good 2% / bad 0% / stay_ok 98% (19 ap, 23 it) | good 100% / bad 0% (13 ap, 19 it) | good 100% / bad 0% (13 ap, 18 it) | good 100% / bad 0% (10 ap, 13 it) |
| Clef unmarked / forced (same items) | good 0% / bad 93% / neutral 7% (19 ap, 23 it) | good 38% / bad 31% / neutral 31% (13 ap, 19 it) | good 77% / bad 23% (13 ap, 18 it) | good 90% / bad 5% / neutral 5% (10 ap, 13 it) |
| Clef marked / forced (same items) | good 2% / bad 96% / neutral 2% (19 ap, 23 it) | good 88% / bad 12% (13 ap, 19 it) | good 96% / bad 4% (13 ap, 18 it) | good 100% / bad 0% (10 ap, 13 it) |

## Occlusion strata (all items)

### clear (occluded < 0.5): 118 items, 39 approaches

- AUC P(stay) <= 1.5 vs 3-8: marked 1.00 [1.00, 1.00] (40/24), unmarked 0.66 [0.50, 0.81] (40/24); marked P(yes) 1.00 [1.00, 1.00] (40/24)

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef unmarked / forced | good 0% / bad 93% / neutral 7% (23 ap, 40 it) | good 49% / bad 34% / neutral 17% (16 ap, 29 it) | good 81% / bad 12% / neutral 7% (17 ap, 24 it) | good 89% / bad 9% / neutral 2% (17 ap, 25 it) |
| Clef marked / forced | good 1% / bad 65% / neutral 35% (23 ap, 40 it) | good 85% / bad 9% / neutral 5% (16 ap, 29 it) | good 100% / bad 0% (17 ap, 24 it) | good 100% / bad 0% (17 ap, 25 it) |

### covered (occluded >= 0.5): 124 items, 46 approaches

- AUC P(stay) <= 1.5 vs 3-8: marked 1.00 [1.00, 1.00] (75/29), unmarked 0.60 [0.43, 0.80] (75/29); marked P(yes) 1.00 [0.99, 1.00] (75/29)

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef unmarked / forced | good 1% / bad 97% / neutral 2% (46 ap, 75 it) | good 10% / bad 57% / neutral 33% (12 ap, 19 it) | good 63% / bad 27% / neutral 10% (11 ap, 29 it) | good 100% / bad 0% (1 ap, 1 it) |
| Clef marked / forced | good 1% / bad 93% / neutral 6% (46 ap, 75 it) | good 92% / bad 0% / neutral 8% (12 ap, 19 it) | good 96% / bad 2% / neutral 2% (11 ap, 29 it) | good 100% / bad 0% (1 ap, 1 it) |

