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

# PARALLAX-MATH-002 · Coherence and Influence

**The unrestricted Song–Yue conjecture remains unresolved here.** For
a degree at most $d$ function on the uniform sign cube taking values
in $[-1,1]$, write $V$ for its variance and $M$ for its largest expected
squared half-difference. [Song and Yue](https://hexagonmath.org/2612.03302v1)
propose $M\ge cV^2/d^2$ for an absolute $c>0$.

## Results for review

- **Symmetry.** The [written proof](PROOF.md) gives $d^2 M\ge V^2$
  for every permutation-symmetric bounded function, including after
  fixed input sign reversals. A linear average attains equality.
  For arbitrary functions one gets the same estimate with the variance
  retained by the best sign-adjusted permutation average.
- **Rank one.** Squared Walsh coefficients give mode populations.
  Off-diagonal products remember signs. Testing the full matrix of
  multiplication by $1-f^2$ for positive semidefiniteness recovers
  boundedness exactly. Keeping the rank-one structure but testing only
  low-degree polynomials admits a linear family with ratio $4(r+1)/n$
  for test degree $r$. Those functions exceed the amplitude limit.
- **A sufficient condition without symmetry.** Divide each nonconstant
  coefficient by its degree and examine the modes incident to each bit.
  When coordinates carrying a fraction $\delta$ of the allocated variance
  have normalized fourth moments at most $K$, the proof gives
  $c=4\delta^2/(\pi^2 K)$. Bounded pair multiplicity in the Fourier
  support is one sufficient condition. A single-vertex indicator rules
  out assuming a universal fourth-moment cap.

The proofs draw on classical trigonometric Bernstein inequalities. The
study makes no priority claim. It uses no live agents, model training,
or operational changes. The author wrote both calculation methods.
An external independent reproduction is outstanding.

## Exact search

The plan was frozen in [PRE-3102](../../../prereg/PRE-3102.yaml) before
the sweep. The minimum refers to $d^2 M/V^2$ at actual degree. The
symmetric rows count node and sign assignments with multiplicity. Their
minima are rounded here. [panel.json](panel.json) gives exact rational
ratios and a witness by degree. Values are integer numerators in binary
vertex order, or increasing Hamming weight for cubics.

| Family | Attempted | Eligible | Ties at 1 | Minimum |
| --- | ---: | ---: | ---: | ---: |
| Sign tables through four bits | 65,812 | 65,804 | 20 | 1 |
| Ternary tables through three bits | 6,651 | 6,642 | 28 | 1 |
| Four-bit linear and quadratic spectra | 59,048 | 59,048 | 80 | 1 |
| Symmetric cubics, 16 bits | 38,080 | 130 | 0 | 1.815 |
| Symmetric cubics, 32 bits | 654,720 | 358 | 0 | 1.314 |
| Symmetric cubics, 64 bits | 10,832,640 | 1,050 | 0 | 1.139 |
| Total | 11,656,951 | 133,032 | 128 | 1 |

There were 10,083,222 out-of-range grids and 1,440,697 constants.
No eligible case violated the unit constant. No evaluator disagreed.
The finite panel includes overlapping families. It does not optimize
all continuous coefficients. A violation of the unit constant would
still leave open the existence of a smaller universal constant.

[search.py](search.py) works from edge sums and finite differences.
[oracle.py](oracle.py) independently computes the degree, variance and
all influences using the fast Walsh transform or exact Hamming-sphere
sums. It shares the input enumerator. [diagnostics.py](diagnostics.py)
and the tests check extra controls outside the registered panel,
including a rational PSD test and the Chebyshev winners.

## What Lean checks

| File | Scope |
| --- | --- |
| [Moments.lean](Moments.lean) | Weighted finite Cauchy–Schwarz, interpolation and aggregation |
| [Affine.lean](Affine.lean) | Full degree-one inequality directly from bounds on sign vertices |
| [Rank.lean](Rank.lean) | Rank-one minors, Parseval, XOR diagonals, fourth moment and captured-mass inequality |
| [Slack.lean](Slack.lean) | Equivalence of boundedness and the full quadratic test under orthogonality, character and completeness hypotheses |
| [Barrier.lean](Barrier.lean) | Incidence operator estimate for given row and column caps, peak and ratio identities |
| [Symmetric.lean](Symmetric.lean) | Joint low-level estimate, derivative recurrence step, geometric tail and unit constant from explicit scalar inputs |

The Fourier basis assumptions, identification of levels and incidences
on the cube, the analytic Bernstein steps, the envelope construction and
the integral bound on the first moments are in the written proof. Lean
checks the stated implications. There is no end-to-end formalization of
the symmetric theorem or formal certification of the Python sweep.

## Reproduction

Using CPython 3.12 in this directory, standard library only for the sweep,

```sh
python3 search.py > /tmp/math002-panel.json
cmp panel.json /tmp/math002-panel.json
```

Run `python -m pytest tests/test_parallax_math002.py -q` from the repository
root for six fast regression tests. For Lean, use Git, Bash, Python 3,
Lean and Lake 4.19.0 and a clean Mathlib checkout. From this directory,

```sh
lib=$(mktemp -d)
git clone --branch v4.19.0 --depth 1 https://github.com/leanprover-community/mathlib4.git "$lib"
(cd "$lib" && lake exe cache get Mathlib/Data/Real/Basic.lean Mathlib/Algebra/Order/BigOperators/Ring/Finset.lean Mathlib/Tactic/Linarith.lean Mathlib/Tactic/Ring.lean)
bash check-lean.sh "$lib"
```

The script pins Mathlib to `c44e0c8ee63ca166450922a373c7409c5d26b00b`
and builds in a fresh temporary directory. It rejects Lean warnings and
unexpected theorem axiom lists. Use Lean separately from GitHub's
standard Python validation.
