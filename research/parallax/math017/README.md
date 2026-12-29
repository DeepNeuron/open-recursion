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

# PARALLAX-MATH-017 · Intermittency and Singular Limits

Can a bounded polynomial lose normalized noise stability in the limit,
have derivatives supported on exponentially rare inputs, and still
have tiny individual influences?

**Yes for both absolute influence and influence divided by variance.**
Take the average of $m$ disjoint copies of a product of $d$ pair
averages. Let both parameters grow. The support fraction is $2^{1-d}$
and $M/V=1/(2m)$, but the Song–Yue ratio $R=d^2M/V^2=d^2 2^{d-1}$
diverges.

**There is an obstruction at the conjectured scale.** If the variance
fraction on masks made entirely of derivative rows with support
strictly below $(5/4)2^{1-d}$ is $\delta$, then

$$
R\ge \delta^2 2^{d-1}/(16d^2).
$$

The mechanism is rigidity near minimum support. A real cube polynomial
of degree $r$ with support strictly below $(5/4)2^{-r}$ depends on at
most $2r$ variables. Equality in the cutoff can fail this conclusion.
The proof also gives a weaker locality bound up to a factor of $3/2$.

For approximate rare sets of probability at most $p$ at all radii,
a separate estimate allows energy leakage $\varepsilon$. Let $\beta$
be the energy fraction retained by projecting each derivative onto
a fixed coordinate block, with each coordinate in at most $C$ blocks.
Then $\beta\le\pi^2 d C\sqrt{pR}+\sqrt{\varepsilon\beta}$.
The unrestricted conjecture remains unresolved here.

[Arguments and limitations](PROOF.md) · [Registration](../../../prereg/PRE-3117.yaml)
· [Result](../../../results/RES-3118.yaml) · [Exact output](panel.json)

## Verification

From the repository root run

~~~sh
python3 research/parallax/math017/audit.py | diff -u research/parallax/math017/panel.json -
python3 -m pytest tests/test_parallax_math017.py -q
bash research/parallax/math017/check-lean.sh /path/to/clean/mathlib4
~~~

Use Lean 4.19.0 with the corresponding pinned Mathlib checkout and
cached imports as in [CI](../../../.github/workflows/parallax-math017-lean.yml).
[Intermittency.lean](Intermittency.lean) checks 16 lemmas, including
finite Cauchy estimates, projection from orthogonality, congestion
from supplied prices, the rare-set split and scale algebra, fiber and
pattern counts given the moment hypotheses, and copy normalization.
It checks the named axiom lists with warnings treated as errors.

The Walsh and fiber constructions, moment inversion, graph coloring,
analytic estimates, price theorem application, product family and
asymptotic implications are written arguments. The full support
theorem and Song–Yue are not formalized here.

[Exact controls](audit.py) use direct vertex and spectral calculations
on 72,095 small tables for the support tests, 16,256 block systems
and eight product instances. These are same-author cross-checks.
The wider support range, the event-free estimate and additional
[regression tests](../../../tests/test_parallax_math017.py) are outside
the preregistered panel.
