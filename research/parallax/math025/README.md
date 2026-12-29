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

# PARALLAX-MATH-025 — Rare-State Stabilization and Spectral Tail Engineering

Can we keep the [MATH-024](../math024/README.md) low-degree signal
exactly while paying less to keep the output in $[-1,1]$? **Yes.**
On 441 logical signs the new polynomial cuts the physical degree
from 189 to 99. It keeps every Fourier coefficient on degrees 6–9,
the pointwise ABAB reversal, and the hiding of the output from
either bank of leaves. The ratio drops by 72.56%. Song–Yue remains
open.

[Proof and complete panel](PROOF.md) · [Scaling](SCALING.md)
· [Plan](../../../prereg/PRE-3525.yaml) · [Result](../../../results/RES-3525.yaml)
· [Machine-readable comparison](panel.json)

| Construction | Physical degree | Tail share | $D^2M/V^2$ | Same low band? |
|---|---:|---:|---:|:---:|
| Original | 189 | 1.02749% | 209.98 | Yes |
| Five-contact polynomial | 99 | 1.02332% | 57.61 | Yes |
| Preserve all output signs | 117 | 1.02564% | 80.47 | Yes |
| Rescaled degree-11 wave | 99 | 1.23632% | 57.73 | Yes |
| Least tail at original degree | 189 | 0.88750% | 209.78 | Yes |
| Clip overshoots | 3969 | 0.47362% | 97360.37 | No |
| Calibrate slope then clip | 3969 | 0.57037% | 93035.88 | Yes |

The small change in tail share hides a large change in *where*
that weight can occur. The first replacement needs only eleven
logical signs per monomial. We minimize tail variance at each
logical cap. We do not claim the minimum possible ratio.

**An important distinction.** The degree-99 replacement preserves
the loop reversal but changes the output sign on a tiny set of
inputs, including complete alignment. Requiring agreement on every
input raises the minimum degree among decoded readouts to 117.
The [additional sign test](PROOF.md#6-what-if-the-sign-on-every-input-matters)
gives a witness with worst absolute error below 0.135.

## Why the rare inputs matter

The linear part exceeds the box on 2.2164% of inputs. Any bounded
repair on those inputs alone loses correlation with the original
signal. Recovering that correlation requires changing at least
4.03717% in total, even with unrestricted degree. An odd symmetric
degree-11 repair must change at least 63.3988% of inputs, counting
even arbitrarily small changes. The degree saving comes with a
correction spread across typical inputs.

## Where the argument stops

* If a replacement uses only the decoded signs, **99 is the minimum
  physical degree**, even without symmetry. The [asymptotic argument](SCALING.md)
  gives half the original degree up to lower-order terms and a
  construction with one quarter of the original ratio in the limit.
* If it uses arbitrary physical interactions and keeps this band,
  [§5](PROOF.md) gives a lower bound of 70. The minimum lies between
  70 and 99. A positive fraction $\beta$ of variance in this prescribed
  band forces $D^2M/V^2\ge(225/8)\beta^2$. The argument depends on
  the particular block structure of the prescribed coefficients.

## Verification

From the repository root, using Python 3.12 with assertions enabled,

~~~sh
python3 research/parallax/math025/audit.py | diff -u research/parallax/math025/panel.json -
python3 research/parallax/math025/signs.py
python3 -m pytest tests/test_parallax_math025.py -q
bash research/parallax/math025/check-lean.sh /path/to/clean/mathlib4
~~~

[Layers.lean](Layers.lean) checks the explicit monomial witness by
kernel reduction on integer layer sums. This includes boundedness,
the first moment, positive contacts and stationarity, energy and
influence comparisons, ratio intervals and the extra sign certificates. [Stability.lean](Stability.lean)
checks the finite optimality and clipping inequalities, support and
channel algebra, degree and ratio implications, and a sign bound
used in the limiting argument. The [workflow](../../../.github/workflows/parallax-math025-lean.yml)
pins Lean and Mathlib 4.19.0 and checks 25 declarations.

Identifying these sums with cube observables, the symmetry reduction,
the physical encoding, the angular density and Bernstein arguments,
and the scaling proof remain written mathematics. The [audit](audit.py)
recomputes the six certificates in a different polynomial basis.
[Additional tests](../../../tests/test_parallax_math025.py) include
mutated certificates and direct physical channel checks. These are
same-author tests. Independent reproduction and review are pending.
