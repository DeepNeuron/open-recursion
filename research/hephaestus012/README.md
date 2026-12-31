# HEPHAESTUS-012 · The Geometry of Generative Inheritance

**Can selection favor a rule for constructing new questions?** In this synthetic experiment, yes. Eight equivalent recipes win among 512. Every winner builds five correct binary distinctions that never affected selection. At the registered construction fee, the advantage over the best two stored questions begins when the ancestral measurement becomes obsolete in more than half of generations.

[Registration](../../prereg/PRE-9412.yaml) · [Results](../../results/RES-9412.yaml) · [Search](generate.py) · [Report](report.json) · [Normative agency](NormativeAgency.md) · [Replay](check.sh)

## The experiment

[011](https://github.com/DeepNeuron/open-recursion/pull/464) asked which familiar channel a descendant should probe. Here a question is a binary partition of sixteen possible four-wire inputs. Reversing yes and no leaves the same partition. All four wires are accessible inside a configurable sensor. On a fresh input the decision maker gets one bit from that sensor. Reading all four separately is outside the comparison.

Each generation faces one task. The rewarded action is one when an odd number of wires in a hidden nonempty subset are high. With probability 1−r the subset is one uniform wire. With probability r it is a uniform pair. On pair tasks each raw wire agrees with the target on exactly eight of sixteen inputs. The primary setting is r = 3/4.

Both competitors see the rewarded action at zero and after turning on each wire individually. They must configure their readout **before** the fresh input. The test distribution is uniform over all inputs. The sixteen rows give an exact expectation, including the five calibration settings. Transfer is across tasks.

- **Fixed library.** Inherit all four raw questions and two arbitrary four-input Boolean questions. After calibration, choose any one and any decoder for free. We grant the best choice even if it would require knowing the full target.
- **Constructor.** Inherit a starting bit and two binary truth tables. Scan the wires in order. When the corresponding calibration action matches the baseline, connect the first gate to the accumulator and wire. Otherwise connect the second. Orient the final bit to match baseline at zero. Each generation pays two payoff units, including on ancestral tasks.

The experimenter supplies the wiring mechanism, the calibration protocol and a task family where the examples identify the relevant subset. The search supplies the actual gates. Neither the selected gate combination nor the finished questions are handed to the search. Calibration costs are shared and omitted. The construction fee is synthetic.

## What selection preserves

Each type earns 16 plus its expected number of correct actions out of 16, less its fee. There is no explicit reward for novelty. Each update multiplies type shares by expected fitness and normalizes. Half the initial mass is on the strongest library, half uniform over all recipes. This is deterministic selection on standing variation. The constructed sensor is rebuilt each generation.

A representative winner starts at zero. It ignores a wire whose calibration outcome stayed the same and toggles its accumulator on a high input from a wire whose outcome changed. This computes parity on the relevant wires. The other seven recipes differ in initial state or fixed inversions canceled by baseline orientation. They implement the same input-output rule.

The competition uses only four single-wire and six pair tasks. Freeze all maximizers before evaluating all four triples and the four-wire task. Every winner achieves 80/80 on the five reserved tasks. All five partitions are distinct from the ten selection targets, even up to complement. This establishes compositional transfer within the supplied family. It does not exclude an equivalent precomputed lookup table.

| Regime | Best constructor | Best fixed library |
|---|---:|---:|
| No shifts, fee 2 | 30 | 32 |
| Half shifts, fee 2 | 30 | 30 |
| Three quarters shifts, fee 2 | 30 | 29 |
| Three quarters shifts, fee 7 | 25 | 29 |
| All six pair questions preinstalled, fee 2, three quarters shifts | 30 | 32 |

**Initially the constructor class shrinks.** The eight winning recipes begin at 0.78125% of the population. Most recipes lose. After ten updates all constructors together hold 9.58%, down from 50%. At update 100 they hold 31.68%, and by 500 they exceed 99.999%. A winning recipe's odds relative to the library grow by 30/29 per update. These frequencies depend on initialization and proportional selection. There is no mutation or guarantee against extinction in finite populations.

## Why two arbitrary questions cannot win

Fixing polarity at input zero leaves 32,768 binary partitions, including the trivial one. [Python](generate.py) groups these by their six pair-task scores into 321 profiles. Searching unordered pairs with repetition represents 536,887,296 libraries. Of these, 6,136 attain 72 correct decisions out of 96. The raw questions and constant decoders earn eight per task, already guaranteed by choosing the better polarity.

[Library.lean](Library.lean) gives a second certificate. Assign each pair task to one question with sign +1 or −1 for its decoder and zero for unused tasks. Write each truth value as a sign. For a fixed input, the sum of signed target values multiplied by the question's sign counts correct minus incorrect. Its absolute value before multiplication bounds the best possible contribution. Summing over inputs bounds any question, including nonlinear ones.

| Tasks assigned to one question | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maximum correct minus incorrect | 0 | 16 | 16 | 24 | 32 | 32 | 32 |

Lean checks the upper bounds over all 729 signed assignments and proves the combined surplus is at most 48. Tables 960 and 22122 attain it, with bit x encoding the response at input x. Thus at most (96+48)/2 = 72 responses are correct. The optimal fixed fitness is 32−4r. A perfect constructor costs c and earns 32−c. **Construction wins exactly when 4r > c** under these resource assumptions.

## Where the claim fails

- Drop the parity assumption. Take the pair on wires A and B and flip the rewarded action on every input with at least two high wires. Calibration remains identical. All winners now score only 5/16. Five examples alone cannot specify an arbitrary Boolean target.
- Supply enough fixed questions, allow free access to all raw bits, or allow an unrestricted precompiled mapping from calibration to sensor. The representational advantage disappears. A finite constructor can itself be tabulated. This is a repertoire comparison, not a matched hardware-area or description-length theorem.
- The experiment assigns the objective. Constructing a measurement appropriate to it establishes no authority to set that objective.

Run `bash research/hephaestus012/check.sh` with Lean 4.19.0 Std, Python 3.12 and repository test requirements. [Generate.lean](Generate.lean) checks the perfect recipe list, transfer, obsolete raw readouts, calibration failure, registered threshold, odds inequality and priority comparison. The reduction from fitness to perfect fit, interpretation of signed assignments, population frequencies and biological limitations are outside the Lean proofs. [Tests](../../tests/test_hephaestus012.py) include bit-parallel and scalar evaluations. Same-author checks only. No physical or organism experiments.
