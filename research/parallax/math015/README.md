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

# PARALLAX-MATH-015 — Deletion Coverage and the Zero-Noise Limit

A finite Boolean polynomial has a smooth noise curve. Could a
hypothetical counterexample to Song–Yue force a discontinuity in the
limit? **Yes, for normalized noise stability at fixed noise.**

If $R=d^2\max_i I_i/V^2\to0$, the normalized covariance tends
uniformly to zero on every correlation interval $[0,q_0]$ with
$q_0<1$. At one it stays one. The same conclusion follows directly
from vanishing linear share and vanishing optimal deletion coverage.
Every bounded normalized endpoint slope gives a positive influence
ratio on that subclass.

Parity shows why the jump alone is insufficient. The two-pair
example shows how an optimizing observer can introduce a kink while
the underlying energy profile stays unchanged.

[Definitions and proofs](PROOF.md) · [Registration](../../../prereg/PRE-3115.yaml)
· [Result](../../../results/RES-3116.yaml) · [Exact panel](panel.json)

## Verification

From the repository root run

~~~sh
python3 research/parallax/math015/audit.py | diff -u research/parallax/math015/panel.json -
python3 -m pytest tests/test_parallax_math015.py -q
bash research/parallax/math015/check-lean.sh /path/to/clean/mathlib4
~~~

Use Lean 4.19.0 and Mathlib v4.19.0 with cached imports as in
[CI](../../../.github/workflows/parallax-math015-lean.yml).
[Endpoint.lean](Endpoint.lean) checks ten finite lemmas, including the
one-bit fourth-moment step, dual norm algebra, the finite cutoff
estimate from an anchor bound and the removal transfer algebra.
The [audit](audit.py) compares exact Fourier, edge and coupled-input
calculations on all 65,534 nonconstant Boolean functions on four
signs. It also checks 32 parity scales and 21 parameter values at
and around a switching point.

The noise operator induction, Bernstein estimate, integration,
residual construction and limiting arguments are written proofs.
Warnings are fatal and each named axiom list is checked.
The finite panels are same-author cross-checks. Neither the Lean
lemmas nor the observations settle Song–Yue.
