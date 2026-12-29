---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
---

# PARALLAX-MATH-001 · Constructive Butterfly Bijection

Given a set of bit strings, match each to a distinct destination in the
same set. Some bits must change for each source. In each column the number
of unchanged bits cannot exceed the boundary in that direction.
[The exact conditions and proofs](PROOF.md) explain why requiring every
subface of a wing matters. This is a proposed answer to the construction
question in §9.5 of [Turturean's paper](https://arxiv.org/abs/2611.09773).
Theorem 3.1 itself is already known.

The walk starts at the identity, handles collisions and stores reversible
steps. For the example below the output is the cycle
000 → 001 → 011 → 111 → 000. The second and third vertices must flip
the middle and high bits respectively. Each column keeps exactly two bits.

```python
from butterfly import construct

# Keys are vertices. Each value is the mask of required changes.
permutation, steps = construct(3, {0: 0, 1: 2, 3: 4, 7: 0}, audit=True)
assert permutation == {0: 1, 1: 3, 3: 7, 7: 0}
assert steps == 333
```

## What is checked

| Claim | How it was checked |
| --- | --- |
| Every admissible instance has a witness | [Parity proof](Butterfly.lean) using [finite sums](Accounting.lean). No assumption of PSI's theorem or its two determinant lemmas. |
| Same statement as PSI | [Compare.lean](Compare.lean) checks the upstream term and our result against one type. The two extra upstream premises are discarded by our term. |
| Alternation terminates given two valid matchings | [Walk.lean](Walk.lean), with an explicit half-period bound |
| Local wing and over-budget rules | [Local.lean](Local.lean), finite Boolean proofs |
| Stack and collision rules | [Stack.lean](Stack.lean) proves reversal, absence of fixed points, conservation of marks and transport of row constraints |
| Stopped walk gives the PSI conditions | [Endpoint.lean](Endpoint.lean) proves the endpoint implication and the conditional link to the orbit |
| Actual 333-step output | [emit.py](emit.py) exports the permutation and inverse. [Witness.lean](Witness.lean) checks the exact table at the PSI contract. A negative control replaces it with the identity. |
| Other Python outputs | [Separate exhaustive oracle](challenge.py), recorded below |

The parity derivation is an alternative proof of existence. The global
correspondence between the Python transitions and the abstract matchings
has a written proof and finite tests. It is **not** a Lean refinement
proof of the Python source. No efficient running time, novelty,
independent reproduction, optimal influence exponent or physical
interpretation is asserted. The study is finite combinatorics. It grants
no operational authority and makes no changes to the agent benchmarks.

## Reproduce

Run here using CPython 3.12 with assertions enabled. No Python package
installation is required for the study.

```sh
python3 challenge.py
python3 butterfly.py
python3 butterfly.py --cover
```

For the Lean check use Linux, Git, GNU sed, Bash and Lean/Lake 4.33.0.
The checkout and Mathlib cache need network access for initial setup.
The script reads upstream sources from the pinned Git object into a fresh
temporary directory. It compiles the upstream reference and the candidate
separately. No generated proof or upstream source needs committing.

```sh
psi=$(mktemp -d)
git clone https://github.com/physical-superintelligence/aaronson-ambainis.git "$psi"
git -C "$psi" checkout --detach 2a6ceaef872ae993708950f951989134084b851a
(cd "$psi" && lake exe cache get)
bash check-lean.sh "$psi" --small
```

The successful local run used `--small`. It replaces the umbrella
`import Mathlib` in the temporary Defs module with five individual
Mathlib imports. All PSI declarations, including definitions, statement
and proof terms, are unchanged. Omit that flag for the original import
graph on a sufficiently provisioned system. The umbrella build and a
combined-file attempt were interrupted under memory pressure before
returning a verdict. Pinned Mathlib revision
`db584cd6d46c92f209a44c0f1c829460d327499d`. Lean reported only
`propext`, `Classical.choice` and `Quot.sound` for both theorem terms,
the general parity result, the abstract walk and the concrete witness.
The kernel rejected the identity. No native evaluation axiom was used.

## Evidence and attacks

The [frozen plan](../../../prereg/PRE-3101.yaml) and [report](../../../results/RES-3101.yaml)
cover a separate oracle written by the same AI contributor. It compares
strings, counts fibers to check the full wing condition, enumerates *all*
permutations and computes boundary counts without the constructor’s bit
operations. Among 30,225 tests it found 161,395 acceptable permutations
in aggregate and 20,788 instances with multiple solutions. All constructed
outputs passed. Maximum path length was 1,449 edges. The oracle rejected
a duplicate, a wing-only violation and a budget-only violation. No
independent author has reproduced the work.

Earlier exploratory runs exposed a bug when exchanging targets outside
the selected column. Their other marks have to follow their targets.
The corrected version was frozen before the new panel. The small tests
also refute weakening the wing condition to individual neighbors. On
{00,01,10}, the point 00 has both neighbors, but flipping both requires
the absent point 11. Run the seven fast regressions from the repository
root with `python -m pytest tests/test_parallax_math001.py -q`.

The separate exploratory three-cube coverage check revisited 17,705,783
assignments in 1,121 path classes, longest 9,557 moves. It groups wings
by answers to the bit tests actually queried and checks the union of
prescribed bits in each class. These are not 17 million separate runs.
Large cases may be impractical. Review priorities are stack reversal,
column selection under ties and a formal link from the complete state
representation to the matching theorem.
