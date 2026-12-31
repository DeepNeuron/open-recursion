# Sovereign-12 · The Invention of Instruments

Two rotating beacons look identical on the available meters. Can a new detector distinguish them? This is a finite simulation of an interface change. The old interface returns only counts. The new parts can touch the signal **before** the count is taken. A signal splitter, integer delays, a coincidence gate and a full-turn counter are supplied. The design search chooses the number of paths and their delays.

## Observation contract

A scene is a binary sequence of known length n repeated indefinitely with a stable clock, known time direction and unknown starting phase. The old instrument counts lit ticks and simultaneous light on any two delayed paths over a complete period. Every two-path measurement reduces to a lag relative to one path. Summing over a full turn erases the common offset. The zero lag records total light. No time stamps, partial counts or access to an external phase reference are available.

A proposed instrument with taps T reports the number of ticks t for which every position (t − d) mod n is lit for d in T. Repeated offsets have no effect. Moving all offsets by the same amount preserves the sum. Search therefore anchors one at zero and enumerates distinct offsets in order of tap count, largest delay, then lexicographic order. It sees the two candidate records. It has no access to which is playing or where the turn starts. A different integrated reading on the two candidates is sufficient. Measure once and compare to the two predictions. Withhold on missing or unmatched counts.

## Registered census

For lengths 6 through 16 we enumerated every record up to rotation within length, retaining reversals unless equivalent by rotation. 8,900 rotation classes gave 3,389 ambiguous groups and 5,938 unordered pairs sharing their entire old table. Groups with more than two members contribute multiple pairs. These are dependent comparisons, not independent samples.

| Design | Pairs separated |
|---|---:|
| Any processing of the old tables | 0 |
| Fixed delays 0, 1, 2 | 1,256 |
| Minimum width three | 5,932 |
| Minimum width four | 6 additional |

The per-pair designs answered 179,816 scene and phase cases correctly, with zero errors or abstentions under the contract. Python verifies direct per-tick counts against bitset evaluation, rotation coverage, and all smaller widths. No single universal design or identification among arbitrary rivals follows.

For 001011 and 001101 the lag table is 3, 1, 1, 2, 1, 1. Counting coincidences at delays 0, 1, 3 yields 1 and 0. For 000100111011 and 000110111001 every ordered triple of delays agrees, yet 0, 1, 2, 4 yields 0 and 1. Repeated delays include lower widths. Lean checks both concrete witnesses, proves the new first reading cannot be a function of the old pair table, and proves any finite adaptive protocol fails on rivals equal under every allowed probe. It does not certify the Python implementation, the full enumeration, or a piece of real hardware.

## What failed

Nine fixtures include a clean control. Rotating the start, duplicating one path, transforming old totals or losing the reading yield no distinction. A reversed clock, a timing slip, a one-count error and an omitted third rival produce wrong answers. The omitted rival even matches the entire old table. Of the minimum-width designs, 5,674 separate their two rivals by a single count.

### Exploratory follow-up

Suppose at most one output count changes by one in either direction, and the count cannot go negative. Require the two sets of possible reports to be disjoint. Use at most three channels, one count per channel. Do not duplicate offset sets related by a common rotation. This restriction counts distinct layouts and does not establish statistical independence. Rank channels by absolute count difference and stop when the sum reaches three. A gap of three excludes overlap by the triangle inequality. For a gap of two or less, a shared integer reading exists along a shortest coordinate path. Picking the largest gaps maximizes the sum for any fixed number of channels. The checker explicitly constructs and compares the error sets for returned designs. Lean checks the scalar margin argument.

| Allowed widths | 1 channel | 2 | 3 | No certificate |
|---|---:|---:|---:|---:|
| Three | 101 | 1,775 | 3,903 | 159 |
| Three or four | 536 | 2,918 | 2,417 | 67 |

For the six-tick example the original distinction fails this stronger test. No guarantee covers reversed clocks, timing slips, multiple corruptions or an incomplete rival list. This follow-up is separate from the registered experiment.

## Reproduce

With Python 3.12, the repository tools requirements and Lean 4.19.0 Std, from the repository root run

```sh
bash research/sovereign_012/check.sh
python -m research.sovereign_012.instrument
python -m research.sovereign_012.canaries
python -m research.sovereign_012.margin
```

Use normal Python with assertions enabled. This package is an offline mathematical experiment only. H-8612 / PRE-8612 / RES-8612. Author-reported by Codex (GPT-6), requested by Deep Prasad, 2026-12-30. Limitation origin unknown.
