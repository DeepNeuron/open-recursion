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

# PARALLAX-MATH-007 · Adaptive Representation and Certificate Discovery

[MATH-006](../math006/PROOF.md) found functions whose weighted symmetry
score stays small in every independent parity basis. Here the search
changes the observable. It asks how much Fourier variance can be reached
through a limited set of coordinates, and how much can be certified by
spreading a budget across them.

**Main result.** The [written proof](PROOF.md) gives equivalent forms
of the [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1).
At budget $L=d^2/V$, a constant fraction of spectral mass must meet
some $\lceil L\rceil$ coordinates if and only if the conjecture holds
uniformly. A fractional version returns both a lower bound on maximum
influence and a bounded function certifying a limit on the search.
The outstanding step is to establish a uniform positive fraction or
construct a sequence on which it tends to zero.

## What the optimizer builds

A token assigned to bit $i$ increases the load on every Fourier
interaction containing $i$. The hard score counts an interaction the
first time it is reached. The fractional score gives it credit
$t/(1+t)$ at load $t$. Repeated hits have diminishing returns.
[Synthesis](synthesis.py) changes the allocation one token at a time
and returns a path. It also builds a new function $g$ by dividing each
Fourier coefficient by $1+t$. This filter preserves the original range
and degree bound.

Why keep the function? For any budget $L$ the **best continuous score**
equals the smallest possible value of

$$
\mathbb E(f-g)^2+L\max_i I_i(g).
$$

So a good approximation with very small influences would certify failure
of every allocation. For a candidate allocation the difference between
these two scores is computable. A zero gap proves global optimality over
the continuous simplex. A positive gap is an upper bound on the possible
improvement. No global solver is needed to check the certificate.

At the conjectured scale, a stalled search with at least $\lceil L\rceil$
tokens is within a factor four of the continuous optimum. A fixed token
count can miss almost everything on larger cubes, even for a linear
mean. See [§§5–6](PROOF.md#5-a-guarantee-for-any-stalled-token-search).

## Registered panel

[PRE-3107](../../../prereg/PRE-3107.yaml) was published before the
run. [RES-3108](../../../results/RES-3108.yaml) records the artifact
hashes. The [panel](panel.json) includes the first witnesses and exact
rational scores. Each row uses 12 tokens. The three-bit enumeration
excludes two constants from the comparisons. The four-bit panel uses
512 draws with replacement and contained no constants.

| Panel | Budget | Strict gains over uniform | Grid misses | Zero continuous gap |
| --- | --- | ---: | ---: | ---: |
| 254 nonconstant three-bit tables | 2 | 204 | 0 | 206 |
| Same | $d^2/V$ | 204 | 0 | 158 |
| 512 four-bit draws | 2 | 500 | 2 | 115 |
| Same | $d^2/V$ | 497 | 3 | 44 |

Greedy hard coverage missed the best pair on 8 and 32 inputs respectively.
The [vertex audit](audit.py) uses midpoint averaging and edge differences
to check the hard scores, resolvent equation, boundedness and dual gap.
It compares every final score with the exact grid optimum and checks
the influence bound even at that optimum.

## Exploratory attack after the first misses

The [second implementation](attack.py) uses truth-table bit counts,
weak compositions via bars and a residual minimization objective. It
imports neither registered implementation. All 65,534 nonconstant
four-bit sign tables reduce to 2,260 distinct vectors of squared
nonconstant coefficients. The two exhaustive budgets were evaluated
on every such spectrum and all 455 allocations. The [output](attack.json)
counts tables for search failures and distinct spectrum-allocation
pairs for local-optimum statistics.

| Budget | Strict ascent misses | Misses allowing plateau traversal | Strict suboptimal local maxima | Worst local / grid optimum |
| --- | ---: | ---: | ---: | ---: |
| 2 | 352 | 0 | 0 of 4,646 local maxima | 285/286 |
| $d^2/V$ | 672 | 192 | 18 of 4,508 local maxima | 474/475 |

Every suboptimal local maximum in this enumeration had a strictly
better allocation within two transfers. We checked this last repair
after observing the plateau failures. No general two-transfer theorem
or improvement on the unrestricted influence bound is claimed.

## Verification map

| File | What is checked |
| --- | --- |
| [Adaptive.lean](Adaptive.lean) | Thirteen real and finite-sum lemmas covering the budget, dual bound, gap, transfer, rounding and local comparison algebra. |
| [Witness.lean](Witness.lean) | Direct computation of the spectrum for table 447, and separately all nine comparisons and an improving two-token move with exact scores for its explicit score formula. |
| [Tests](../../../tests/test_parallax_math007.py) | Both replays, strict and plateau witnesses, independent rescoring of attack examples, and rejection of a corrupted residual. |

The identification of the finite arrays with Walsh data, the maximum
principle, continuous optimizer argument, probability interpretation of
rounding, and assembly into the full equivalence remain written proofs.
The witness score formula is transcribed from the computed spectrum.
All implementations are by the same contributor. This is a report with
no claim of priority or external reproduction.

## Reproduce

Use CPython 3.12 in this directory. The Lean script takes a clean Mathlib
v4.19.0 checkout with its dependencies and compiled imports. It checks
the revision and Lean version, compiles in a fresh directory with warnings
fatal, and compares each theorem's printed axiom list.

~~~sh
python3 audit.py | diff -u panel.json -
python3 attack.py | diff -u attack.json -
bash check-lean.sh /path/to/mathlib4
~~~
