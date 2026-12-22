# move_stapler_pad: 1 success, 1 failure

**Instruction pattern.** Move a described stapler onto a coloured mat, sometimes with a named arm, with distractors nearby.

**Success (ep01).** Gemini matched the stapler's yaw for a top-down grasp and placed it on the mat; that placement did not register. It regrasped twice, first to centre the stapler and then to rotate it -48 deg along the mat's long axis. Success fired on the aligned release, so the check needs tight centring and yaw alignment, not just "on the mat".

**Failure (ep00).** Placement precision plus orientation.
- Nine placements, each 2–3 cm off-centre or about 25 deg off the mat axis.
- Gemini's mat-centre estimate wandered about 7 cm between turns, so its corrections reversed each other.
- One slip during a regrasp.
- No false done; it kept retrying.

**Discrete failures.** One axis reversal: T14 aligned the stapler with the long axis, T24 turned it perpendicular, T25 restored it. It was not decisive.

**Best Clef opportunity.** A weak one: a coarse parallel / perpendicular / diagonal check before release. It is unlikely to flip the outcome, and Clef is weak at the residual fine angle.

**Depth code instead.** Top-view segmentation of mat and stapler, giving mat centre and axis and stapler centre and yaw. From those, apply the exact translation and yaw correction before release. This needs a colour mask, because the mat is flat.
