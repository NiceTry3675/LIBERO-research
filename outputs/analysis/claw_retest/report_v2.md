# Claw-machine retest (v2)

items 381, approaches 85; strata {'stationary': 143, 'moved': 99, 'unverifiable': 139}. Rates weight every approach equally; brackets are 95% intervals over approaches.

Chosen on the development half: interface img_table, stay rule p0.5.

## dev half, tracked (decision stratum) targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 57% (20) | good 15% / bad 19% / stall 61% (11) | good 68% / bad 0% / stall 32% (11) | good 71% / bad 14% / stall 14% (7) |
| Clef img_table / p0.5 | stay_ok 9% (20) | good 32% / bad 54% / stall 5% (11) | good 70% / bad 4% / stall 13% (11) | good 86% / bad 14% / stall 0% (7) |
| Clef img_table / forced | stay_ok 0% (20) | good 35% / bad 56% / stall 0% (11) | good 81% / bad 5% / stall 0% (11) | good 86% / bad 14% / stall 0% (7) |
| Clef img_tip / choice | stay_ok 55% (20) | good 18% / bad 33% / stall 49% (11) | good 55% / bad 0% / stall 36% (11) | good 82% / bad 0% / stall 18% (7) |
| Clef img_tip / p0.5 | stay_ok 26% (20) | good 45% / bad 51% / stall 0% (11) | good 70% / bad 4% / stall 11% (11) | good 86% / bad 14% / stall 0% (7) |
| Clef img_tip / forced | stay_ok 0% (20) | good 45% / bad 51% / stall 0% (11) | good 79% / bad 5% / stall 0% (11) | good 86% / bad 14% / stall 0% (7) |
| Clef blind / choice | stay_ok 0% (20) | good 18% / bad 44% / stall 0% (11) | good 54% / bad 37% / stall 0% (11) | good 86% / bad 0% / stall 0% (7) |
| Clef blind / p0.5 | stay_ok 0% (20) | good 18% / bad 44% / stall 0% (11) | good 54% / bad 37% / stall 0% (11) | good 86% / bad 0% / stall 0% (7) |
| Clef blind / forced | stay_ok 0% (20) | good 18% / bad 44% / stall 0% (11) | good 54% / bad 37% / stall 0% (11) | good 86% / bad 0% / stall 0% (7) |
| Gemini actual next move | stay_ok 85% (20) | good 39% / bad 8% / stall 47% (11) | good 73% / bad 0% / stall 18% (11) | good 100% / bad 0% / stall 0% (7) |
| depth blob (privileged) | stay_ok 12% (20) | good 70% / bad 21% / stall 0% (11) | good 96% / bad 2% / stall 0% (11) | good 100% / bad 0% / stall 0% (7) |
| always stay | stay_ok 100% (20) | good 0% / bad 0% / stall 100% (11) | good 0% / bad 0% / stall 100% (11) | good 0% / bad 0% / stall 100% (7) |
| Gemini on the same crop (img_table) | - | - | - | - |

