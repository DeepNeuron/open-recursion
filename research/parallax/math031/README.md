---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
---

# PARALLAX-MATH-031 — One Extra Degree and Emergent Compensation

**The 21 new order-eleven profiles cannot carry the signal on their
own. Even adding all 20 profiles at the previous maximum cubic
count leaves a deficit.** Lower cubic counts must supply more than
0.004496 in absolute net contribution. This is a constraint on every
possible solution, including asymmetric readouts with outside flags.

| Test at physical degree 81 | Certified bound |
|---|---:|
| Required magnitude of the order-eleven signal | > 0.524060 |
| 21 profiles at cubic count 15 | < 0.360471 |
| 41 profiles at counts 14 and 15, measured jointly | < 0.519564 |

A mixed example shows why this still leaves a real question. It
passes every [MATH-030](../math030/README.md) measurement and all
24 new measurements with the exact wave projection. Its net magnitude
at count 13 is just 0.00454176261931. Measuring two profiles from
different groups together gives **1.053933** against a limit of one.
No adjustment to lower sign orders can fix that violation. A second
pairing rules out every redistribution that keeps the same net
signal across those four profiles.

The example fails the physical box. The unrestricted minimum for the
fixed 441-block wave remains **81–89**. The general Song–Yue
conjecture is unresolved by this argument.

[Proof and counterexample](PROOF.md) · [Registration](../../../prereg/PRE-3531.yaml) ·
[Result](../../../results/RES-3531.yaml) · [Tests](../../../tests/test_parallax_math031.py)

## Replay

Run from the repository root with Python 3.12 and Lean 4.19.0.

~~~sh
python3 research/parallax/math031/audit.py
python3 -m pytest tests/test_parallax_math031.py -q
bash research/parallax/math031/check-lean.sh
~~~

The kernel checks the degree alternatives, signal arithmetic, integer
moment rules, costs, profile coverage, mixed allocations, new test
outcomes and logical sign layers. Python independently checks character
responses and also tests the old measurements and the subsampling bound.
The reduction to these finite statements is written mathematics.
Same-author analysis with separate arithmetic routes, awaiting external review.
