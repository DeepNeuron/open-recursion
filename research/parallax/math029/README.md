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

# PARALLAX-MATH-029 — Collective Frustration and Cross-Profile Compatibility

**Yes.** At the same population, two order-eleven profiles can each
carry 0.040 separately. Their sum must be below 0.069 in magnitude
when they share one bounded readout at physical degree 80. Even
allowing the other profiles and lower orders to adjust cannot make
0.080 fit. The individual examples here are polynomials on fixed
populations. The [proof](PROOF.md) also gives a separate pair of
globally bounded physical examples on specified sets of sites.

The shared evaluations have a consequence for the 441-block wave.
**At degree 80, at least one eleven-sign interaction must depend on
branch flags outside its eleven sites.** This is required even if all
other sign orders can use arbitrary information within the degree cap.
The interaction must have between 3 and 10 cubic branches. The
quantitative statement is a lower bound on a sum of changes across
profiles.

| Signal budget at degree 80 | Bound |
|---|---:|
| Required magnitude of the full order-eleven signal | > 0.524 |
| 39 expensive profiles, separate grids in MATH-028 | < 0.481 |
| Same 39 profiles, shared grids | < 0.3833 |
| Required net magnitude from profiles of cost at most 12 | > 0.1407 |
| All 73 profiles of cost 11 through 14, shared grids | < 0.4727 |
| Required net magnitude from cost at most 10 | > 0.0513 |
| Required aggregate change with the outside flags | > 0.0100 |

Here cost means the number of cubic branches on the eleven selected
sites. Net magnitude is the absolute value **after** summing the signed
contributions. The two shared bounds overlap. The required aggregate
change compares each uniform coefficient with a specified sample of
that same coefficient.

The full physical interval stays **80–89**. The restricted model
without this outside dependence has lower bound 81. Its upper bound
is not determined here. These results concern the prescribed band
and output box on a fixed instance. They leave the general
[Song–Yue conjecture](https://hexagonmath.org/2612.03302v1) open.

[Argument and controls](PROOF.md) · [Preregistration](../../../prereg/PRE-3529.yaml)
· [Result](../../../results/RES-3529.yaml) · [Tests](../../../tests/test_parallax_math029.py)

## Replay

Use Python 3.12 with assertions enabled and Lean 4.19.0 from the
repository root. Verification needs no optimizer.

~~~sh
python3 research/parallax/math029/audit.py
python3 -m pytest tests/test_parallax_math029.py -q
bash research/parallax/math029/check-lean.sh
~~~

Python evaluates the rules on the full allowed character basis.
Lean checks the integer monomial identities, sign grids, partitions,
upward-rounded costs, phase interpolation and scalar inequalities.
[emit.py](emit.py) converts the data to integer declarations.
The physical reductions, coefficient extraction, harmonic argument
and fixed-population construction are written proofs. The work is
same-author with independent arithmetic routes and no external review.
