# place_mouse_pad (1 success, 5 failures read)

**Instruction pattern.** Pick one mouse (described by colour or buttons) and put it on a mat of a named colour, sometimes with a required arm.

**Success strategy (ep00).** Top-down grasp, carry, release low. The first release did not register, so Gemini regrasped and re-centred 5 times until a final +2 cm shift was accepted. Success seems to need tighter centring than "on the mat".

**Failure patterns (5).** All 5 are `placement_position_error` (geometric), with a strict or hidden tolerance as a secondary cause.
- Grasping was mostly reliable; ep08 alone lost 18 turns to empty closes.
- The mouse was released on or next to the mat 7-12 times per episode.
- Gemini's mat-centre estimate drifted 4-8 cm between turns, so corrections chased moving targets and often reversed (flip-flop in all 5).
- A gray mat on a gray-green table (ep03, ep04) made this worse.
- Gemini invented hidden conditions: a z>=95 lift (ep04, ep08) and a mouse-yaw fit (ep02, ep07).

**Discrete-judgment failures.** None decisive. ep03's late switching between two "mice" (T39-T43) did not change the outcome.

**Best Clef opportunity.** None. The missing judgment is cm-level centring, where Clef is weak.

**What depth code would fix instead.** Measure the mat's centre and extent once from the top camera (colour/edge segmentation, since depth may miss a thin mat), and the mouse centre after each release. Give Gemini an exact offset to one fixed target. This would likely end the oscillation in all 5.
