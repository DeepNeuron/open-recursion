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

# PARALLAX-MATH-012 · Adaptive Localization and Interaction Rigidity

Can we detect the inputs that change which other coordinates matter?
Resample a fixed set, leave the rest untouched, then measure changes
in derivatives **outside** the resampled set. The measurements include
all radii with uniform squared radius. [Definitions and proofs](PROOF.md)

## Results

- **A sharp quarter.** For any proposed set, some subset exposes at
  least one quarter of the nonlinear Fourier mass touched by the
  original set. This uses signed responses. Dense quadratics show
  that even optimal thinning cannot improve the universal constant.
- **Magnitude switching.** After soft thresholding at $V/(8d)$, some
  unrestricted set changes outside response magnitudes with score
  at least $(1/8-\sqrt R/2)V$, where $R=d^2M/V^2$. As $R$ goes to
  zero, such a set must grow faster than $d^2/V$. This is a collective
  effect. A single bit can have tiny influence.
- **The remaining problem.** Together with linear mass, constant-fraction
  detection by at most $\lceil d^2/V\rceil$ controllers for some fixed
  positive soft threshold in units of $V/d$ is equivalent to the
  [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1), by
  [MATH-007](../math007/PROOF.md). The equivalence uses signed readings.
  Neither a resolution nor a priority claim is made here.

## Try the controller search

From this directory, run the following in Python. Bit masks represent
subsets. Each weight is split among response rows before searching.
The search takes a rational spectrum or an explicit weighted list of
which coordinates affect each response. No access to hidden labels
is required.

~~~python
from controllers import raw_edges, discover

# f = (a + b + c - abc)/2, represented at twice its actual scale
edges = raw_edges({1: 1, 2: 1, 4: 1, 7: -1})
greedy, controllers, covered, outside = discover(edges, budget=2)
assert 6 * outside == 4
~~~

**Why thin?** Selecting both bits of a single pair leaves no outside
response. Selecting either bit exposes half the pair's mass. Parity
can change the sign of a response while leaving its magnitude fixed.
Three-bit majority changes the magnitude too.

## Verification

[Registration](../../../prereg/PRE-3112.yaml) · [Result](../../../results/RES-3113.yaml) · [Exact panel](panel.json) · [Regression tests](../../../tests/test_parallax_math012.py)

The registered audit compares direct interpolation on vertices with a
separate Walsh calculation on 6,558 nonconstant tables. It includes
52,464 integrated comparisons and 104,928 fixed-radius comparisons.
The quarter inequality attained equality with positive weight in 14,544
fixed-radius cases. In 1,848 cases magnitude ignored a signed effect.
These are same-author cross-checks on a previously explored domain.

| File | Scope |
| --- | --- |
| [Rigidity.lean](Rigidity.lean) | Soft threshold order, contraction, loss, retained energy, finite sums, conditional centering, pair witnesses, weighted averaging, extraction of one list, per-mask algebra, influence budget and numerical implications under stated premises |
| [PROOF.md](PROOF.md) | Walsh and integral identities, trigonometric estimate, construction of the random subset, asymptotic sharpness, greedy approximation and transfer via MATH-007 remain written arguments |
| [controllers.py](controllers.py) | Greedy coverage and deterministic thinning of explicit rational edges |
| [audit.py](audit.py) | Exact integer checks at radii 1/2 and 1 plus integrated raw scores on three bits |

Run from the repository root with Python 3.12 and a clean Mathlib
v4.19.0 checkout with compiled dependencies.

~~~sh
python3 research/parallax/math012/audit.py | diff -u research/parallax/math012/panel.json -
python3 -m pytest tests/test_parallax_math012.py -q
bash research/parallax/math012/check-lean.sh /path/to/mathlib4
~~~
