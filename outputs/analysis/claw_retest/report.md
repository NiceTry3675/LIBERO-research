# Claw-machine retest

items 532: dev 265, test 267

## dev half

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img | stay right 60% (n=103) | good 13% / bad 26% / stall 50% (n=38) | good 30% / bad 3% / stall 38% (n=73) | good 59% / bad 4% / stall 14% (n=51) |
| Clef img_plan | stay right 64% (n=103) | good 13% / bad 13% / stall 61% (n=38) | good 30% / bad 4% / stall 40% (n=73) | good 55% / bad 6% / stall 14% (n=51) |
| Clef blind | stay right 19% (n=103) | good 21% / bad 21% / stall 26% (n=38) | good 45% / bad 22% / stall 14% (n=73) | good 57% / bad 22% / stall 2% (n=51) |
| Gemini actual next move | stay right 83% (n=103) | good 47% / bad 18% / stall 18% (n=38) | good 52% / bad 8% / stall 33% (n=73) | good 71% / bad 0% / stall 27% (n=51) |
| always stay | stay right 100% (n=103) | good 0% / bad 0% / stall 100% (n=38) | good 0% / bad 0% / stall 100% (n=73) | good 0% / bad 0% / stall 100% (n=51) |
| depth blob (privileged) | stay right 40% (n=103) | good 39% / bad 29% / stall 5% (n=38) | good 40% / bad 11% / stall 7% (n=73) | good 51% / bad 2% / stall 0% (n=51) |

## test half

| condition | <1.5 cm | 1.5-3 cm | 3-8 cm | 8-15 cm |
|---|---|---|---|---|
| Clef img | - | - | - | - |
| Clef img_plan | - | - | - | - |
| Clef blind | - | - | - | - |
| Gemini on the same crop | - | - | - | - |
| Gemini actual next move | stay right 80% (n=124) | good 58% / bad 12% / stall 27% (n=33) | good 52% / bad 11% / stall 30% (n=73) | good 51% / bad 16% / stall 27% (n=37) |
| always stay | stay right 100% (n=124) | good 0% / bad 0% / stall 100% (n=33) | good 0% / bad 0% / stall 100% (n=73) | good 0% / bad 0% / stall 100% (n=37) |
| depth blob (privileged) | stay right 56% (n=124) | good 21% / bad 18% / stall 9% (n=33) | good 26% / bad 23% / stall 12% (n=73) | good 73% / bad 0% / stall 0% (n=37) |
