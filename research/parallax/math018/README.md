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

# PARALLAX-MATH-018 — Approximate Rigidity and Energy Leakage

**Does approximate concentration force approximate locality?**
No for coordinate prediction with a fixed leakage tolerance, even
if every derivative is concentrated on a set smaller than the
minimum possible support of a nonzero polynomial of its degree.

The example is a symmetric even product truncated in the Walsh basis.
For even degree $d\ge512$ and arbitrarily many $N\ge100d$ nonpivot signs,
each row has integrated leakage at most $20(39/40)^d<10^{-4}$.
Every choice of $k$ other signs captures at most $k/N$ of the row
energy in mean-square prediction. The bound survives adaptive queries.
Knowing the entire sign sum would be a different measurement.

The construction loses too much variance to challenge Song–Yue.
It does not disprove rigidity under smaller, degree-dependent
tolerances or the [exact support result](../math017/PROOF.md).

[Argument and limits](PROOF.md) · [Plan](../../../prereg/PRE-3118.yaml)
· [Results](../../../results/RES-3119.yaml) · [Exact output](panel.json)

## Smaller examples

The exact audit tries $N=12d$ and $a=1/4$, outside the uniform
proof's parameter range. These are upper bounds on the fraction
of energy outside the rare set, rounded up to trillionths.

| Degree | Total signs | Vertex leakage | Integrated leakage | Both below 0.0001? |
| ---: | ---: | ---: | ---: | --- |
| 64 | 769 | 0.000425770895 | 0.000429080110 | No |
| 128 | 1,537 | 0.000005300533 | 0.000003729392 | Yes |
| 256 | 3,073 | 0.000000002256 | 0.000000001586 | Yes |

The pass flags use exact fractions. At degree 128, 32 queries
capture at most $32/1536=1/48$ even though over 99.9996% of the
integrated energy is concentrated on the rare inputs.

## Verification

From the repository root run

~~~sh
python3 research/parallax/math018/audit.py | diff -u research/parallax/math018/panel.json -
python3 -m pytest tests/test_parallax_math018.py -q
bash research/parallax/math018/check-lean.sh /path/to/clean/mathlib4
~~~

[The audit](audit.py) counts negative signs and evaluates level sums
by the recurrence for coefficients of $(1-z)^j(1+z)^{N-j}$.
Products of levels use mask intersections. Each pair of odd orders
$k,l$ integrates with denominator $1+(k+l)/2$. Direct expansion on
small cubes independently checks these calculations, 672 coordinate
subsets and 956 path prefixes with a next step. Extra
[regression tests](../../../tests/test_parallax_math018.py) check
the recurrence against binomial sums, adaptive prediction by
exhaustive restrictions and equal leakage with different accessibility.
These are same-author checks. The plan was committed locally before
the panel. Its GitHub publication followed the calculations.

[Lean](Leakage.lean) checks 15 lemmas with warnings fatal on Lean
4.19.0 and pinned Mathlib, including equal-marginal capture from
incidence weights, load averaging, leaf-mean algebra, the truncation
and leakage inequalities and the rational degree-512 threshold.
See the [workflow](../../../.github/workflows/parallax-math018-lean.yml).
The probability tails, product model, symmetry of the adaptive
transcripts, variance estimate and end-to-end counterexample are
written proofs. The Lean checks do not verify the Python panel.
