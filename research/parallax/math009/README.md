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

# PARALLAX-MATH-009 · Contact Geometry and Extremal Rigidity

**Global minimizers can have arbitrarily small maximum influence.**
For odd degree cap $d$ in dimension $d^2$ they have variance at least
$9/256$ and maximum influence at most $256/(9d^2)$. They satisfy the
necessary tests from [MATH-008](../math008/PROOF.md). A separate family
of strict local minima has every vertex saturated, full contact rank,
variance one and maximum influence $1/d$.

The [Song–Yue question](https://hexagonmath.org/2612.03302v1) asks
whether $r=d^2M/V^2$ can approach zero. Neither family does this.

## A test using the signs at saturated vertices

Label every contact $x$ by $f(x)=\pm1$. Seek a polynomial $h$ of
degree at most $d$ with $f(x)h(x)\ge1$ there. The values elsewhere
are free. Split each nonconstant coefficient among the bits in its
mask, so $\widehat h(S)=\sum_{i\in S}u_{iS}$. The cost is

$$
K=\sum_i \sqrt{\sum_{S\ni i}|S|u_{iS}^2}.
$$

[Sections 2–3](PROOF.md#2-signed-moments) give the bound
**$V^2\le8MK^2$ at contact stationarity** and a dual optimization
over balanced distributions on the contacts. A uniform $K=O(d)$
for global minimizers would suffice to prove the conjecture. This
step remains open. The exact minimum cost on the recursive strict
local examples is $d$, even though the largest signed parity average
under the uniform contact law is only $2^{1-d}$.

## Adversarial checks

For each active price law and contact law tested, write
$\beta_S=\mathbb E_\nu[f\chi_S]$. We tested the normalized row
$V^2\sum_{S\ni i}\beta_S^2/(M|S|)$. The theorem caps it at eight.

| Panel | Tables | Feasible laws retained | Rows | Above 1 | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three bits, ternary, degree cap two | 1,104 | 260 | 780 | 48 | 34/27 |
| Four bits, balanced Boolean | 12,870 | 12,870 | 51,480 | 1,536 | 11/8 |

We fixed uniform prices on active bits. For three bits the cubic
coefficient is free in the signed law, so a one-dimensional interval
test decides feasibility. For four bits we test the canonical extension
with zero moments above the degree. Each retained law is checked by
summing over the vertices. A failed feasibility test excludes only the
specified choices. Passing does not imply minimality.

The [selector family](PROOF.md#5-the-constant-one-attack) extends the
second maximum to a sequence tending to three. Thus the optimal
universal row constant for arbitrary stationary pairs lies in $[3,8]$.
A [separate four-token search](reweight.py) repairs all 1,488 failing
tables by changing the prices. Yet the [five-bit construction](PROOF.md#can-a-different-stationary-pair-repair-the-bound)
has just one eligible coordinate. Its two forced moments give at least
$27/20$ and the corresponding lower bound tends to three with more
selectors. The interval $[3,8]$ therefore still holds with optimized
stationary prices. This constant is distinct from the conjectured
influence constant.

The [registered design](../../../prereg/PRE-3109.yaml) also checks the
recursive construction through all 65,536 inputs at depth two.
[Result record](../../../results/RES-3110.yaml) · [Exact output](panel.json)
· [Source](audit.py). Arithmetic routes share an author. No external
reproduction or priority claim.

## Verification

- [Rigidity.lean](Rigidity.lean) proves thirteen finite lemmas covering
  the row bound, weighted pairing and margin, their numerical
  certificate, competitor estimates using [Discovery.lean](../math005/Discovery.lean),
  strict local minimum comparison, the selector
  range and the gap to three.
- [Selector.lean](Selector.lean) checks the four- and five-bit examples from vertex
  values by kernel reduction, including edge counts, the positive law,
  signed moments and the exact row violation.
- [Python tests](../../../tests/test_parallax_math009.py) reproduce the
  panels, reject a corrupted transform and check both extremal tables
  and larger selectors by separate calculations.

The Walsh and stationarity interpretations, existence of minimizers,
cube moment identities, dual minimax argument, assembly of the strict
local minimum proof and infinite families are [written mathematics](PROOF.md).
Lean checks finite inequalities with explicit premises and the concrete
four-bit computation.

From this directory use CPython 3.12 and a clean Mathlib v4.19.0 checkout
with compiled dependencies and Lean 4.19.0 on PATH.

~~~sh
python3 audit.py | diff -u panel.json -
python3 reweight.py  # expected rows "3 48 48" and "4 1440 1440"
bash check-lean.sh /path/to/mathlib4
~~~
