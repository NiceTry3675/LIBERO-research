# rotate_qrcode: summary (1 success, 5 failures)

**Instruction pattern.** "Pick/grab/catch the payment sign (or triangular stand) and rotate it", sometimes adding "to see the qrcode". The hidden condition is that the QR face must end up toward the robot. Most phrasings never state this.

**Success (ep02).** The right arm straddles the thin top edge, lifts, yaws ±90, lowers and releases. It succeeded on the fourth cycle by trial and error, without ever reasoning about facing.

**Failures (5):**
- Grasp never achieved: 2 (ep01 with 13 empty closes, ep09 with 16). The plate edge was mislocated every turn and pushed around.
- Rotation without a facing check: 2 (ep00, ep07). Gemini invented angle thresholds ("≥90°", "180° required") and claimed completion.
- Facing misread while holding: 1 (ep05).

Across the 5 failures there were 61 empty closes.

**Discrete failures: 3 of 5, all facing.** In ep05 Gemini held the sign firmly for 8 turns. At T23 it correctly said the support bars faced the camera, then contradicted itself at T24 and kept rotating (net 360°). It released in the original pose.

**Best Clef opportunity.** After each in-hand yaw and before release, ask "which side faces the head camera: QR face / back with bars / edge-on?". Release only on "QR face".
- ep05: likely to flip.
- ep00, ep07: possible.
- A coarse appearance choice, which suits Clef.

**Depth code instead:** localise the plate's top edge and yaw before closing (fixes ep01, ep09). It partly gives the plate normal, but front vs back needs appearance.
