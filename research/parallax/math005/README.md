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

# PARALLAX-MATH-005 · Epistemic Holonomy and Invariant Discovery

**What can an interleaved probe reveal that all grouped probes miss?**
In the fixed qubit endpoint experiment, one coefficient of a quadratic
form is invisible to every grouped word. ABA determines it. On the
Boolean cube we study a different measurement, alternating conditional
averaging with multiplication by a sign. The analogies are useful for
choosing probes. The two mathematical arguments are independent.

| Read | Main result |
| --- | --- |
| [Endpoint identification](HOLONOMY.md) | Rank five to six, a recovered metric and a destructive measurement control. |
| [Finite reduction §§1–3](REDUCTION.md) | It suffices to prove Song–Yue at variance between 0.04 and 0.10 with at least 85% additive capture and symmetry under whole-block permutations within two halves. |
| [Asymptotic version and attacks §§4–6](REDUCTION.md) | The earlier 0.43–0.44 variance window follows separately by a limit. A recursive example defeats both conditional first responses and a fractional block sensitivity shortcut. |

Additive capture means the variance carried by the **sum** of the separate
one-block means. Block widths are unrestricted. A bound for permutations
of individual bits within a block would address a different class.
The unrestricted [Song–Yue question](https://hexagonmath.org/2612.03302v1)
is not settled here. No claim of priority or external review.

## What was checked

The [plan](../../../prereg/PRE-3105.yaml) was registered before this
panel. A prior exploratory notebook had already examined one readout
shear and a different amplifier scaling. The [result](../../../results/RES-3106.yaml)
preserves the counts and artifact hashes.

* Both signs and 27 shears gave 54 exact fits and 26,784 correct
  predictions at lengths 4 through 8. Complete intermediate dephasing
  removed the rank gain.
* For ten sign-cube examples, count convolution with a binomial sine
  expansion agreed exactly with a paired walk and polynomial recurrence.
  The smallest observed capture was about 99.79%. The finite proof
  guarantees at least $196/225$ under its hypotheses.
* [Regression tests](../../../tests/test_parallax_math005.py) add direct
  bit flips on eight bits and small exact polynomial checks. Both
  evaluators and the attacks are by the same contributor.

## Lean boundary

[Discovery.lean](Discovery.lean) works over the reals. The named checks
use only standard Lean axioms. The main results and their premises are
listed below.

| Declaration | Scope |
| --- | --- |
| identify, blind, preserve | Five scaled endpoint constraints, the last independent equation, invisibility on the two planes and preservation by A and B. |
| conserve, pointwise | Conserved quadratic form for a polynomial recurrence and its polynomial approximation inequalities, at every step. |
| capture, finiteWave | From finite weighted moments, one projection identity and contraction, obtain the output variance window and at least 85% capture. |
| edge | Squared Lipschitz estimate on the half interval, derived from the same quadratic form. |
| transfer | Scalar implication from the restricted conjecture bound and edge scaling to the seed bound. |

The identification of the recurrence with a signed Chebyshev polynomial,
choice and construction of independent copies, Fourier degree, product
moment calculation, block projection identity, passage from pointwise
differences to influences and the assembly of the reduction are written
proofs. The asymptotic argument, attacks and physical interpretation
are also on paper. No end-to-end Lean claim is made.

## Replay from the repository root

Use Python 3.12 and the repository test dependencies. The panel itself
uses the standard library only. For the separate Lean check use Lean
4.19.0 and a clean Mathlib v4.19.0 checkout with dependencies and
compiled imports. The script checks its commit and the printed axioms.

~~~sh
python3 research/parallax/math005/audit.py | diff -u research/parallax/math005/panel.json -
python -m pytest tests/test_parallax_math005.py -q
bash research/parallax/math005/check-lean.sh /path/to/mathlib4
~~~
