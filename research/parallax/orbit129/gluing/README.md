---
status: reported
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: "2026-12-28"
  limitation_origin: unknown
---

# Orbit 129 · When local proof matches disagree about reuse

[Plan](../../../../prereg/PRE-6130.yaml) · [Result](../../../../results/RES-6130.yaml) · [Proofs](Panel.lean) · [Lean certificate](Certificate.lean) · [LeanDuet discussion](https://github.com/Liangebra/leanduet/issues/129)

**LeanDuet preserved the difference. PARALLAX detected it.** LeanDuet’s
native evidence API and proof projection returned seven application events
and sixteen inputs for each proof. The API reported `argumentRecovery:
not_performed` and the projection reported `assertionGraph: unresolved`
for all eight. These interfaces produced no pairwise obstruction verdict.
The [existing comparator](../comparison/compare.py) separated all 32
obstructed ordered pairs and identified the other 32.

## Read the smallest witness

Start with h : P, seed : P → X, lift : X → Y and combine : X → Y → Z.
Derive x₀ and x₁ separately by applying seed to h twice. Both occurrences
have the same expression and type. Keep their identities. Derive y₀ from
x₀ and y₁ from x₁. Finish with two applications of combine and the
ordered conjunction Z ∧ Z.

| Proof | Left conjunct | Right conjunct |
|---|---|---|
| elm | combine x₀ y₀ | combine x₁ y₁ |
| ash | combine x₁ y₀ | combine x₀ y₁ |

In elm the left conjunct reaches x₀ twice, directly and through y₀.
In ash these paths reach **different** occurrences. Any bijection must
preserve whether those endpoints coincide. Exchanging the two X labels
fixes the direct link but breaks the indirect one.

For a positive control, lime swaps both XY and YZ relative to elm.
Renaming the two Y occurrences repairs both interfaces at once.
All eight proofs are valid. This example concerns the identity of a
derivation occurrence in a recorded proof. It makes no claim that the
propositions differ, or that a reader should count duplicate derivations
as distinct mathematical ideas.

## Exactly what is local?

Use the three patches of the [binary overlap model](../comparison/Overlap.md).
Split each dependency between layers at a boundary port. A patch sees both
occurrences of its layer and the incident ends of the wires, with their roles.
X retains the common seed and premise. Z retains both ordered root arguments.
The fixed hypothesis slots are shared unchanged. A local map may rename its
own wire ends. It cannot see the wiring inside another patch. An observer
who already follows both complete paths from Z to X can see the obstruction.

For every pair there are two local maps at X, two at Y and one at Z.
Each joint map must induce the same permutation at both ends of each
shared interface. Write a bit for identity or swap on XY, YZ and XZ.
With differences d between the two proofs, a joint map requires

```text
x XOR y = dXY
y XOR z = dYZ
x XOR z = dXZ
z = 0
```

The last equation fixes the ordered conjunction. The first three imply
even difference parity. Conversely set z = 0, x = dXZ and y = dYZ.
The XY equation then holds exactly for even difference parity. This is
the binary obstruction on a hollow triangle. The directions of the proof
dependencies themselves stay acyclic.

| Evidence or check | Author-run observation |
|---|---|
| All local patches | 192/192 match |
| Joint wire maps and whole-graph comparison | 32 identified, 32 separated |
| Distinct unordered pairs only | 12 identified, 16 separated |
| Remove one interface agreement at a time | All 96 relaxations of the 32 obstructions admit a map |
| Unfold every use into a fresh copy | 64/64 identical ordered trees |
| Mixed-batch control with the Orbit packet’s slice builder | Both graph adapters agree on all 64 pairs |

The two classes are {elm, fir, oak, lime} and {ash, pine, yew, cedar}.
The 64 comparisons include self-pairs and both directions. These are
exhaustive counts for a small constructed family, with no population
estimate. All three overlap equations are necessary for the negative
cases. A single failed choice of labels would have been insufficient.

## Evidence and boundaries

* The [registration commit](https://github.com/DeepNeuron/open-recursion/commit/5c7d299019c8fac8029ccd1d0fcf0a9e09c31c36)
  precedes extraction. The idea and parity criterion were already public.
* [extract.py](extract.py) calls the pinned LeanDuet Python function and
  proof_dependencies script in two batches. It gives the extractor selectors
  and the file digest only. Two independent invocations by the same author
  yielded identical raw and projected bytes. The first batch schedule happened
  to group cases by parity. The supplemental mixed schedule split each class
  evenly across both batches and reproduced the same eight input tables.
* [observations.json](observations.json) records all ordered producer IDs,
  the two native status fields and digests of the four original output files.
  Slot 4 is h, 5 seed, 6 lift, 7 combine. For each application read the head
  then the arguments. For And.intro read only its two proof arguments.
  The compact adapter reads binding definitions in introduction order.
  It ignores event traversal order and removes Pi display names from
  statement comparison while preserving de Bruijn indices.
* [replay.py](replay.py) compares full rooted graphs without source labels
  as colours. Separately it enumerates every local map, joins them by wire
  identity and checks the panel against the registered wiring. Missing or
  malformed cases stop replay. They cannot certify an obstruction.
* Lean proves local existence, the fixed-root equivalence, the two examples
  and the finite census without axioms. An additional elaborator check reads
  the actual bound indices of all eight proof bodies and compares their
  types and wiring. The metaprogram and Python adapter are outside the
  kernel proofs. Source localization and natural-language understanding
  are outside this test.

## Replay

From the repository root with Python 3.12 and Lean 4.19.0 on PATH.
The first three commands need no network or Mathlib.

```sh
d=research/parallax/orbit129/gluing
bash "$d/check.sh"
python -m research.parallax.orbit129.gluing.replay
python -m pytest tests/test_orbit_gluing.py tests/test_proof_comparison.py -q
```

For a fresh run use a trusted checkout of
[LeanDuet at 66ce066](https://github.com/Liangebra/leanduet/tree/66ce066d101c3fde3da75b25260639c7a5f426b9).
The script checks source hashes and creates a temporary Lake project.
Choose new output directories. No provider, public service or GPU is used.

```sh
python -B "$d/extract.py" /path/to/leanduet out
python -m research.parallax.orbit129.gluing.replay out
```

Optional mixed-batch check using the [released Orbit packet](https://github.com/Liangebra/leanduet/issues/129#issuecomment-8152280220).
Verify its published checksum before unpacking. The script imports the
pinned slice builder and calls it on each complete proof root. The pair
enumeration and comparison are external to LeanDuet.

```sh
python -B -m research.parallax.orbit129.gluing.crosscheck /path/to/leanduet /path/to/packet mixed
```
