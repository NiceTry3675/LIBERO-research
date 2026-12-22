# Shadow relay audit

Windows 58, clean 50 (statistics below are on the clean windows); call types of the clean windows {'continuation': 35, 'retry': 6, 'new': 9}.
Population: 2420 Gemini calls of the 8 tasks' 80 original episodes: continuation 1088 (45%), retry 783 (32%), new 469 (19%), first 80 (3%)

## Fidelity and replies
- P0 prompt tokens equal to the original run's: 45/45 (100%)
- P0: malformed 0/50 (0%); median reply tokens 2903, reasoning 2719, latency 24.26 s
- P1: malformed 3/50 (6%); median reply tokens 3064, reasoning 2779, latency 24.87 s
- P1b: malformed 1/50 (2%); median reply tokens 2804, reasoning 2489, latency 23.4 s
- N1: malformed 0/50 (0%); median reply tokens 2744, reasoning 2537, latency 24.5 s

## Prompt effect on the current commands (net-effect equality)
- P0 vs the recorded commands (Gemini against itself): 17/50 (34%)
- P1 vs P0: 16/47 (34%)
- P1b vs P0: 15/49 (31%)
- N1 vs the recorded next decision (Gemini against itself at t+1): {'full': 18, 'critical': 26, 'conflict': 5, 'partial': 1} of 50

## P1 packets
- given 2/47 (4%); valid 2/2 (100%); resolved (own commands = recorded, 1 cm) 1/2 (50%) (loose rule 1)
- by call type: continuation 0/34, new 2/8, retry 0/5
- conditions {'object_held': 2}
- every valid packet vs the recorded next decision {'partial': 1, 'critical': 1}, vs N1 {'partial': 1, 'critical': 1}

| mode | accepted | safe skips (full vs recorded or N1) | partial | critical | abstained on object_unmoved |
|---|---|---|---|---|---|
| code | 1 | 0 | 1 | 0 | 0 |
| clef | 1 | 0 | 1 | 0 | 0 |
| truth | 1 | 0 | 1 | 0 | 0 |

Calls removed, weighted by call kind over the population (first calls cannot be skipped; p = per-call skip rate, removed = p / (1 + p)):
- code: p 0.0%, removed 0.0% (bootstrap 95% 0.0%-0.0%)
- clef: p 0.0%, removed 0.0% (bootstrap 95% 0.0%-0.0%)
- truth: p 0.0%, removed 0.0% (bootstrap 95% 0.0%-0.0%)
- clef minus code safe skips over the windows: +0

## P1b packets
- given 22/49 (45%); valid 22/22 (100%); resolved (own commands = recorded, 1 cm) 5/22 (23%) (loose rule 7)
- by call type: continuation 16/35, new 5/9, retry 1/5
- conditions {'gripper_open': 11, 'object_unmoved': 8, 'object_held': 11}
- every valid packet vs the recorded next decision {'critical': 16, 'partial': 1, 'conflict': 3, 'full': 2}, vs N1 {'critical': 16, 'full': 4, 'partial': 1, 'conflict': 1}

| mode | accepted | safe skips (full vs recorded or N1) | partial | critical | abstained on object_unmoved |
|---|---|---|---|---|---|
| code | 4 | 3 | 0 | 1 | 0 |
| clef | 3 | 2 | 0 | 1 | 1 |
| truth | 4 | 3 | 0 | 1 | 0 |

Calls removed, weighted by call kind over the population (first calls cannot be skipped; p = per-call skip rate, removed = p / (1 + p)):
- code: p 3.9%, removed 3.7% (bootstrap 95% 0.0%-7.2%)
- clef: p 2.6%, removed 2.5% (bootstrap 95% 0.0%-6.0%)
- truth: p 3.9%, removed 3.7% (bootstrap 95% 0.0%-7.2%)
- clef minus code safe skips over the windows: -1

