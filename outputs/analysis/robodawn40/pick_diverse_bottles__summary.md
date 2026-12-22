# pick_diverse_bottles (0/10 success, 10 failures)

**Instruction:** grab bottle A and bottle B at once, each named by an appearance cue. Tables are cluttered with look-alike bottles.

**Success strategy (demo only):** grasp both standing bottles, lift about 10 cm, then retract both toward the robot (y≈-1 to -11, near the centre). The checker fired only after that retraction.

**Failures:**
- Approach knockover: 5 (ep00, 01, 02, 06, 09). Bottles then lie at y≈25-29 at the reach limit; up to 18 empty closes follow.
- Hidden hold-zone condition: 3 (ep04, 05, 08). Both bottles held above z=95 for 5-12 turns with the arms spread to |x|≥20. Gemini guessed "lift higher / separate / wait".
- Slip during the joint lift: 1 (ep03).
- Identity flip-flop: 1 (ep07).
- Possible extra latch (from memory of RoboTwin, unverified): failure is permanent once a bottle drops below 0.78 m. If so, every topple was fatal.

**Discrete-judgment failures:**
- ep07: the target alternated between two "white cap" bottles 5 times.
- Holding-state reversals: ep04 T27 and ep08 T40 released correctly held bottles (frames confirm).
- The 3 hidden-zone cases are labelled state_or_done_judgment, but they are missing information, not perception.

**Best Clef opportunity:** ep07, a candidate choice for "bottle with white cap", locked across turns (possible). Holding vetoes are unlikely to flip the outcome.

**Depth code instead:** approach clearance and centring, tilt and height tracking, and telling Gemini the hold-zone target.
