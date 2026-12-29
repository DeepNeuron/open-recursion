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

# PARALLAX-MATH-020 — Collective Response and Irreducible Order

How many derivatives at equilibrium distinguish a pairing that keeps
at least three quarters of the variance from one that keeps at most
half? Our proposed answer for exact response data is **order
$\Theta(\sqrt D)$** in the worst case, where $D$ bounds the degree.
The same order applies if one can read all reduced states up to a
given number of sites of the centered function state.

[Proof](PROOF.md) · [Plan](../../../prereg/PRE-3120.yaml) · [Results](../../../results/RES-3121.yaml) · [Exact panel](panel.json)

The upper bound uses a nonnegative Chebyshev filter. The lower bound
adapts a classical dual polynomial for OR and constructs balanced
Boolean functions whose low-order states agree. A post-panel extension
keeps variance at least $5/36$ while individual influences vanish. Its
degree rises too quickly to refute Song–Yue. There is no sample or
computational efficiency guarantee.

## Exact panel

The following numbers describe the defect distributions. Variance
retained and responses are rounded down to six decimal places. The
large sign functions are realized by a written existence proof.

| Matched orders | First difference | A retained | B retained | A at 1/8 | B at 1/8 |
|---:|---:|---:|---:|---:|---:|
| 2 | 3 | 0.918235 | 0 | 0.918235 | 0.015546 |
| 4 | 5 | 0.887183 | 0 | 0.887183 | 0.015185 |
| 8 | 9 | 0.886034 | 0 | 0.886034 | 0.015264 |
| 16 | 17 | 0.873726 | 0 | 0.873726 | 0.015106 |

The [audit](audit.py) also checks all 51,480 non-singleton partitions
counted across the 12,870 balanced four-sign functions. A 26-site
selector example agrees on 2,951 small reduced matrices. A deliberate
selector leak separates the variants on sites 0, 1 and 24. This is
a smaller control for the masking argument.

## Reproduction and limits

Run from the repository root with Python 3.12 and assertions enabled.

~~~sh
python3 research/parallax/math020/audit.py | diff -u research/parallax/math020/panel.json -
python3 -m pytest tests/test_parallax_math020.py -q
bash research/parallax/math020/check-lean.sh /path/to/clean/mathlib4
~~~

[Lean](Response.lean) verifies the recurrence, invariant, endpoint,
positive-cut filter, averaging and decision inequalities, moment
algebra, scalar bounds for the lower construction and outer extension,
and the final cost implication. The [build](../../../.github/workflows/parallax-math020-lean.yml)
pins Lean and Mathlib v4.19.0 and checks 20 declarations with warnings
fatal. The degree count, moment interpolation, probabilistic masking
construction, reduced-state proof, outer trigonometric estimates,
Fourier identities and complete asymptotic claim remain written
arguments. The Python cross-checks are same-author and separate from
Lean. The last regression test covers the additional outer construction
after the registered panel.
