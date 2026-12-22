# blocks_ranking_size: summary (1 success, 3 failures)

**Instruction pattern.** Move the large, medium and small blocks to the centre, ordered "largest to smallest" or "left to right". Block colours are randomized. The checker wants a tight left-to-right row at y≈-13.

**Success (ep00).** Gemini ranked sizes at T01 and placed the blocks at large x≈-10, small x≈+9, then medium x≈-1, all within 1 cm in y. A size-label swap at T11 was fixed the next turn.

**Failures (3, all discrete):**
- **ep05, object identity.** Correct size labels at T01, but yellow and mint swapped ranks from T04. The row was built as large/small/medium and Gemini claimed it was done twice. It noticed at T41, too late.
- **ep03, goal configuration.** A near-correct row stood at T29, with the small block about 4 cm off the line. Gemini decided the task meant stacking, dismantled the row, and knocked the large block out of reach.
- **ep01, subgoal tracking.** After misses at the reach limit, Gemini spent about 20 turns re-handling a block it had already placed. Labels also flipped.

All three show dropped judgment and flip-flops.

**Best Clef opportunity.**
- ep03 (possible): before Gemini dismantles anything, check whether the current scene matches the demo's final frame.
- ep05 (possible): ask "which block is larger?", though depth code is better at this.

**Depth code instead:**
- Measure sizes once and freeze the ranking (ep05).
- Keep a ledger of placed blocks (ep01).
- Report each block's offset from its row target, which would have exposed ep03's 4 cm error.