## dev half, stationary only targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 52% (20) | good 17% / bad 17% / stall 67% (6) | good 79% / bad 0% / stall 21% (7) | good 60% / bad 20% / stall 20% (5) |
| Clef img_table / p0.5 | stay_ok 8% (20) | good 39% / bad 56% / stall 6% (6) | good 79% / bad 0% / stall 4% (7) | good 80% / bad 20% / stall 0% (5) |
| Clef img_table / forced | stay_ok 0% (20) | good 44% / bad 56% / stall 0% (6) | good 82% / bad 0% / stall 0% (7) | good 80% / bad 20% / stall 0% (5) |
| Clef img_tip / choice | stay_ok 55% (20) | good 28% / bad 33% / stall 39% (6) | good 71% / bad 0% / stall 29% (7) | good 80% / bad 0% / stall 20% (5) |
| Clef img_tip / p0.5 | stay_ok 25% (20) | good 67% / bad 33% / stall 0% (6) | good 86% / bad 0% / stall 14% (7) | good 80% / bad 20% / stall 0% (5) |
| Clef img_tip / forced | stay_ok 0% (20) | good 67% / bad 33% / stall 0% (6) | good 100% / bad 0% / stall 0% (7) | good 80% / bad 20% / stall 0% (5) |
| Clef blind / choice | stay_ok 0% (20) | good 33% / bad 33% / stall 0% (6) | good 36% / bad 50% / stall 0% (7) | good 100% / bad 0% / stall 0% (5) |
| Clef blind / p0.5 | stay_ok 0% (20) | good 33% / bad 33% / stall 0% (6) | good 36% / bad 50% / stall 0% (7) | good 100% / bad 0% / stall 0% (5) |
| Clef blind / forced | stay_ok 0% (20) | good 33% / bad 33% / stall 0% (6) | good 36% / bad 50% / stall 0% (7) | good 100% / bad 0% / stall 0% (5) |
| Gemini actual next move | stay_ok 91% (20) | good 72% / bad 6% / stall 17% (6) | good 75% / bad 0% / stall 18% (7) | good 100% / bad 0% / stall 0% (5) |
| depth blob (privileged) | stay_ok 12% (20) | good 83% / bad 17% / stall 0% (6) | good 100% / bad 0% / stall 0% (7) | good 100% / bad 0% / stall 0% (5) |
| always stay | stay_ok 100% (20) | good 0% / bad 0% / stall 100% (6) | good 0% / bad 0% / stall 100% (7) | good 0% / bad 0% / stall 100% (5) |
| Gemini on the same crop (img_table) | - | - | - | - |

## dev half, unverifiable targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 65% (23) | good 29% / bad 14% / stall 57% (7) | good 72% / bad 2% / stall 21% (19) | good 97% / bad 3% / stall 0% (19) |
| Clef img_table / p0.5 | stay_ok 21% (23) | good 46% / bad 46% / stall 6% (7) | good 90% / bad 2% / stall 3% (19) | good 97% / bad 3% / stall 0% (19) |
| Clef img_table / forced | stay_ok 0% (23) | good 46% / bad 51% / stall 0% (7) | good 93% / bad 2% / stall 0% (19) | good 97% / bad 3% / stall 0% (19) |
| Clef img_tip / choice | stay_ok 79% (23) | good 14% / bad 6% / stall 66% (7) | good 40% / bad 4% / stall 50% (19) | good 82% / bad 3% / stall 16% (19) |
| Clef img_tip / p0.5 | stay_ok 34% (23) | good 29% / bad 54% / stall 0% (7) | good 77% / bad 4% / stall 13% (19) | good 87% / bad 8% / stall 5% (19) |
| Clef img_tip / forced | stay_ok 0% (23) | good 29% / bad 54% / stall 0% (7) | good 88% / bad 7% / stall 0% (19) | good 92% / bad 8% / stall 0% (19) |
| Clef blind / choice | stay_ok 0% (23) | good 29% / bad 40% / stall 0% (7) | good 89% / bad 11% / stall 0% (19) | good 92% / bad 3% / stall 0% (19) |
| Clef blind / p0.5 | stay_ok 0% (23) | good 29% / bad 40% / stall 0% (7) | good 89% / bad 11% / stall 0% (19) | good 92% / bad 3% / stall 0% (19) |
| Clef blind / forced | stay_ok 0% (23) | good 29% / bad 40% / stall 0% (7) | good 89% / bad 11% / stall 0% (19) | good 92% / bad 3% / stall 0% (19) |
| Gemini actual next move | stay_ok 82% (23) | good 49% / bad 3% / stall 17% (7) | good 90% / bad 2% / stall 8% (19) | good 96% / bad 0% / stall 4% (19) |
| depth blob (privileged) | stay_ok 28% (23) | good 46% / bad 31% / stall 6% (7) | good 72% / bad 2% / stall 21% (19) | good 97% / bad 3% / stall 0% (19) |
| always stay | stay_ok 100% (23) | good 0% / bad 0% / stall 100% (7) | good 0% / bad 0% / stall 100% (19) | good 0% / bad 0% / stall 100% (19) |
| Gemini on the same crop (img_table) | - | - | - | - |

