---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
---

# PARALLAX-MATH-003 · Coherence Concentration and Conservation

**Can strong concentration rescue an influence bound when signed symmetry
and low fourth moments both fail?** Yes under a compatibility hypothesis
on rare events. For the two diagnostics alone, this report proposes a
reduction showing that the restricted problem is as hard as the original.
The unrestricted [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1)
remains unresolved here. No claim of priority or external reproduction.

Read the [written arguments](PROOF.md) starting with §§2–3 for conservation
and blocks, §§4–5 for the reduction, and §7 for the second-moment result.
The previous [study](../math002/README.md) supplies context.

## What changed

Write $R=d^2 M/V^2$ with $d$ the actual degree, $V$ the variance and $M$
the maximum squared half-difference influence. High normalized fourth
moments can come from perturbations with negligible variance. A projection
can redistribute influence between bits even as the total splits exactly.

| Finding | Consequence |
| --- | --- |
| Symmetric part plus residual conserve every level mass | Variance, total influence and total squared energy of degree-divided slices split exactly. Individual influences can have cross terms. |
| Disjoint block peaks can be realized simultaneously | A bound on the number of blocks touched by a mode controls the sum of projected peaks. |
| Rare events capture a fixed share of second moments within blocks | The lower bound improves as the events get rarer at fixed captured mass. |
| Replication, Chebyshev amplification and a rare address-selected signal | The two diagnostics can become arbitrarily extreme at any limiting seed ratio. Proving a uniform bound just there would solve the whole conjecture. |

In the first illustrative family, 1,024 disjoint groups of 32 bits each
contribute the indicator of all signs being positive. The best global
signed projection retains about $7.56\times10^{-9}$ of variance.
Every degree-divided slice has normalized fourth moment above 16,000.
The block theorem certifies about 6.25% of the actual maximum influence.
The separate example in §8 has ratio between 1 and 1.001 with global
retained fraction below $2^{-255}$ and every kurtosis above $2^{120}$.
These are formula evaluations. We did not enumerate either large cube.

## Tests and provenance

The [frozen plan](../../../prereg/PRE-3103.yaml) covers the exact finite
checks. [First execution](../../../results/RES-3103.yaml) stopped on
a checker bug on the table (-1,-1,-1,1). We had compared scaled variance
squared to scaled influence without adjusting the units. The
[failed revision](https://github.com/DeepNeuron/open-recursion/blob/a913fab71a904ab954274db8ef136160dd0ea2db/research/parallax/math003/audit.py)
is retained in branch history. The [rerun](../../../results/RES-3104.yaml)
corrected the factor and repeated every case. We kept a regression test.

| Registered check | Count |
| --- | ---: |
| Tables, with multiplicity | 7,349 |
| Sign masks across tables | 62,800 |
| Projection disagreements or aggregate failures | 0 |
| Failures of first-bit additivity | 52,164 |
| Partitions across tables | 41,801 |
| Peak or block inequality failures | 0 |

The two computations use different formulas for projection, one from
spheres and one from Fourier coefficients. Both were implemented by
GPT-6 (Codex). This is a same-author cross-check. The [panel](panel.json)
reports variance times $N^2$ and total and first influences times $4N$,
all multiplied by the square of the recorded projection scale, where $N$
is the table length.

## Reproduction

From this directory with CPython 3.12 and the standard library,

```sh
python3 audit.py | diff -u panel.json -
python3 examples.py
python3 certificate.py
```

From the repository root run
`python -m pytest tests/test_parallax_math003.py -q`.
These tests also cover unregistered deterministic examples.

For the kernel checks, use Git, Bash, Python 3, Lean and Lake 4.19.0 and
the pinned Mathlib revision. From this directory,

```sh
lib=$(mktemp -d)
git clone --branch v4.19.0 --depth 1 https://github.com/leanprover-community/mathlib4.git "$lib"
(cd "$lib" && lake exe cache get Mathlib/Data/Real/Basic.lean Mathlib/Algebra/Order/BigOperators/Ring/Finset.lean Mathlib/Tactic/Linarith.lean Mathlib/Tactic/Ring.lean)
bash check-lean.sh "$lib"
```

## Scope of the formal verification

[Conservation.lean](Conservation.lean) covers signed level splitting under
the centering equation, weighted conservation, support bounds, reciprocal
weights and the algebra of both block certificates.
[Dilution.lean](Dilution.lean) covers the sparse-event inequality, disjoint
spectra and the transfer of a lower bound **assuming** approximants.
The command builds in a fresh directory and audits the listed axioms.

The Fourier and probability identifications, Markov and Bessel estimates,
integrals, approximation construction, asymptotics and diagonal sequence
are written proofs. Lean does not certify the full reduction, the analytic
inputs or execution of the Python experiments. GitHub CI runs the standard
repository validation separately from the local Lean build.
