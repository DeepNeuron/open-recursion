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

# PARALLAX-MATH-016 — Angular Localization and Fourier Signs

How does a derivative carry appreciable energy if no single coordinate
has much influence? Look at the inputs on which that derivative is large.

In the final width $h$ of squared radii, let $D$ be the fraction of
energy there and $A$ the energy-weighted mean of row L1/L2 ratios.
For $R=d^2\max_i I_i/V^2$ we obtain

$$
(D A)^2\le4hR .
$$

A vanishing ratio forces concentration on rare inputs in every shell
retaining a fixed energy fraction. The same type of localization
follows from poor deletion coverage via a bounded residual.
Two explicit sign choices give identical squared Fourier coefficients
and exponentially different overlaps. Both have large $R$.

[Definitions and proofs](PROOF.md) · [Registration](../../../prereg/PRE-3116.yaml)
· [Result](../../../results/RES-3117.yaml) · [Exact panel](panel.json)

## Verification

From the repository root run

~~~sh
python3 research/parallax/math016/audit.py | diff -u research/parallax/math016/panel.json -
python3 -m pytest tests/test_parallax_math016.py -q
bash research/parallax/math016/check-lean.sh /path/to/clean/mathlib4
~~~

Use Lean 4.19.0 and Mathlib v4.19.0 with cached imports as in
[CI](../../../.github/workflows/parallax-math016-lean.yml).
[Localization.lean](Localization.lean) checks eleven lemmas, including the
shell algebra, finite truncation and probability bounds, sign-block
identities and finite stability estimates. The [audit](audit.py)
checks every input for 14 block signings through degree six, compares
Walsh and edge calculations and tests four interval widths.

Bernstein's estimate, the integral versions, the residual and the
general product construction are written proofs.
Warnings are fatal and each named axiom list is checked.
The finite panels are same-author cross-checks. Neither the Lean
lemmas nor the observations settle Song–Yue.