## test half, tracked (decision stratum) targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 72% (31) | good 0% / bad 6% / stall 79% (13) | good 44% / bad 17% / stall 35% (13) | good 87% / bad 0% / stall 10% (10) |
| Clef img_table / p0.5 | stay_ok 8% (31) | good 29% / bad 22% / stall 14% (13) | good 66% / bad 24% / stall 4% (13) | good 90% / bad 0% / stall 7% (10) |
| Clef img_table / forced | stay_ok 0% (31) | good 35% / bad 29% / stall 0% (13) | good 66% / bad 28% / stall 0% (13) | good 93% / bad 3% / stall 0% (10) |
| Clef img_tip / choice | stay_ok 61% (31) | good 22% / bad 12% / stall 44% (13) | good 45% / bad 14% / stall 34% (13) | good 90% / bad 0% / stall 7% (10) |
| Clef img_tip / p0.5 | stay_ok 6% (31) | good 48% / bad 25% / stall 0% (13) | good 59% / bad 23% / stall 6% (13) | good 90% / bad 0% / stall 3% (10) |
| Clef img_tip / forced | stay_ok 0% (31) | good 48% / bad 25% / stall 0% (13) | good 60% / bad 28% / stall 0% (13) | good 90% / bad 3% / stall 0% (10) |
| Clef blind / choice | stay_ok 0% (31) | good 15% / bad 66% / stall 0% (13) | good 17% / bad 78% / stall 0% (13) | good 43% / bad 20% / stall 0% (10) |
| Clef blind / p0.5 | stay_ok 0% (31) | good 15% / bad 66% / stall 0% (13) | good 17% / bad 78% / stall 0% (13) | good 43% / bad 20% / stall 0% (10) |
| Clef blind / forced | stay_ok 0% (31) | good 15% / bad 66% / stall 0% (13) | good 17% / bad 78% / stall 0% (13) | good 43% / bad 20% / stall 0% (10) |
| Gemini actual next move | stay_ok 82% (31) | good 33% / bad 12% / stall 43% (13) | good 56% / bad 19% / stall 19% (13) | good 50% / bad 17% / stall 33% (10) |
| depth blob (privileged) | stay_ok 22% (31) | good 42% / bad 19% / stall 2% (13) | good 69% / bad 18% / stall 8% (13) | good 93% / bad 0% / stall 7% (10) |
| always stay | stay_ok 100% (31) | good 0% / bad 0% / stall 100% (13) | good 0% / bad 0% / stall 100% (13) | good 0% / bad 0% / stall 100% (10) |
| Gemini on the same crop (img_table) | stay_ok 37% (19) | good 27% / bad 12% / stall 27% (13) | good 77% / bad 8% / stall 15% (13) | good 95% / bad 0% / stall 5% (10) |

## test half, stationary only targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 72% (31) | good 0% / bad 0% / stall 100% (4) | good 36% / bad 8% / stall 53% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef img_table / p0.5 | stay_ok 6% (31) | good 19% / bad 6% / stall 25% (4) | good 64% / bad 25% / stall 8% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef img_table / forced | stay_ok 0% (31) | good 19% / bad 31% / stall 0% (4) | good 64% / bad 33% / stall 0% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef img_tip / choice | stay_ok 63% (31) | good 25% / bad 0% / stall 75% (4) | good 50% / bad 6% / stall 39% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef img_tip / p0.5 | stay_ok 6% (31) | good 81% / bad 12% / stall 0% (4) | good 69% / bad 8% / stall 8% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef img_tip / forced | stay_ok 0% (31) | good 81% / bad 12% / stall 0% (4) | good 69% / bad 17% / stall 0% (6) | good 100% / bad 0% / stall 0% (3) |
| Clef blind / choice | stay_ok 0% (31) | good 25% / bad 62% / stall 0% (4) | good 17% / bad 78% / stall 0% (6) | good 33% / bad 33% / stall 0% (3) |
| Clef blind / p0.5 | stay_ok 0% (31) | good 25% / bad 62% / stall 0% (4) | good 17% / bad 78% / stall 0% (6) | good 33% / bad 33% / stall 0% (3) |
| Clef blind / forced | stay_ok 0% (31) | good 25% / bad 62% / stall 0% (4) | good 17% / bad 78% / stall 0% (6) | good 33% / bad 33% / stall 0% (3) |
| Gemini actual next move | stay_ok 86% (31) | good 81% / bad 6% / stall 6% (4) | good 86% / bad 3% / stall 0% (6) | good 33% / bad 0% / stall 67% (3) |
| depth blob (privileged) | stay_ok 21% (31) | good 50% / bad 12% / stall 6% (4) | good 67% / bad 0% / stall 25% (6) | good 100% / bad 0% / stall 0% (3) |
| always stay | stay_ok 100% (31) | good 0% / bad 0% / stall 100% (4) | good 0% / bad 0% / stall 100% (6) | good 0% / bad 0% / stall 100% (3) |
| Gemini on the same crop (img_table) | stay_ok 39% (18) | good 75% / bad 0% / stall 25% (4) | good 100% / bad 0% / stall 0% (6) | good 100% / bad 0% / stall 0% (3) |

