# HEPHAESTUS-005 · The Geometry of Trustworthy Origins

**Can a measurement build its own check when building the check can also go wrong?** Yes in this model, provided the first operation spreads a difference farther than a single failure can reach. With ordinary two-wire gates alone the task is impossible, even with unlimited blank wires.

The search produced a six-layer instrument that starts with seven data bits, two fallible blank bits and **no syndrome**. Replacing each three-wire interaction with two ordinary gates gives the same answer on every clean input. The substitution introduces 1,568 wrong acceptances under the single-event test.

[Registration](../../prereg/PRE-9405.yaml) · [Result](../../results/RES-9405.yaml) · [Search](origin.py) · [Counts](report.json) · [Replay](check.sh)

## What is being measured?

Use the [001 preparation](../hephaestus001/README.md). Start with a uniform binary combination of masks 85, 102 and 120. Flip one site for cause A or two distinct sites for B. Site 1 is the low bit. Each preparation has even parity, so the resulting word has odd parity for A and even parity for B. There are 56 A and 168 B injections counting multiplicity.

[004](https://github.com/DeepNeuron/open-recursion/pull/421) used a separate source syndrome. Here the instrument must construct redundancy from the data itself. It must accept every clean shot correctly and raise an alarm whenever a permitted failure changes the delivered record. A fault leaving the record intact cannot be distinguished from clean operation. The instrument has one shot, no intermediate reads or resets, fixed gates on distinct wires, any number of zero-initialized helpers and one final subset of distinct reads. Classical decoding is exact.

Allow **at most one event** per shot. One helper may start at one, one read may flip, or a gate may flip any one or two of its own bits after its ideal action. A CNOT adds its control into one target. An atomic three-wire operation adds its control into two targets simultaneously. All additions are XOR. Thus every wire of the atomic operation can fail, including its control, but a single event cannot flip all three together.

This is a model of computational-basis bits. It makes no claim about arbitrary quantum states, phase errors, real gate calibration or a physical implementation of the atomic primitive. An error before first contact can still substitute a valid input. The original shot and the bound on fault spread are the remaining assumptions.

## The decisive experiment

Start from a singleton at site 2. Gate one acts on sites 1, 8 and 9. Its clean outputs there are 000. On the competing pair at sites 1 and 2, they would be 111. No permitted failure at this gate can bridge the gap.

Now implement the same noiseless map with 1→8 followed by 1→9. On the singleton, flip both outputs of 1→8. The next gate faithfully propagates the corrupted control. The three bits are now 111, and **the entire state equals the clean pair**. No later check can tell the difference.

| Implementation | Clean correct | Alarms | Unchanged after fault | Wrong acceptances |
|---|---:|---:|---:|---:|
| Atomic, up to two outputs flipped | 224 | 13,216 | 1,344 | **0** |
| Two CNOTs per atomic gate, same failure rule | 224 | 11,648 | 1,344 | **1,568** |
| Atomic, also allow all three to flip | 224 | 13,216 | 1,344 | **1,568** |

The first two rows each test 65 single events per injection. The third adds seven triple flips. These are exhaustive pattern counts. Physical probabilities would require a model of how frequently the events occur.

## Constructing the check

Maintain three groups of live wires. Start with helpers 8 and 9 in separate groups and an empty third group. A new data site joins one group as control and toggles a live target in each other group. Each group parity gains the new bit. Within a group a CNOT can combine two live wires by retiring its control from further use. This preserves the group parity.

Every active wire stays in its group and only fresh data controls an interaction across groups. An error on one active wire can therefore change only that group's final parity. The two bad outputs of an atomic operation affect two groups at most. A failure internal to a reduction affects at most one. The same holds for helper and terminal read flips. Each final group returns the parity of the original input on a clean run.

| Layer | Simultaneous operations |
|---|---|
| 1 | 1→(8,9) |
| 2 | 2→(8,9) |
| 3 | 3→(9,2), 4→(8,1) |
| 4 | 5→(3,9), 6→(8,4), 2→1 |
| 5 | 7→(3,5), 9→4, 6→1 |
| 6 | 3→8, 7→4, 5→1 |

Read 8, 4 and 1. Report A on 111, B on 000 and abstain otherwise. Even correction is impossible for these records. A singleton with a bad helper 8 and a pair with outputs 1 and 9 flipped at the first gate both give 011.

The [synthesizer](origin.py) searches by breadth first over the number of unseen sites and three live group sizes. A layer may grow and reduce groups together on disjoint wires. Wire identity does not constrain future moves in the all-to-all menu. Keep a cheapest read in each group. The first site must join the empty group, so all three groups have a two-unit read available.

## Why the price is minimal

We charge one to prepare each helper and one per gate target. Data reads cost 2, 3, 6, 2, 5, 4, 3. A helper read costs two. The winner spends 2 on preparation, 14 on first contacts, 6 on reductions and 6 on reads, totaling **28 synthetic units**. The lower bound below covers arbitrary fixed circuits in this menu, including circuits outside the group construction.

1. **Every site needs its own three-wire first contact.** For any site j take the zero preparation and choose a singleton at some other i versus a pair at i and j. They differ only at j. If j is untouched, a read flip or an omitted read makes them collide. If first touched as a target, a target flip suffices. If first touched as a CNOT control, flipping both outputs suffices. Thus j must first control an atomic operation, and neither target can be fresh data. The first such gate requires two helpers.
2. **At least three reads.** For k reads, associate to each wire at a cut its k-bit terminal effect, the XOR shift from flipping that wire. The suffix is linear. Just after a first contact let the three effects be p, q, r. The competing clean input differs by p XOR q XOR r. It must differ from zero and every permitted single or pair shift. Otherwise a clean verdict for one cause would be wrong for the other. Equivalently p, q, r are linearly independent, requiring k ≥ 3.
3. **Count live effects backwards.** A wire is live here if its terminal effect is nonzero. Undoing a gate updates only its control column by XOR with the target columns. A first contact keeps all three live by step 2. Any other gate adds at most one live wire. Immediately before the first data contact all seven inputs have nonzero effects by the singleton/pair witnesses. Both helper targets are also live. Reversing from k terminal reads to at least nine live wires therefore costs at least 14 + 9 − k target charges. Including preparations and reads gives at least 2 + 14 + 9 − k + 2k = 25 + k ≥ 28. Earlier helper operations can only add cost.
4. **Depth at this price.** Equality requires two helpers, three reads, seven atomic first contacts and six CNOTs. Every gate uses at least two already available wires. Starting from two helpers a disjoint layer can at most add half the current count rounded down, up to nine available wires. Even keeping retired wires, the first five layers can contain at most 1 + 1 + 2 + 3 + 4 = 11 gates. Thirteen require at least six layers.

## How to check it

Run `bash research/hephaestus005/check.sh` from the repository root with Lean 4.19.0, Python 3.12 and repository test requirements installed.

- [Contact.lean](Contact.lean) proves the two-wire impossibility for arbitrary local deterministic binary gates and arbitrary extra wires. It proves the nonzero and read-count implications of the shift constraint, then the price inequality for the reverse-count certificate. The mapping from an arbitrary admissible circuit to that certificate and the depth argument are written above.
- [Origin.lean](Origin.lean) checks the winner's layer disjointness, price, clean answers, equivalence on all 128 inputs, linear propagation and fault-effect tables. [Tests](../../tests/test_hephaestus005.py) independently propagate effects backwards, verify layer legality and exhibit collisions. The replay compares the complete Python report byte for byte.
- Same-author verification awaits independent reproduction. No hardware was operated. The next measurement to seek on a device is how often the three outputs of an intended atomic operation flip together, especially through a fault inside its implementation.
