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

# PARALLAX-MATH-006 · Representation-Adapted Influence and Synthesis

**Can an iterative search discover better coordinates?** Yes for some
inputs. **Can even unlimited independent parity search always expose a
constant fraction of variance through this weighted symmetry test?** No.
[The proof](PROOF.md) exhibits failure even inside the
[MATH-005 reduction](../math005/REDUCTION.md) with 100% additive capture
and vanishing maximum influence. This answers a question proposed in
our partial-symmetry notebook. The optimal [Song–Yue influence bound](https://hexagonmath.org/2612.03302v1)
remains outside the result.

## What the search learns

We synthesize invertible parity coordinates by composing binary column
operations. At every candidate we refit all sign masks and all partitions
for the weighted projection in [§2](PROOF.md#2-the-sufficient-inequality).
The representation is explicit and can be replayed. This is a finite
program search with a fixed grammar. Computing the input spectrum already
gives the actual maximum influence. The scientific objective here is to
find and test a **proof witness**, not to estimate an unknown statistic.

An integer column denotes the original bits flipped by changing one
latent bit, least significant bit first. Sorting columns removes
permutations of latent coordinates, which preserve the optimized score.
The admissible cost is $\ell D^2\le4d^2$ for maximum column weight
$\ell$, transformed degree $D$ and original degree $d$. Constant inputs
score zero. All comparisons use exact integer or rational arithmetic.

| Search on all 256 three-bit sign tables | Matches to exhaustive optimum | Status |
| --- | ---: | --- |
| Best strictly improving single XOR | 232 | Registered |
| Look ahead two feasible single XORs | 248 | Exploratory |
| Replace a column by its XOR with any subset of the others | 240 | Exploratory |
| Two-step lookahead with those compound moves | 256 | Exploratory |

The [plan](../../../prereg/PRE-3106.yaml) predates the panel.
[Results](../../../results/RES-3107.yaml) and [exact witnesses](panel.json)
include 104 strict improvements over identity, 24 misses and a longest
accepted path of two moves. In the first gain the columns change from
$(1,2,4)$ to $(1,3,4)$, reducing degree from three to two and cost
from nine to eight. The score rises from $469225/241864704$ to
$625/73728$. Improvements concern a sufficient lower bound on the
original influence. The underlying function stays fixed.

The oracle recomputes the transformed table on vertices, averages over
group weight classes there, then takes direct character sums. All
$256\times28$ comparisons agreed with the spectral optimizer including
feasibility. Separately every one of 20,160 ordered four-bit bases
preserved the flat product spectrum. Both implementations have the same
author. Neither constitutes external reproduction.

## What broke

* For $(-1,-1,-1,1,-1,1,1,-1)$ every simple neighbor scores worse.
  A two-step search can reach the optimum.
* For $(-1,-1,-1,1,1,-1,-1,-1)$ all six simple neighbors cost 18,
  above the cap of 16. A compound move directly reaches $(1,2,7)$
  at cost 12. The eight isolated starts account for all cases where
  no feasible path of simple moves reaches an optimum, even if the
  score is allowed to decrease.
* We then stress-tested the adapted method using CPython 3.12,
  seed 3106 and up to 24 four-bit sign tables, stopping at the first
  miss. On draw nine, $(1,1,-1,1,-1,-1,-1,-1,-1,1,1,1,1,-1,-1,-1)$,
  even two compound steps stop at identity. Three recover the best
  score among all 840 sorted bases at $(1,3,6,10)$. This attack
  uses the same scoring implementation throughout. It gives a witness,
  with no estimate of a population success rate.

## Verification map

[Representation.lean](Representation.lean) checks nine finite lemmas.
The first two come from the exploratory partial-symmetry notebook.

| Lemmas | Scope |
| --- | --- |
| counting, level | Orbit identity from the count relations and assigned-row Cauchy–Schwarz |
| transfer, weight | Cost transfer algebra and the geometric upper bound on a multiplier |
| splitMoment, moment, pivot, aggregate | Binary moment recursion, projection under a supplied bijection, and a finite mixture estimate |
| cover | Summation of a raw coordinate cover with bounded charges |

The construction of the bijections, Walsh identities, analytic estimates,
recursive family and resulting universal negative theorem are written
mathematics. Lean does not certify the complete argument, the Python
search or priority. No claim of a first result in the literature.

Run the following in this directory with Python 3.12. The final command
requires Lean 4.19.0 and a clean Mathlib v4.19.0 checkout with dependencies
and compiled imports. The script checks the Mathlib revision, builds in
a fresh directory with warnings fatal and checks each printed axiom list.

~~~sh
python3 audit.py | diff -u panel.json -
python3 extensions.py
python3 attack.py
bash check-lean.sh /path/to/mathlib4
~~~

Next, screen inputs for low-rank spectral concentration using
[§5](PROOF.md#5-what-the-obstruction-suggests). Search on the remaining
cases and compare each new move against exact optima on separate inputs.
This proposal has no general guarantee.
