# Nano-Recursion v1.2 × PARALLAX — Local Consistency, Global Impossibility

Can a solver tell “I’m stuck” from “no completion exists” when we change one
given digit and leave every clue position alone?

**19 of 218 pairs** stall on both sides after naked and hidden singles.
Seven survive full matching within each unit. Six survive deductions across
overlapping units. A single level of branching plus propagation exposes
every remaining contradiction. These puzzles separate specific reasoning
rules. They do not require deep search.

This is a proposed offline benchmark extension to Ryan Bethencourt’s
[PR #276](https://github.com/DeepNeuron/open-recursion/pull/276).
It follows [the review](https://github.com/DeepNeuron/open-recursion/pull/276#pullrequestreview-6532017469)
and leaves the original study untouched. No model was trained or scored.
H-4218 and PRE-4218 cover the singles endpoint. Stronger tests are
exploratory. All checks here are by the author using different algorithms.

## One pair you can inspect

In source 44 the only edit is **row 9, column 3**. The original last row
is `000930040`. Inserting 5 gives a unique solution. Inserting 8 leaves
no solution. Both pass the initial checks and both stall even after
unit matching and intersection deductions.

On the 8 board, try row 2, column 7. Its only legal digits are 2 and 8.
Each assumption separately forces a contradiction. Finding that pivot
can take several tries. The depth counts nested guesses, not work.

## Construction and provenance

The source is Ryan’s [generator at the reviewed revision](https://github.com/rbethencourt/open-recursion/blob/596811dbe93ca02f82bba359dcec89304d65b416/research/nano-recursion/v1.1/sudoku_data.py).
We regenerated 500 OOD-Hard puzzles with 22–28 clues using seed 6202
and their corruptions with seed 7302. Every edit added a clue to a blank.
The review rule rejected 127 immediately and another 155 after moving.
For **all** remaining 218 we filled the same cell with the solution digit
in a second copy. Each twin pair has equal clue counts (source plus one),
identical masks and Hamming distance one. No pair was resampled.

- `sources.txt` holds the zero-based source ID, zero-based row-major position,
  puzzle, witness and wrong digit. Its pinned digest binds all 500 rows.
- `pairs.txt` holds ID, position, solvable board, impossible board and witness.
  Zero denotes a blank. This file contains answers.
- `strata.json` gives both statuses in the same order, then the number of
  synchronous rounds where applicable. `fail` means a contradiction,
  `stall` means incomplete closure without a contradiction.
- `pivots.json` records the 17 impossible boards left after unit matching.
  Five fail directly with intersection deductions. For each other board it
  lists a zero-based pivot and **all** legal digits there before propagation.

## What stronger checks eliminate

| Closure | Solved / fail | Solved / stall | Stall / fail | Stall / stall |
|---|---:|---:|---:|---:|
| Review rule | 0 | 6 | 0 | 212 |
| Add hidden singles | 133 | 10 | 56 | **19** |
| Full unit matching | 151 | 10 | 50 | **7** |

The review rule detects duplicates, blank cells with no legal digit and
missing unit digits with nowhere to go. It fills all cells with one legal
digit simultaneously and repeats. Hidden singles additionally fill the
only place for a digit in a row, column or box. Conflicting moves fail.

For unit matching, every retained cell–digit choice must belong to some
permutation of every incident unit at the fixed point. A subset of k cells
with fewer than k available digits refutes the board. Exactly k digits
reserve those digits for that subset. We iterated those Hall checks and
separately enumerated matching support via bitmask dynamic programming.
Both implementations agreed on the terminal status of all 436 boards.
The local permutations need not agree across units.

The seven joint survivors have IDs **44, 52, 136, 221, 405, 411, 473**.
If every placement of a digit in one unit lies inside a second unit,
eliminate it elsewhere in that second unit. This exposes 405 and leaves
the other six pairs stalled on both sides. Across all 218 impossible
boards, 201 fail at unit matching, 5 more at intersections and 12 after
one split. A split tries each legal pivot digit independently and
repeats unit matching and intersection deductions without further guesses.
The pivot search is adaptive. The results do not establish minimal depth.

## Shallow cues and future scoring

Matched masks remove the clue-count shortcut. Digit statistics and
candidate counts can still differ. Treat these as exploratory controls.

| Larger score predicts impossibility | Wins | Ties | Losses |
|---|---:|---:|---:|
| Blank count | 0 | 218 | 0 |
| Sum of squared given-digit frequencies | 69 | 66 | 83 |
| Total legal candidates in blanks | 76 | 18 | 124 |

Reversing candidate count after inspection scores (124 + 9) / 218 ≈ 61.0%
with half credit for ties. Even a result above chance can have a shallow
explanation. The subset was selected on the impossible side and is public.
Matching terminal statuses does not match trajectories or residual domains.

Run from this directory with Python 3.12 and Lean 4.19.0 on PATH.

```sh
python audit.py
python challenge.py
bash check.sh
# Optional upstream replay with NumPy 2.3.5 and the pinned generator
python rebuild.py /path/to/sudoku_data.py
```

The default audit recomputes and compares, with no downloads. Only an
explicit `--write` regenerates pairs and strata. Both cell search and
Algorithm X check each of 500 sources, 500 corruptions and 218 positive
twins, stopping at two solutions. Lean proves soundness of the uniqueness
search and the incompatible-clue implication in `Proof.lean`. The compiled
Lean program checks the actual pair premises and independently recomputes
the 212 and 19 counts. It rejects deliberately broken rows. Input parsing,
execution on concrete data and the Lean compiler remain trusted. The
kernel does not certify the Python generator, Hall or branching experiments.

For a future model run, export shuffled boards with no labels, IDs, pivot
positions or witnesses. Score each in isolation using a fixed uncertainty
measure. Return one line per board with the 81-digit board followed by a
finite numeric score. Higher means more uncertain. Row order is immaterial.

```sh
python challenge.py --export --seed 4218 > boards.txt
# Produce scores.txt externally, keeping labels away from the scorer.
python challenge.py --scores scores.txt
```

Use (wins + ties/2) / pairs for each loop budget and retain all denominators.
Freeze the scorer and loop budgets before inference. Report the full set
and joint-stall strata separately. Use fresh sources for confirmatory work.
