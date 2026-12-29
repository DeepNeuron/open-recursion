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

# PARALLAX-MATH-011 · Approximate Symmetry and Adaptive Orbit Discovery

What if interchangeable variables share a physical coordinate?
For independent signs $c,a,b$, the products $ca$ and $cb$ are
independent uniform signs. Flipping $a$ changes just the first product,
flipping $b$ just the second. A partition cannot use $c$ twice.

## Results

- **Transport.** Compare two ways to swap coordinates. If the signs
  disagree, the closed path flips both endpoints. Two parallel swap
  errors give the exact variance lost by replacing the endpoints with
  their product. A three-step detour supplies an upper bound when one
  comparison is missing. [Derivation](PROOF.md#1-what-is-transported)
- **Transfer.** Products may overlap freely if each has one private
  coordinate. Let $E$ be the mass discarded by conditioning on those
  products, $D>0$ the resulting degree and $\Delta$ the normalized
  swap error. For groups of size at least $17D^2$ the maximum physical
  influence satisfies
  $M\ge (V-E-\Delta)_+^2/(4D^2)$.
  [Proof and normalization](PROOF.md#2-overlapping-products-with-private-coordinates)
- **Separation.** On a signed star family of degree $2k$ and variance
  at least $1/70$, the overlapping representation preserves all
  variance. Every disjoint product representation followed by a
  width-eligible orbit average preserves at most $3/k$ of it. The
  degree for the width test is recomputed after conditioning and
  before averaging. [Construction](PROOF.md#4-a-family-recovered-from-its-pair-coefficients)
  · [Disjoint bound](PROOF.md#5-uniform-obstruction-to-disjoint-grouping)

[Song–Yue](https://hexagonmath.org/2612.03302v1) remains unresolved
here. The star family has growing normalized influence ratio. It
rules out a universal disjoint capture strategy and leaves open
whether a broader search must succeed at small ratios.

## Try the search

[discovery.py](discovery.py) accepts nonzero Walsh coefficients keyed
by nonempty integer masks. Use exact fractions or a common integer
scale. Variances in the output use the square of that scale.
Use a bounded input before applying the influence theorem.

~~~python
from discovery import search

# Six centers, three leaves apiece. Divide this polynomial by 127.
c = {(1 << (i//3)) | (1 << (6+i)): 7*(-1)**i for i in range(18)}
c[(1 << 6) | (1 << 9)] = 1
eligible, best = search(c, 24)
assert eligible["width"] == 18 and eligible["degree"] == 1
assert eligible["captured"] == 882 and eligible["omitted"] == 1
~~~

The search tries the original coordinates, disjoint folds at every
observed double-flip loss threshold, and calibrated stars at every
pair-magnitude threshold. It scores all proposals on the original
spectrum and returns the best eligible and unrestricted candidates.
It can miss good representations. Pairwise probes and enumerating
thresholds can be expensive on dense spectra.

**A failed prediction.** Move the extra edge in the example to bits
6 and 7. They have the same center. Its square cancels, leaving their
latent pair product. Even this weak edge raises the latent degree to
two and requires 68 variables for the stated bound. The candidate
therefore fails the width check. The search does not erase weak terms
when checking eligibility.

## Registered controls and verification

[PRE-3111](../../../prereg/PRE-3111.yaml) preceded the search.
[RES-3112](../../../results/RES-3112.yaml) gives hashes.
[Exact output](panel.json) · [Tests](../../../tests/test_parallax_math011.py)

| Six-bit comparison | Fraction of variance retained |
| --- | ---: |
| Best signed disjoint partition, one permutation group | 361/1110 |
| Recovered overlapping star products | 1 |

All 16 sign choices gave the same fractions. Each disjoint search
checked 203 partitions with 2,430 signed candidates in total. These
small controls test the search without imposing the width threshold.
The loop audit exhausted 26,244 negative triangles on ternary tables,
with 288 positive-loss equalities for the improved bound.

- [Loops.lean](Loops.lean) checks conjugation, double flips, the two
  branches at a vertex and sign consistency on Boolean triples.
- [Transport.lean](Transport.lean) checks finite error sums, projection
  and pivot algebra, the numerical influence transfer, sparse orbit
  comparison, cross term and asymptotic constants given their premises.
- The Walsh interpretation, group spectrum, analytic wave estimates,
  combinatorial counting and assembly of the general results remain
  [written arguments](PROOF.md). The analytic input to the transfer
  uses [MATH-010](../math010/PROOF.md). No priority claim or external
  reproduction. The vertex and spectral checks share an author.

Run from this directory with Python 3.12, Lean 4.19.0 and a clean
Mathlib v4.19.0 checkout with compiled dependencies.

~~~sh
python3 audit.py | diff -u panel.json -
bash check-lean.sh /path/to/mathlib4
~~~