## test half, unverifiable targets

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img_table / choice | stay_ok 61% (11) | good 25% / bad 0% / stall 50% (4) | good 57% / bad 31% / stall 12% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef img_table / p0.5 | stay_ok 26% (11) | good 25% / bad 50% / stall 0% (4) | good 67% / bad 33% / stall 0% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef img_table / forced | stay_ok 0% (11) | good 25% / bad 50% / stall 0% (4) | good 67% / bad 33% / stall 0% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef img_tip / choice | stay_ok 53% (11) | good 25% / bad 25% / stall 25% (4) | good 36% / bad 14% / stall 50% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef img_tip / p0.5 | stay_ok 17% (11) | good 25% / bad 50% / stall 0% (4) | good 80% / bad 20% / stall 0% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef img_tip / forced | stay_ok 0% (11) | good 25% / bad 50% / stall 0% (4) | good 80% / bad 20% / stall 0% (8) | good 58% / bad 42% / stall 0% (6) |
| Clef blind / choice | stay_ok 0% (11) | good 25% / bad 75% / stall 0% (4) | good 51% / bad 24% / stall 0% (8) | good 92% / bad 8% / stall 0% (6) |
| Clef blind / p0.5 | stay_ok 0% (11) | good 25% / bad 75% / stall 0% (4) | good 51% / bad 24% / stall 0% (8) | good 92% / bad 8% / stall 0% (6) |
| Clef blind / forced | stay_ok 0% (11) | good 25% / bad 75% / stall 0% (4) | good 51% / bad 24% / stall 0% (8) | good 92% / bad 8% / stall 0% (6) |
| Gemini actual next move | stay_ok 72% (11) | good 100% / bad 0% / stall 0% (4) | good 85% / bad 8% / stall 7% (8) | good 75% / bad 0% / stall 25% (6) |
| depth blob (privileged) | stay_ok 57% (11) | good 75% / bad 0% / stall 0% (4) | good 66% / bad 21% / stall 12% (8) | good 92% / bad 8% / stall 0% (6) |
| always stay | stay_ok 100% (11) | good 0% / bad 0% / stall 100% (4) | good 0% / bad 0% / stall 100% (8) | good 0% / bad 0% / stall 100% (6) |
| Gemini on the same crop (img_table) | - | - | - | - |

## Decision (test half, tracked targets, 3-8 cm)

Clef img_table/p0.5: good 66.2% [44%, 85%], bad 24.4% [6%, 47%], stall 3.8%; Gemini actual good 56.4%, blind good 16.7%; 13 approaches, 31 items
- good >= 60%: pass
- bad < 5%: FAIL
- good >= Gemini actual - 5 pp: pass
- good - blind >= 15 pp: pass
- verdict: STOP
- clear (<50% covered): good 75%, bad 19% (8 approaches)
- covered (>=50%): good 56%, bad 31% (7 approaches)
