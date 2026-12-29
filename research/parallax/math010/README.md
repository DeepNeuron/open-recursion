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

# PARALLAX-MATH-010 · Optimal Contact Separation and Dual Witness Discovery

Given a bounded degree-$d$ polynomial on uniform signs, label every
vertex where it attains $+1$ or $-1$ by that sign. Can a cheap
polynomial separate these labels with margin one?

Use [MATH-009's cost](../math009/PROOF.md#3-a-sufficient-condition-involving-only-signed-contacts).
Split each nonconstant Fourier coefficient among the bits in its mask.
Charge each bit the Euclidean norm of its shares weighted by the square
roots of their mask sizes, then sum. Write $P$ for the minimum cost of
representing the function, and $K$ for that of separating the contacts.

## Results

- **Same worst case.** At fixed dimension and degree, the maximum of
  $K$ equals the maximum of $P$. On individual inputs $P/K$ can be
  arbitrarily large even at degree three. [Proof](PROOF.md#1-a-worst-case-identity)
- **A degree-linear theorem.** Suppose the function is invariant under
  arbitrary permutations inside each of any number of coordinate
  groups. If every group has at least $d^2$ bits then $K\le P\le Cd$
  for an absolute constant. For at least $17d^2$ bits per group we
  obtain $P\le2d$. The split is explicit. Give every bit in a mask
  the same share. [Proof](PROOF.md#3-a-degree-linear-bound-for-many-groups)
- **Influence.** In the latter class, maximum influence satisfies
  $M\ge V^2/(4d^2)$ with $V$ the variance. If averaging out at most
  $d^2$ exceptional coordinates leaves that symmetry, the denominator
  becomes $16d^2$. [Projection variant and limits](PROOF.md#4-consequences-for-influence)

The unrestricted [Song–Yue problem](https://hexagonmath.org/2612.03302v1)
remains unresolved here. Symmetry under arbitrary permutations of
individual signs within groups is essential to the argument. Permuting
whole blocks can leave much more information intact.

## Exact witness search

[separation.py](separation.py) solves the fully permutation-invariant
problem by rational arithmetic. It accepts layers in order of increasing
number of minus signs. The first output is the constant followed by
one coefficient per mask size. The second gives probabilities on
layers, uniform within a layer. Matching upper and lower bounds prove
optimality against every degree-bounded separator on that cube.

For example, on seven bits the cube of the sign mean has only the two
endpoint contacts. The optimal separator puts coefficient $1/42$ on
each singleton and triple. The two endpoints carry probability $1/2$
each. The squared cost falls from $541/2401$ to $1/6$.

~~~python
from fractions import Fraction as Q
from separation import separate, verify

f = [Q(7-2*x, 7)**3 for x in range(8)]
coefficients, law, cost2 = separate(f, 3)
assert verify(f, 3, coefficients, law) == cost2 == Q(1, 6)
~~~

The search is exponential and intended for small grids. The registered
[audit](audit.py) enumerated **550,000 signed interpolation bases**
across 49 grids. Bases include repeats of the same vertex and infeasible
choices. At each grid maximum both certificates matched $n$ times the
largest variance. No grid exceeded $d^2$ in squared cost. This finite
observation does not prove the conjectural constant one. Of 274 further
ternary tables, 190 gave strictly cheaper separators.

[Preregistration](../../../prereg/PRE-3110.yaml) ·
[Result](../../../results/RES-3111.yaml) · [Witnesses](panel.json)

## Verification

- [Optimal.lean](Optimal.lean) checks finite feasibility and the extremal
  implication for sublinear costs, dual pairing and optimality, orbit
  and row inequalities, numerical series bounds, covariance transfer
  and the exceptional-coordinate comparison. Its analytic inputs are
  hypotheses.
- [Witness.lean](Witness.lean) checks concrete integer identities for
  the four-bit quadratic and seven-bit cubic examples.
- [Tests](../../../tests/test_parallax_math010.py) check individual
  cube rows, search a separate coefficient mesh, reject corrupted
  certificates and compare split charges against polarization rows.

The compactness, permutation averaging, active-constraint search proof,
Walsh interpretation, coefficient interpolation, mixed Littlewood
inequality and assembly of the family results are written arguments.
The experiments use separate computations by the same author. No
external reproduction or claim of priority.

From this directory use CPython 3.12, Lean 4.19.0 and a clean Mathlib
v4.19.0 checkout with the required imports built.

~~~sh
python3 audit.py | diff -u panel.json -
bash check-lean.sh /path/to/mathlib4
~~~
