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

# PARALLAX-MATH-014 · Effective Rank and Collective Controller Geometry

Many adaptive lists can be individually poor while collectively pointing
to the same coordinates. Which matrix reveals that structure?

**Credit each success to one coordinate that actually appeared.**
Make a matrix $F$ with rows for the chosen lists and columns for those
witness coordinates. Its entries are square roots of joint success
probabilities. Each row uses at most $K$ coordinates. Write $p$ for
adaptive success, $H_K$ for the sum of the largest $K$ squared column
norms and $r_{\rm eff}$ for the participation ratio of $FF^\top/p$
when $p>0$.

| Question | Result |
| --- | --- |
| How much can $r$ orthogonal modes capture? | At most the mass in the largest $rK$ witness columns. This is sharp. |
| Can we actually build a fixed list? | Yes. Select the top $K$ coordinates and thin them deterministically. Success is at least $H_K/4\ge p/(4r_{\rm eff})$. The factor four is sharp. |
| Can we just use stable rank on the old square replay? | No. A bounded quadratic has stable rank approaching one, perfect adaptive success and vanishing recovery at width two. |
| What does this give for Song–Yue? | At $K=\lceil d^2/V\rceil$, the maximum influence is at least $pV^2/(2r_{\rm eff} d^2)$. The uniform existence of a useful observer in the low-linear-mass regime remains open. |

[Proof and examples](PROOF.md) · [Open step](PROOF.md#6-the-remaining-songyue-question)
· [Previous experiment](../math013/README.md) · [Registration](../../../prereg/PRE-3114.yaml)
· [Result](../../../results/RES-3115.yaml)

## Try the six-sign example

Draw a uniformly random ordered pair of different labels. After seeing
the first label choose all other labels. Each original list, used
without seeing the first label, succeeds on only 5 of 30 paths.
A balanced split succeeds on 9. A path succeeds if it starts outside
the list and later enters it.

~~~python
from itertools import combinations
from research.parallax.math014.collective import pairs, select

graph = dict.fromkeys(combinations(range(6), 2), 1)
menu = {i: set(range(6)) - {i} for i in range(6)}
top, fixed, mass, won = select(menu, pairs(graph, menu), 5)
assert (mass, won) == (25, 9)
~~~

The inputs to [select](collective.py) are successful atoms of the form
(chosen row, first label, witness, joint weight), with one assignment
per success under a common law. Use integer counts or exact fractions.
The caller supplies valid path data. The returned score counts only
certified directed crossings and can underestimate true fixed success.

## Choosing the target from Fourier weights

[Section 7](PROOF.md#7-eliminate-the-observer-for-the-top-mass-objective)
shows that the best top witness mass over all the allowed hierarchies
is exactly a weighted coverage problem. Delete a uniformly random
member of each nonempty mask. Seek a target hitting the remaining
labels. On observing the first label, erase it from the target list.
This realizes every later hit without inspecting future labels.

[coverage.py](coverage.py) greedily covers the weighted masks and
then constructs a fixed list. Its guaranteed fraction of the optimal
witness mass is $(1-1/e)/4$. This is a post-registration extension.

~~~python
from research.parallax.math014.coverage import greedy_tail

target, fixed, covered, won = greedy_tail(
    {frozenset(edge): weight for edge, weight in graph.items()}, 5)
assert 4 * won >= covered
~~~

## Verification

From the repository root run

~~~sh
python3 research/parallax/math014/audit.py | diff -u research/parallax/math014/panel.json -
python3 -m pytest tests/test_parallax_math014.py -q
bash research/parallax/math014/check-lean.sh /path/to/clean/mathlib4
~~~

For Lean use v4.19.0 with Mathlib at the matching tag and cached
imports, as in the [workflow](../../../.github/workflows/parallax-math014-lean.yml).
Warnings are fatal and the script checks 23 axiom lists.

* [Frames.lean](Frames.lean) proves the finite orthonormal-frame theorem
  with supplied supports and a top set separated by a threshold. It
  proves Bessel, the row budget and the overlap bound directly.
* [Extraction.lean](Extraction.lean) checks single charging, averaging
  given the per-edge marginal, finite selection, the binary decision
  inequality, participation and influence algebra, and identities
  used in the controls. It also checks first-label erasure for a fresh
  tail, aggregation given the pointwise coverage bound, and iteration
  given one-step gap decay.
* The path models, construction of the fair coin law, spectral
  interpretation, asymptotic examples, algorithmic induction and
  Song–Yue equivalence are written arguments. Lean does not verify
  Python, the entire reduction or a solution to the conjecture.

[The exact audit](audit.py) checks both nontrivial spectral bounds
by principal minors on all 4,095 nonzero binary three-by-four matrices.
For Gram matrix $G$ and trace $p$, it tests $H_K I-G$ and
$G-(p-H_{2K})I$ for positive semidefiniteness. It also checks purity.
Among 81,648 four-vertex graph and policy cases, 78,678 had positive
mass. The smallest certified fraction of top-two mass was one half.
The asymptotic quarter example requires a different family. Separate
calculations use Walsh sums from truth tables, direct cuts and explicit
square replay tables. [Regression tests](../../../tests/test_parallax_math014.py)
also compare conditional expectations to complete coin enumeration.
These are same-author cross-checks on finite panels. See
[panel.json](panel.json) for the exact results.
