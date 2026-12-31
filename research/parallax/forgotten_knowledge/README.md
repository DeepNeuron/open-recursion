# PARALLAX XXI — The Option Value of Forgotten Knowledge

Eight specimens carry two old marks. Nobody remembers what either mark meant. Both marks split the specimens four against four. Does the curator have a reason to pay for preservation?

**Yes, sometimes.** Ask how many specimens share both marks. If the overlap is one, the joint groups have sizes 1, 3, 3 and 1. If the overlap is two, all four groups have size 2. That difference alone decides which pair earns its storage cost under the contract below.

[Registration](../../../prereg/PRE-6841.yaml) · [Results](../../../results/RES-6841.yaml) · [Selector](choose.py) · [Counts](counts.json) · [Replay](check.sh)

[XX](https://github.com/DeepNeuron/open-recursion/pull/463) separated the loss of an old distinction from the expiration of its use. Here the old meaning stays lost. Unlike [IV](../identity_option/), we make no guess about which particular future task is likely. Unlike [AGPI-Zero 008](../../agpi_zero_008/), success need not mean answering every case perfectly. The curator is buying a guaranteed reduction in future errors.

## What each generation knows

1. **Today.** The marks have no use in the current task. The curator can compare marks but cannot translate them. Choose up to three existing columns and pay one credit each. No recoding, no future answers and no free specimen identifier.
2. **Handoff.** Under the loss stress test, any one column can disappear. The successor knows which columns remain and can match their labels to calibration records.
3. **Tomorrow.** A task assigns one correct binary action to each of the eight equally weighted cases. In the main comparison four cases need each action. Calibration supplies cell-level action counts, or equivalently enough information to choose a common action for each cell. At decision time only the retained marks identify a case's group. Neither the within-group identity nor the answer is supplied. A separate experiment limits calibration to a short message.

A cell is a set of cases with the same surviving marks. Our score awards two credits per error avoided relative to the best constant action, minus the original cost. Take the worst score over every admissible task and loss. A positive score pays for preservation even under the least favourable assignment. Zero gross guarantee does not mean zero utility on every task.

## The exact price of a distinction

Let cell sizes be nᵢ and let m be the smaller of the two class counts. With calibrated action choices, the **largest possible number of mistakes** is

    min(m, Σ floor(nᵢ / 2)).

A reader who uses the majority action in each cell loses at most half of that cell, rounded down. It also loses at most m cases in total. Both bounds are sharp together. If the minority fits below the half marks, spread it among cells without ever exceeding half. Otherwise fill to the half marks and distribute the excess one by one among odd cells. Each such cell can absorb one more without changing its error. [Value.lean](Value.lean) constructs the allocations and proves the optimum over cell policies.

Subtract this worst error from m. **For a balanced task, guaranteed errors avoided equal half the number of odd cells.** In our pricing, the gross credit value is the number of odd cells. This requires no information about which cases will need which action.

| Archive | Cell sizes | Worst errors | Guaranteed net |
| --- | --- | ---: | ---: |
| Nothing | 8 | 4 | 0 |
| Either mark by itself | 4, 4 | 4 | −1 |
| Pair with two shared positives | 2, 2, 2, 2 | 4 | −2 |
| Pair with one shared positive | 1, 1, 3, 3 | 2 | +2 |

With the last pair, only the two triples can incur a mistake, at most one apiece. With four pairs an adversary can put one of each class in every pair. The labels have equal storage costs and the same individual frequencies. The difference comes from how the marks intersect. Reversing an entire column just renames the cells.

## How much understanding must return?

The guarantee changes when the future reader gets less help.

- **No teacher.** For every fixed decoder, a balanced target and its complement make its two error counts sum to eight. At least one produces four or more errors.
- **One later bit.** Precommit to predicting one inside a single odd cell and zero outside, or the reverse. These policies have complementary errors. Neither can tie at four because of parity. A teacher who knows which is better can save at least one mistake. Without odd cells no menu can guarantee a strict gain.
- **Full value on 1, 1, 3, 3.** Six possible instructions suffice. Each says which two cells should receive action one. All six are necessary. For each pair there is a balanced target with a one-vote majority for action one in exactly those two cells. Only the matching policy achieves two errors on that target. Six choices can be sent in three fixed-width bits with a common codebook.

[Teaching.lean](Teaching.lean) also proves a supplementary upper bound for **any** even population with a balanced target. With just two precommitted policies, even unrelated ones, no teacher can guarantee saving two mistakes. Put roughly half the positives inside the first policy's yes region and the rest outside so its error differs from half by at most one. Complement the target if needed to make the second policy no better than chance. Thus one bit covers the two-mark price exactly, with no surplus. [Calibration.lean](Calibration.lean) checks the six-instruction threshold.

## A fragile optimum

With three marks, the archive best suited to perfect preservation can be a poor choice under loss.

| Retained masks | Guaranteed net intact | Guaranteed net after up to one loss |
| --- | ---: | ---: |
| 15, 51, 85 | +5 | −3 |
| 15, 23, 27 | +1 | +1 |

The first triple separates all eight cases. Every pair left by an erasure has four even cells. The second triple leaves odd cells after *every* single erasure. Its third mark earns its place as insurance. The advantage vanishes if all marks can fail together. These examples are kernel-checked in [Replay.lean](Replay.lean).

## Exhaustive audit

There are 35 four-against-four columns up to reversing their labels. We fix case 7 to zero and use bit i of each decimal mask for case i. [Python](enumerate_tasks.py) scores all 256 targets after each of 7,176 choices, for 1,837,056 archive/target combinations. Lean computes the bound from the partitions. The two methods agree at all five minority counts and both balanced erasure budgets.

| Marks | Choices | Net wins / ties / losses intact | Net wins / ties / losses with one possible erasure |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 0 / 1 / 0 | 0 / 1 / 0 |
| 1 | 35 | 0 / 0 / 35 | 0 / 0 / 35 |
| 2 | 595 | 280 / 0 / 315 | 0 / 0 / 595 |
| 3 | 6,545 | 6,440 / 0 / 105 | 560 / 0 / 5,985 |

In 840 triples every proper subset has zero guaranteed gross gain and the full triple answers every task perfectly. None of these wins under a possible erasure. We also exhaust all 65,535 nonempty menus of 16 policies for each of the two pair profiles. For the odd profile exactly four two-policy menus secure a strict gain and one six-policy menu secures the full gain. For the even profile no menu earns a strict gain. These are synthetic counts, independently implemented by the same author and pending external reproduction.

## Attacks on the assumptions

- If a constant task is admissible, the best constant already makes zero errors. No positive cost can be defended by a uniform strict improvement over all tasks.
- If the future reader cannot align marks, a reversed convention can turn an exact policy into eight mistakes. The old words can be lost, but the ability to match labels across calibration and use matters.
- Under unequal weights, let both singletons be positive with weight one. In each triple give the sole positive weight two and the negatives weight one each. Both the calibrated constant and cell policies lose weight four despite four positive cases.
- If unrestricted recoding is free, a single mark can isolate one specimen and guarantee one saved error. The theorem prices the resulting partition. It gives no special status to inherited material over equally useful alternatives.

Nothing here proves that the custodian knows the lost concept, predicts the probability of future use or can obtain an interpreter for free. The positive result needs the task constraints and a path to calibration.

## Reproduce and choose

From the repository root with Lean 4.19.0, Std and Python 3.12, run

```sh
bash research/parallax/forgotten_knowledge/check.sh
python -m pytest tests/test_parallax_forgotten_knowledge.py -q
cd research/parallax/forgotten_knowledge
python choose.py 15 23 27 51 85
python choose.py 15 23 27 51 85 --loss 1
python choose.py 15 23 27 51 85 --minority 0
```

The selector reads no target assignments. It prints every maximizing choice, including the empty one when appropriate, and one worst surviving subset. Each replay row ends in five worst error counts for m = 0 through 4 and the two balanced gross gains in mistakes saved. Any leading numbers are retained masks.
