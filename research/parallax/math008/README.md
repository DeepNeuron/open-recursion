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

# PARALLAX-MATH-008 · Extremal Residuals and Influence Equalization

**Can an equalized polynomial still be improved?** Yes. On four signs put

$$
f=(x_1x_2+x_3x_4)/2,\qquad
g=f+(x_1x_4-x_2x_3)/2 .
$$

All four influences are equal in each function. Both functions take
values in $[-1,1]$. They agree at all eight vertices where $|f|=1$.
The starting function even satisfies the entire first-order contact
equation in [§2](PROOF.md#2-a-contact-equation).

| Function | Variance $V$ | Maximum influence $M$ | $d^2M/V^2$ |
| --- | ---: | ---: | ---: |
| Original $f$ | 1/2 | 1/4 | 4 |
| Recombined $g$ | 1 | 1/2 | 2 |

Variance doubles, and squaring it in the denominator more than offsets
the doubled maximum influence. The [paired construction](PROOF.md#6-a-first-order-stationary-family-with-an-exact-factor-two-escape)
generalizes this factor of two to every degree at least two and every
even number of disjoint equal-size blocks.

## What this says about Song–Yue

[MATH-007](../math007/PROOF.md) optimized an allocation for fixed $f$.
Here the goal is to minimize the ratio over bounded polynomials of a
fixed degree cap. Any counterexample sequence to the
[Song–Yue conjecture](https://hexagonmath.org/2612.03302v1) can be
replaced by fixed-dimension minimizers at its successive degree caps.

The [written proof](PROOF.md) gives three restrictions on such minimizers.

1. **Contact equation.** One price distribution on the most influential
   bits and one distribution on the vertices where $|f|=1$ must agree
   on every polynomial test of the permitted degree.
2. **Spectral concentration.** The price support meets at least half
   the variance, uses at least $V/(2M)$ bits and achieves at least
   $(1+r)/(1+2r)$ of the best MATH-007 score, where $r=d^2M/V^2$.
3. **Second-order obstruction.** If a perturbation preserves every
   contact value and has zero derivative cross terms on the most
   influential bits, its influence there must exceed a strict threshold.
   [§5](PROOF.md#5-a-necessary-second-order-condition) turns this into a
   rank test. The four-bit example reaches equality and is rejected.

These are necessary conditions. We do not establish a uniform positive
lower bound on $r$, or a sequence driving $r$ to zero.

## An exact search for an improving direction

[rank.py](rank.py) takes a bounded rational table and a proposed set of
Fourier masks. It builds the contact and derivative matrix and uses
rational row reduction to move to a vertex of its null space inside
the coefficient box. A rank violation gives a direction. Choose its
sign for nonnegative covariance. Even without first-order stationarity
this can only increase the variance gain used in §5. A sufficiently
small positive step keeps all formerly inactive influences below the
active maximum and preserves feasibility. The returned direction is
unscaled. Passing a test on one set of masks cannot certify minimality.

From this directory, the following reproduces the four-bit example up
to the sign of the added terms. The integers 9 and 6 encode the crossed
masks in binary.

~~~python
from fractions import Fraction
from rank import character, screen

f = [Fraction(character(x, 3) + character(x, 12), 2) for x in range(16)]
result = screen(f, [9, 6], 2)
assert result["rejected"] and result["nullity"] == 1
g = [a + b / 2 for a, b in zip(f, result["direction"])]
~~~

## Registered challenge and controls

[PRE-3108](../../../prereg/PRE-3108.yaml) predates evaluation.
[RES-3109](../../../results/RES-3109.yaml) records the hashes and scope.
The [panel](panel.json) uses odd waves of degrees 3 through 31 in
steps of four, in dimensions $d^2$ and $9d^2$. All **16** challenges
passed the second-moment screen and failed the contact equation.
All admitted a bounded improving tilt toward the mean. The first
successful step ranged from $2^{-26}$ to $2^{-5}$. The smallest relative
gain was only about $10^{-9}$. Three linear controls behaved as expected.

[audit.py](audit.py) compares a recurrence with a binomial expansion,
then compares Hamming-layer differences with Krawtchouk spectral sums.
It reconstructs the MATH-007 residual and checks the equation and dual
equality through adjacent layers. Decisions use exact arithmetic.
Only the displayed capture fraction is rounded. These implementations
share an author. The paired-block argument and rank routine are separate
mathematical follow-ups. No claim of priority or external reproduction.

## Verification map

* [Extremal.lean](Extremal.lean) checks 14 finite lemmas on weighted
  sums, overlap, score transfer, strict descent, the pair bounds and
  the numerical rank implication.
* [Witness.lean](Witness.lean) checks the four-bit example directly
  from vertex values, including all four edge sums before and after.
* [Regression tests](../../../tests/test_parallax_math008.py) replay
  the panel, reject a corrupted recurrence, check all 512 vertices of
  the first challenge, test the contact functional on monomials and
  reconstruct an escape direction by row reduction.

The convex separation and norming-functional argument, Walsh
interpretation, analytic estimates, general perturbation argument,
box-vertex construction and assembly of the results are written proofs.

Use CPython 3.12 from this directory. The Lean checker requires Lean
4.19.0 and a clean Mathlib v4.19.0 checkout with compiled dependencies.
It checks the revision, builds in a fresh directory with warnings fatal
and checks the printed axiom lists.

~~~sh
python3 audit.py | diff -u panel.json -
bash check-lean.sh /path/to/mathlib4
~~~
