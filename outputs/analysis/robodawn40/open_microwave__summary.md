# open_microwave (1 success, 2 failures read)

**Instruction pattern.** Open (or "pull the handle of") a described microwave with the left arm.

**Success strategy (ep00).** Grasp the vertical door handle with the gripper pointing forward. Make ~13 small arc steps (x -1.5, y -0.5 to -1, yaw -4 to -5 deg) and re-close the gripper each turn. The grip never slipped, and success came at roughly 55 degrees.

**Failure patterns (2).** Both are grip slips off the handle mid-arc, after which the door swings shut.
- ep02: the slip was triggered by a planner partial move (z -2 instead of y -0.8) at about 50 degrees, just short of the success angle.
- ep03: three slips with all commands completing; the fixed-step path drifted off the true arc.
- Each regrasp cycle cost 4-8 turns, with 6-10 empty closes per episode.
- Gripper feedback revealed every slip at once, so there was no holding-state confusion.

**Discrete-judgment failures.** None. Door-angle estimates were noisy but not decisive.

**Best Clef opportunity.** None. This is continuous arc tracking and slip.

**What depth code would fix instead.** Track the handle's 3-D position each turn and fit the hinge circle from the first 2-3 points. Command each step tangent to that arc with matching yaw, and warn when the handle-to-fingertip offset grows. Reporting the door angle would show how far is left to go.
