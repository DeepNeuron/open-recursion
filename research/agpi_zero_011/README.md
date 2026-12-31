# AGPI-Zero 011 — The Geometry of Externalized Intelligence

**Can selection discover a way of leaving a message?** In 26 of 32 populations, a writer and a reader acquired a shared four-event code. The writer can disappear and the reader can still identify the event through any one known occlusion. No mapping between events and objects was supplied.

This is a minimal form of external notation. The experiment supplies persistent objects, ordered positions, discrete events, a common reset, a chance to manipulate the objects and a later task. It cannot establish spontaneous invention of language, grammar, intention to communicate or open-ended writing.

[Plan](../../prereg/PRE-8470.yaml) · [Result](../../results/RES-8470.yaml) · [Tables and selection](traces.py) · [Proofs](Writing.lean)

## A site with three movable objects

Imagine three stones in a row. Each can sit on either side of a groove. A fresh site starts at 000. One of four equally likely events occurs. A writer may move any subset of stones. After the writer leaves, a cover hides one randomly selected position. The reader sees which position is covered and the remaining two values. The event itself is gone.

[010](https://github.com/DeepNeuron/open-recursion/pull/453) studied capacity investment and recovery with surviving evidence. Here we ask whether creating that evidence pays. We run two separate tests.

1. **Economics.** A system can install zero, one or two private bits and independently commit to inspecting the site or ignoring it. With no inspection those bits are its only event-dependent information. For the twelve equally weighted event-cover rows, charge per row 4 per installed bit, 1 per stone moved, 1 for inspection and 1 for processing if inspecting, and 40 for an incorrect answer. Private contents can depend on the event. Capacity, inspection mode, and conventions are fixed across events. The control drops the price per private bit to 1.
2. **Discovery.** In the public-only setting we supply inspection and remove the private channel. Selection must find both tables jointly. This tests emergence of a convention given an available channel. It does not test whether populations evolve the choice of channel.

## Costs and conventions

| Private bits | Inspect | Cost at price 4 | Cost at price 1 | Minimizing writers within row |
|---:|:---:|---:|---:|---:|
| 0 | No | 360 | 360 | 1 |
| 0 | Yes | **42** | 42 | 48 |
| 1 | No | 288 | 252 | 14 |
| 1 | Yes | 81 | 45 | 48 |
| 2 | No | 96 | **24** | 24 |
| 2 | Yes | 120 | 48 | 24 |

For fixed marks and private labels, the best decoder gets one event right per distinct observation for each cover. The forward search groups equivalent private labelings and counts every labeling. An independent implementation checks the six optima directly, then constructs all perfect public codes by requiring that any two marks differ in at least two places.

At price 4, inspection costs 24 and one error would add 40. Perfect public decoding requires all four visible patterns under every cover. Each stone moves for exactly two of the four events. Thus six moves counted across three covers add 18, giving **42**. Private storage alone costs 96 for perfect recall. Lower its price to 1 and keeping two private bits wins at 24. Prices are synthetic. Reader and writer table complexity, site construction and reset are unpriced.

All 48 perfect public conventions use either the four even-parity patterns or the four odd-parity patterns, assigned to events in any of 24 orders. Half include 000 as a valid message. Without a trusted episode boundary, silence and an untouched site can be confused.

## Did selection find one?

A genome has four entries choosing arbitrary moves 0–7 and twelve reader entries predicting 0–3. The reader index is four times the hidden coordinate plus the two visible bits packed in order, starting with the least significant bit. For each seed 0–31 draw 64 independent uniform genomes. For 100 generations keep one elite and fill 63 places by size-three tournaments with replacement and a single uniformly selected entry changed to a different legal value. First wins ties. Neutral runs tie all parental ranks. Both arms evaluate actual final champions. The optimizer used to calculate the cost frontier is never called to repair these genomes.

| Final champion | Selected | Neutral |
|---|---:|---:|
| Perfect, loss 42 | 26 | 0 |
| One error | 1 | 0 |
| Two errors | 5 | 0 |
| At least three errors | 0 | 32 |

Selected seeds 4, 7, 9, 20, 26 and 27 missed. Winners used 21 distinct conventions, with 13 of 26 using a blank. These are final best individuals, not population fixation. The same twelve rows are scored throughout. The outcomes measure finite search, with no train/test generalization claim.

### A real selected example

Seed 0 left these marks, displayed with the highest bit on the left. Hide the middle stone. The reader can still distinguish the four visible pairs.

| Event | Site | Visible |
|:---:|:---:|:---:|
| A | 111 | 11 |
| B | 100 | 10 |
| C | 010 | 00 |
| D | 001 | 01 |

The same mechanism that makes this code efficient creates a failure. Every visible pair is already meaningful. A damaged pair never looks invalid.

## Causal and transfer tests

| Intervention | Result |
|---|---|
| Reset every trace to blank | 144/576 correct |
| Replace a trace with another event's trace | 1,728/1,728 answers follow the donor |
| Flip either visible bit | 0/1,152 correct |
| Cover two stones, refit the best reader | 288/576 correct |
| Pair all 48 conventions with all 48 readers | Only the 48 identical pairings are perfect |

These counts exhaust the menus. They are not independent statistical samples. In an exploratory cross-seed check only **10/650** ordered pairings of different successful lineages were perfect. Overall accuracy was 1,838/7,800. A convention shared by one lineage need not be readable by another.

**Fresh reader.** Supply a known alphabet of four events and the guarantee that each projection is lossless. Give a new reader labeled intact marks. For every withheld query we enumerate compatible conventions. With zero, one, two and three distinct examples there are respectively four, three, two and one possible answers. After two examples, exchanging the two unseen labels preserves the demonstrations. After three, the last label follows by exclusion. This is a weak test of generalization when every query is known to be novel.

The exploratory mixed test removes the novelty flag. A fresh reader projects each example through the current cover, returns a matching label if possible and otherwise chooses the first unused label. It gets 25%, 50%, 75% and 100% with zero through three examples. At three it answers 1,728 familiar and 576 novel cases correctly. This decoder is hand-designed. The joint selection test above is where the readout evolves.

## What was checked

From the repository root with Python 3.12, Lean 4.19.0 Std and pytest, run

```sh
bash research/agpi_zero_011/check.sh
python -m pytest -q tests/test_agpi_zero_011.py
```

[report.json](report.json) records all optima in the public channel, attacks and champions ordered by seed as table digits, loss and wrong rows. [followup.json](followup.json) records cross-seed hits per twelve rows and mixed-reader counts as correct, total, familiar correct and novel correct. The independent script also checks all champion scores and the economics. Both implementations share an author. External reproduction remains pending.

Lean verifies the price-4 lower bound and necessity, the price-1 switch, attaining witnesses, the one-visible-bit limit, donor substitution, three-example decoding, two-example ambiguity up to label order and damage to any visible pair. Enumeration counts and population outcomes are computational. The proof uses arbitrary readout functions with typed inputs, with no model training or external data.
