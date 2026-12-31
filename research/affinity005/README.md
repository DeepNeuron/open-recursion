# Affinity V — The Geometry of Experiential Memory

**What can a present decision reveal about an experience whose record is gone?**

[Affinity IV](https://github.com/DeepNeuron/open-recursion/pull/461) compared two futures from one starting state. Here we see only the endpoint. In a finite model, we can sometimes identify an episode necessary for a particular choice even when the complete sequence is unrecoverable. The assumed response law does much of the work.

## A decision with two possible pasts

Imagine an agent deciding whether to pay for corroboration. An A event is a discrepancy in one setting. A B event is a chance to apply what the agent has learned in a second setting. The agent keeps three thresholds and no event log. It pays when the offered integer cost is at most the threshold for that setting. The third setting tests transfer to a new case.

Start at (0, 0, 0). A raises the first threshold by one. B raises the second by one and adds the current first threshold to the third. This is a stipulated toy response law. It makes applying a lesson after a discrepancy different from encountering the same discrepancy later.

Suppose the three thresholds are **(3, 3, 7)**. There are exactly two compatible histories. At a transfer cost of five, both agents pay. Remove one event, keep every other event fixed in order and replay from the original starting state.

| Past | Present transfer | Without first A | Without second A | Without third A |
|---|---:|---:|---:|---:|
| A A B B A B | 7 · pay | 4 · skip | 4 · skip | 6 · pay |
| A B A A B B | 7 · pay | 4 · skip | 5 · pay | 5 · pay |

**The first discrepancy was necessary for today's choice. Whether the second was necessary remains undecidable from the policy.** Both histories have identical responses to every current cost in every setting. They also remain identical after any common continuation. A replay that deletes a past event requires access to the earlier state or a valid model of it. These are counterfactual predictions under that model.

There is a geometric interpretation. Draw a path with one downward step for A and one rightward step for B. The number of cells to the right of each downward step is the number of subsequent Bs. The row lengths are (3,3,1) or (3,2,2). The total area is seven in both. A row's length is exactly its deletion effect on the transfer threshold.

## What an inverse can certify

Let a and b be the two local counts and z the transfer threshold from zero. Then z counts ordered A-before-B pairs, including nonadjacent ones. Every integer from 0 to ab occurs. These three statistics are the nontrivial entries of the binary Parikh matrix. The ambiguity of the mapping is established combinatorics. See [Fossé and Richomme (2004)](https://doi.org/10.1016/j.ipl.2004.06.011) and [Salomaa and Yu (2010)](https://doi.org/10.1142/S0129054110007155). We use it to ask which ranked deletions change a specified decision. We make no priority claim.

A historical quantity can be decoded from the complete policy exactly when it agrees across every pair of histories producing that policy. This criterion alone does not compute the possibilities. For A at rank i, put l = i−1 and r = a−i. Its **exact set of possible transfer losses** consists of all integers k satisfying

```math
0 \le k \le b,\qquad (l+1)k \le z \le lb+(r+1)k.
```

Cut the word at this A. There must be k Bs after the cut. The cut contributes (l+1)k pairs crossing into those Bs. The prefix and suffix can independently add any area from zero to l(b−k) and rk respectively. This gives both bounds and a construction for **every** feasible k. Separately feasible row lengths need not coexist in a single path. The j-th B follows this A exactly when j > b−k.

For an observed decision to pay at cost c, this A was necessary for the choice if **every** feasible k satisfies z−k < c. If some do and some do not, abstain. With an unknown inherited transfer offset, subtract k from the true present threshold including that offset. With noisy readings, evaluate each compatible (true threshold, k) pair jointly.

[Memory.lean](Memory.lean) proves the replay identity, threshold equivalence, area realization, the exact deletion theorem (`loss_iff`), forced orders, collision, persistence, the two decision examples and the general decoder criterion. The complete policy assumes access to every natural cost. For a bounded integer threshold one can locate the last accepted cost by binary search. A single choice at cost five would not supply the three thresholds.

## Try to break the inverse

1. **Remove the transfer readout.** Only counts remain. Any ordering with those counts fits.
2. **Allow inherited structure.** AB from zero and BA from an initial transfer of one end in exactly the same state. For (3,3,7), allowing 0, 1 or 2 at birth expands the two histories to eight. BAABAB starts with two units of transfer and loses only two when the first A is removed. It still pays at five.
3. **Allow a one-unit reading error.** Even a perfectly clean observation cannot certify the entire sequence for any history containing both event types. At least one adjacent area exists and is realized by a different word. This is proved for arbitrary lengths in `one_error`. An extreme noisy report outside the clean range can still force a unique sequence.
4. **Change the law.** A third source that sets the transfer threshold directly could mimic the endpoint. The inference requires a justified starting state, known event vocabulary and calibrated dynamics. The absence of an event log is stipulated. We have no evidence here that a human forgot something or that a learned model obeys this law.

## Registered enumeration

[Hypothesis](../../hypotheses/H-9474.yaml) · [Plan](../../prereg/PRE-9474.yaml) · [Record](../../results/RES-9474.yaml) · [Full census](audit.json)

All 8,191 binary words of lengths zero through twelve were considered, including the empty word. In each regime, group distinct histories by feasible observation. The last column instead evaluates the **same 8,191 clean inputs** under each set of assumptions.

| Evidence | Readouts | Unique readouts¹ | Ambiguous with forced order | Ambiguous with exact positive loss² | Clean words uniquely recovered |
|---|---:|---:|---:|---:|---:|
| Both counts and exact transfer | 1,092 | 357 | 735 | 140 | 357 |
| Local counts only | 91 | 25 | 0 | 0 | 25 |
| Unknown initial transfer 0–2 | 1,274 | 207 | 1,063 | 220 | 91 |
| Transfer reading error ±1 | 1,274 | 207 | 1,063 | 220 | 25 |

¹ Only one word is compatible with the readout. ² At least one ranked A has the same strictly positive deletion effect across histories. This need not reverse a particular action. Counts refer to discrete possibilities, with no probabilities attached.

The two uncertainty regimes have identical group sizes up to a shift of one in the reported transfer. On clean inputs their guarantees differ. An inherited offset can only raise the reading. Error can move it either way. The 25 words that remain unique with error are the empty history and the 24 single-type histories.

[Direct replay](audit.py) deletes actual letters and compares their positions. [Inverse inference](memory.py) counts paths by splitting on their last event and uses the cut inequalities for possible losses and orders. All 3,731 regime/readout comparisons agreed. Python checks the finite counts and witnesses. Lean checks the general mathematics separately. Both implementations share authorship. Independent reproduction remains open.

## Reproduce

Use Python 3.12, Lean 4.19.0 Std, Bash and cmp. From the repository root run

```sh
bash research/affinity005/check.sh
python -m pytest tests/test_affinity005.py -q
cd research/affinity005
python memory.py 3 3 7
python memory.py 3 3 7 --mode baseline
python memory.py 3 3 7 --mode error
python memory.py 3 3 --mode local
```

The CLI accepts at most 100 events and returns up to eight examples. Rows index A and columns index B, both one-based. A less-than sign means that A precedes B, a greater-than sign means B comes first, and a question mark leaves both possible. Loss sets are marginal over histories. The full mathematical result has no length cap.
