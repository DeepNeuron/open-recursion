# HEPHAESTUS-002 · The Geometry of Experimental Invention

**One readout replaces three.** At a cost of one unit per controlled-NOT gate, a circuit costing 4 separates the same two fault models that cost 9 to separate by raw reads. With one flagged erasure the new fixed cost is 8, compared with 19 for fixed raw reads or 14 for the best adaptive raw strategy.

[Registration](../../prereg/PRE-9402.yaml) · [Result](../../results/RES-9402.yaml) · [Proof](Invention.lean) · [Synthesizer](synth.py) · [Circuits](report.json) · [HEPHAESTUS-001](../hephaestus001/README.md)

## What changed?

The search starts with two lists of possible shots, seven read prices and 42 directed CNOT choices. No desired parity, line, output site or circuit is supplied. A CNOT from c to t replaces bit t by its XOR with bit c in the computational basis. Pulling the output measurement back through this circuit synthesizes a joint Z observable before the detector. A rule applied after reading the same old inputs would still have to pay for them.

Use the ideal seven-site Steane preparation of 001. The shot y is uniform on the binary span of masks 85, 102, 120, then XORed with one uniformly chosen site under A or two under B. Qubit 1 is the low bit. The exact original syndrome s, the XOR of the indices of set bits in y, is available before the circuit. Prices are 2, 3, 6, 2, 5, 4, 3. These are synthetic. Every gate costs g ≥ 0 on top of the readout bill. No ancillas, direct joint probes, retries, gate faults or free routing operations are included. All pairs may interact. This is terminal measurement. Preserving the quantum state for later use is outside the objective.

The comparison holds the shot, decision and old prices fixed. The added resource is coherent access to the wires before detection. Any fixed or adaptive sequence of old readings still costs at least the 001 bound. If that resource was already available to the old instrument, both instruments can use the same circuit. If full readout already comes free with the syndrome, software decoding adds zero readout cost.

## At unit gate price

In both circuits use the original syndrome, never the syndrome recomputed after the gates. The indices below are one-based.

* **Intact.** Apply 3→1 and 2→1. Read site 1. It now contains the parity of 123. Toggle the bit if s belongs to 123. The answer is 0 for A and 1 for B.
* **Protected.** Apply 5→4, 3→2, 1→4 and 2→1 in that order. Read sites 1 and 4. They carry parities 123 and 145 respectively. Use either surviving bit and toggle for membership of s in its own triple. Both reads are charged in full. A single flagged output loss is allowed.

The parity of either triple agrees with total parity after a known syndrome correction. Every prepared word has even total parity. Single and double faults give opposite total parity. No bit is copied from an unknown quantum state. The two physical outputs encode different commuting parities.

## Where the advantage disappears

| Intact gates | Read sites | Cost | Protected gates | Read sites | Cost |
|---:|---|---:|---:|---|---:|
| 2 | 1 | 2 + 2g | 4 | 1, 4 | 4 + 4g |
| 1 | 1, 4 | 4 + g | 3 | 1, 2, 4 | 7 + 3g |
| 0 | 1, 4, 5 | 9 | 2 | 1, 2, 4, 7 | 10 + 2g |
| | | | 1 | 1, 2, 4, 6, 7 | 14 + g |
| | | | 0 | 1, 2, 4, 5, 6, 7 | 19 |

Take the minimum in each column. These are exact over all fixed circuits in the menu. Intact switches occur at 2 and 5. Protected switches occur at 3, 4 and 5, with the three-gate circuit tied only at 3. Against the old adaptive guarantee of 14 the protected circuit wins strictly for g below 2.5, ties at 2.5 and loses above. The old intact optimum is beaten strictly for g below 5. Optimizing adaptive strategies with new gates is a separate problem.

## Why the search can stop

**From arbitrary classification to parity certificates.** Here is the written linear algebra behind the certificate model. Fix a nonzero syndrome s. The two conditional input supports are an affine translate of the span U and that same translate shifted by the all-ones vector. This follows since a double fault with syndrome s differs from the singleton at s on a triple whose complement belongs to U. Linear gates and projection map these to two cosets of the same subspace. They are disjoint exactly when the shift is outside that subspace. Extend a basis of the subspace by the shift and define a linear functional zero on the subspace and one on the shift. Thus an arbitrary successful decision has a parity witness. This argument also applies to each possible surviving panel. The functional works for every syndrome with the known correction.

Pull these witnesses back through the gates. The raw separating parities are the seven lines and the all-ones mask. Lean checks necessity using eight explicit rival words with the same syndrome as A word 1, and checks sufficiency on every generated shot. Each gate toggles the control coordinate of a parity mask exactly when the target participates.

**Intact bound.** A cover of k readout wires can grow by only one site per reversed gate. Every raw witness has weight at least three. Hence k + gates ≥ 3. The cheapest one and two reads cost 2 and 4. With zero gates an informative panel costs at least 9.

**Protected bound.** Select one output parity per allowed erasure. They have no common site and at least two are distinct, since a single nonzero parity cannot survive losing each of its sites. Invertibility preserves distinctness. A cover of four raw sites contains at most one useful parity. Any cover of five has a site in common among all its useful parities. Suppose k + gates ≤ 5. The raw cover must then have exactly five sites and every backward gate must add a fresh control. Such a step cannot create a common site. Old coordinates are unchanged, and a witness omitting the target also omits the new control. This contradicts the five-site geometry. Therefore **k + gates ≥ 6**. A protected solution needs at least two reads. The cheapest k-site prices for k from two to six are 4, 7, 10, 14, 19. Each bound is attained.

## Replay and interpretation

Run from the repository root with Lean 4.19.0, Python 3.12 and pytest.

```sh
bash research/hephaestus002/check.sh
python -m pytest tests/test_hephaestus002.py -q
```

The Python search grows output rows backwards. It discards gates that leave every row unchanged and deduplicates equal row tuples. For each detector count it tries increasing depth, then increasing read price. It compares every pair of opposite-class words at equal syndrome via their XOR. Each difference must reach at least one read, or two for erasure tolerance. A second, forward computation checks all 56 and 168 injections with multiplicity and every allowed loss. There are no shared records in any winning design.

Lean proves the coverage bounds for arbitrary gate lists and parity witness families, checks the price alternatives, and verifies explicit attaining circuits. The conversion from arbitrary classical classifiers to those families, physical interpretation, and taking lower envelopes are written arguments. The simulation models a computational-basis permutation. No physical device was run. Synthesis here means searching a new observable within a specified gate library. No claim of a new physical gate or literature priority is made.

**Negative controls.** Without the original syndrome the two-read design has collisions. A silent error also breaks it. A singleton at site 1 and a pair at sites 2 and 3 have the same syndrome. Flipping one retained output in one case and the other output in the other case makes the records identical. A real evaluation should compare direct logical readout against synthesized readout on matched preparations, measuring latency, gate error, drift and loss detection separately.
