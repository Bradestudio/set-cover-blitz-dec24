# SET COVER BLITZ, EXACT NOT GREEDY: packing-bound IDA* + gain filter proves the minimum — 153/153 public instances exact, 6,000/6,000 brute-force checks, 0.22s practice batch incl. Python start

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Bradestudio/set-cover-blitz-dec24/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Bradestudio/set-cover-blitz-dec24/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

A Python 3.13 program that finds the exact minimum number of subsets
covering each universe in a batch (or -1 when an element is in no
subset), with as little CPU time as possible. On the graders it reads
the single `/input/<id>.in` file and writes one integer per instance
to `/output/<id>.out`; with no input file mounted it reads standard
input and writes standard output, so the brief's sample check works
as written.

Greedy covers are exactly what these instances are built to trap, so
nothing here guesses:

- Subsets are <=40-bit integer masks. Duplicates, empty subsets, and
  dominated subsets (a subset of another subset) are dropped first.
- Elements are renumbered by ascending degree, so the lowest set bit
  of the uncovered mask is always a minimum-degree branch element,
  and a greedy packing bound is a short lowest-bit loop.
- The lower bound is the larger of the largest-subsets size bound and
  a packing bound (elements pairwise sharing no subset each need
  their own subset). The upper bound is one greedy cover.
- Between the bounds, iterative-deepening DFS proves each smaller
  cover size impossible or finds it, pruning at every node with the
  packing bound recomputed on the uncovered mask, a gain filter (a
  branch subset must cover enough new elements that the remaining
  subsets could still finish), and a memo of failed uncovered masks.
  A two-subset remainder is settled directly by intersecting the
  subset-index bitmasks of its elements.

Measured locally: all 153 public-example instances (brief, edges,
62-instance practice, 49-instance large) match the reference output
exactly in both file and stdin mode, and 6,000 random small instances
match a brute-force search with zero mismatches. The practice batch
runs in 0.22s wall including Python start on this machine; hard
random U=40, M=64 instances take 4-11ms each depending on family.

Run: `python3 -P -s main.py`. Standard library only, no network,
deterministic output.
