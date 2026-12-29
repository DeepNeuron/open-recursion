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

# PARALLAX-MATH-013 · Controller Compression and Hierarchical Rigidity

How much degree does a chain of switches require? Iterate the derivative
experiment from [MATH-012](../math012/README.md). After each step a
measurement can transform the response without expanding scalar
differences. Each descendant follows the transformed row of its parent.

**A degree-two input can produce switches at arbitrarily large depth.**
The fraction of variance still present at depth $k+1$ is at most
$(d-1)/k$. The integrated squared response over all depths is bounded
by the original total influence.

| Question | Result |
| --- | --- |
| What happens without nonlinear measurements? | Raw depth $k$ recovers exactly the mass at degrees at least $k$. |
| Can a measurement escape this cutoff? | A fixed soft threshold does. A radius-dependent gate on two blocks of $m$ bits attains the tail bound at depth $m+1$ for odd $m\ge3$. |
| Can recursion amplify the chance of finding a fixed controller list? | Its first-hit probability is bounded by the original fraction of Fourier weight touched. Identity measurements attain equality. |
| Can we replace an adaptive controller with a fixed one? | If adaptive success is $p$ and the replay matrix has rank $s>0$, one fixed list succeeds with probability at least $p/s$. The result is sharp at a singleton budget. |

[Proof and definitions](PROOF.md) · [Open step for Song–Yue](PROOF.md#6-what-remains-for-songyue)
· [Registration](../../../prereg/PRE-3113.yaml) · [Result](../../../results/RES-3114.yaml)

## Try a replay

Use the raw paths of $(x_1x_2+x_3x_4)/2$. The first label reveals its
mate. An adaptive observer always chooses that mate. Each of the four
fixed singleton lists succeeds a quarter of the time.

~~~python
from fractions import Fraction as Q
from compress import compress, replay

labels, table = replay({3: Q(1, 2), 12: Q(1, 2)}, {1: 2, 2: 1, 4: 8, 8: 4})
basis, coefficients, winner = compress(table)
assert len(basis) == 4
assert sum(table[i][i] for i in range(4)) == 1
assert sum(row[winner] for row in table) == Q(1, 4)
~~~

Run the example in this directory. Coordinates are one-hot integers and
lists are unions of these bits. The matrix contains joint probabilities.
Normalizing rows separately would change the theorem. [compress.py](compress.py)
selects columns by exact basis exchange. The example uses a much smaller
budget than the one allowed in the conjecture.

## Verification

- [Hierarchy.lean](Hierarchy.lean) checks paired contraction, finite
  centering, mask splits, telescoping, degree and controller budgets,
  the equality plateau and a monotone mixture inequality. In Lean
  index zero denotes the first incoming energy and the root influence.
- [Replay.lean](Replay.lean) checks extraction from supplied coefficient
  witnesses, the diagonal obstruction, conversion to the influence
  ratio and finite gate calculations. Both files together have 22
  axiom checks. [PROOF.md](PROOF.md) supplies the Walsh and integral
  arguments, the path law, the gate constructions, the existence of
  the bounded-coefficient basis by determinants, and theorem assembly.
  A full formalization and external reproduction are outstanding.
- [audit.py](audit.py) compares [vertex recursion](hierarchy.py) with
  independent mask calculations on 6,558 ternary tables. The three-bit
  experiment uses probabilities $(77,256,45)/378$ on radii $(0,3/4,1)$.
  The first two moments of squared radius agree with uniform squared
  radius. This preserves the single-step budget on three bits. It
  does not integrate arbitrary nonlinear gates exactly. The continuous
  soft-threshold example is computed separately by piecewise integration.
  See [exact output](panel.json).
- [Additional tests](../../../tests/test_parallax_math013.py) exercise
  all 512 binary three-by-three matrices, basis exchange, the paired
  observer, fixed-list replay and invalid inputs. These are same-author
  checks outside the registered experiment.

Run from the repository root with CPython 3.12 and Lean 4.19.0 plus
a clean Mathlib v4.19.0 checkout with the required cache imports.

~~~sh
python3 research/parallax/math013/audit.py | diff -u research/parallax/math013/panel.json -
python3 -m pytest tests/test_parallax_math013.py -q
bash research/parallax/math013/check-lean.sh /path/to/mathlib4
~~~
