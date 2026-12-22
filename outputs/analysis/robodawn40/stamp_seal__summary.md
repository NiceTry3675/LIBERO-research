# stamp_seal summary (1 success, 2 failures)

**Instruction pattern.** Pick a described seal and place it onto a pad named by colour ("Blue", "Yellow", "Purple").

**Success strategy (ep00).** A point-down grasp of the seal knob after 1-2 cm wrist-camera corrections. Then lift, move over the pad centre, lower until the base is ~1 cm above the pad, and release. It succeeded first try (8 turns).

**Failure patterns (both placement precision).**
- **ep01 (Yellow).** About 10 placements, each judged "slightly off-centre". The pad-centre estimate wobbled ±3 cm between turns. Empty closes tipped the seal over. Late on, Gemini briefly called a far-left brown block "the actual seal".
- **ep08 (Purple, on a purple-blue tablecloth).** The pad x estimate flip-flopped between two hypotheses about 6 cm apart, nearly every turn. The held seal was shuttled between them, and every release was judged off-pad.

**Discrete-judgment failures.** None as primary (0/2). ep08's binary oscillation looks discrete but is a localization ambiguity.

**Best Clef opportunity.** In ep08, draw both of Gemini's pad hypotheses on the top camera, ask which one is on the magenta pad, and freeze that target. Rated possible. There is none for ep01, where the noise was continuous.

**What depth code would fix instead.** Colour-segment the named pad in the top camera; it is flat, so depth alone cannot see it. Take the seal base centre from depth, command the residual once, and check the seal is upright before release. This likely fixes both.
