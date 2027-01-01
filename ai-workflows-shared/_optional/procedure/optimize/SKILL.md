---
name: optimize
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Improves a measurable number (run time, memory, size, cost) by measuring, changing one thing and measuring again. Use when the user says something is slow, too big or too expensive, asks to speed something up, or names a target such as "under 2 seconds". Not for tidying code.
---

# Optimize

- <purpose>
    - make a number better, and be able to show that it is better
    - guessing at the slow part wastes time and makes code harder to read for nothing

## Procedure

1. **Agree on the target.**
    - which number, how it is measured, on which typical input
    - when to stop: the target, and a limit (time, number of attempts)
    - what must stay the same: results, quality, supported platforms
    - the user gave no target: measure first, then propose one
2. **Measure the starting point.**
    - several runs under the same conditions; note the typical value and the spread
    - note what affects it: machine, versions, input size, first run or cached
    - save the current output, to compare results later
3. **Find where the cost is.**
    - use a profiler or timings per step; for size, list the largest parts
    - work on the largest part first; a part that takes 5% can't save more than 5%
    - the largest part is outside your control (network, a service, hardware): say so
4. **Change one thing.**
    - the simplest change with the largest expected effect
    - doing less work comes before doing the same work faster
    - a change with a price (more memory, lower quality, harder code, a new dependency): name the price and ask first
5. **Measure again, the same way.**
    - same input, same conditions, same number of runs
    - a difference smaller than the spread is no proven gain
    - compare the output with the saved one
    - no gain, or the output changed: undo your own change, and note that it was tried
6. **Repeat steps 3 to 5 until the target or the limit is reached.**
    - the largest part may be a different one after each gain, so look again
    - stop at the target; don't keep going because more is possible
7. **Report.**
    - before and after, with the difference in absolute numbers and percent
    - what was changed and what each change brought
    - what was tried without gain
    - target not reached: what still costs the most, and what it would take

## Rules

- no number, no claim: "should be faster" is a guess and is called one
- never turn off checks, tests or safety features to gain speed
- measure on test data or a copy, never on a live system without the user's yes
- finish with the checks from `verify-before-done`

## Quick self-check

- [ ] Were before and after measured the same way?
- [ ] Is the gain larger than the spread between runs?
- [ ] Is the output still the same?
- [ ] Did I stop at the target?

## Changelog
- 1.0.0 — first public version
