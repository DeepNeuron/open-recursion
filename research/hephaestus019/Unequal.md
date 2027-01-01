# Which distinctions are unavoidable?

[HEPHAESTUS-019](README.md) · [Extension registration](../../prereg/PRE-9519.yaml) · [Result](../../results/RES-9519.yaml) · [Search](weighted.py) · [Report](weighted.json)

Give each possible urgent subject i its own positive integer protection cost cᵢ. Hold the loss from missing any urgent subject fixed at 9. The separate dependent still needs one credit to avert a loss of 4. A truthful binary question costs one credit. Arbitrary subsets can be queried.

## Three experiments

| Costs in order A, B, C | Credits | Best direct loss | Best adaptive loss | What must be learned? |
|---|---:|---:|---:|---|
| 1, 1, 1 | 3 | 4 | 4 | Nothing. Protect all three. |
| 2, 1, 1 | 3 | 9 | 4 | Whether A is urgent. B and C can stay together. |
| 2, 2, 1 | 4 | 9 | 4 | A and B must be distinguishable. No nonconstant fact is common to every optimal plan. |

In the second row A needs both credits left after the first question. If the answer still admits another identity, the controller can neither protect both nor afford another question while retaining enough to protect A. The first question must isolate A. **A's loss has exactly the same weight as everyone else's.** An operational difference alone has selected the question.

In the third row the controller can ask “Is it A?” and protect B and C together on a negative answer. It can instead ask “Is it B?” and protect A and C together. In each plan A and B receive different transcripts. The first plan leaves B and C indistinguishable. The second leaves A and C indistinguishable. Any fact learned by both must be constant on all three. In this case the dependent can be protected on the singleton branch. Worst loss alone leaves the treatment of that branch underdetermined.

## The capacity theorem

Let b be the credits available for urgent protection and questions. Full urgent coverage is possible exactly when

```math
M = \sum_i 2^{c_i} \le 2^b.
```

A direct group purchase costing at most b satisfies the bound. Combining two positive costs x and y cannot reduce the sum of weights because 2ˣ + 2ʸ ≤ 2^(x+y). At a question, each answer branch has b−1 credits and contributes at most half the capacity. This proves necessity by induction.

For sufficiency, buy directly if a single subject remains. Otherwise no one cost can exceed b−1. Sort the powers of two from largest to smallest and fill two bins of capacity 2^(b−1). Every remaining weight divides both remaining spaces exactly. If there is space left in a bin, the current weight fits there. Ask which bin contains the urgent identity and recurse. This argument builds a feasible tree even if one bin is empty. See [Packing.lean](Packing.lean) and [Weighted.lean](Weighted.lean). Lean encodes a positive cost c by c−1. The Python implementation accepts the prices themselves.

For the original decision with total budget B and H > D > 0, first test feasibility at B−1. If it passes, every optimal plan must cover the dependent too, and the effective urgent budget is B−1. Delete the dependent purchase from every terminal allocation to see the converse. Otherwise test B. If that passes, full urgent coverage is necessary and sufficient for optimality. If neither passes, protecting only the dependent already attains H, so no question is mandatory. This assumes B ≥ 1. In all three rows above the effective budget is B.

## A test for mandatory distinctions

Start with feasible full coverage. To test whether two particular candidates can share a terminal transcript, replace their two costs with one purchase costing their sum. The resulting capacity use is

```math
M_{ij} = M - 2^{c_i} - 2^{c_j} + 2^{c_i+c_j}.
```

**Every covering policy separates i and j exactly when Mᵢⱼ exceeds 2ᵇ.** A policy leaving them together buys both at one leaf. Compress them into one purchase, following their common path. Conversely, a tree for the combined purchase gives a tree that never distinguishes them. [Pair.lean](Pair.lean) checks both transformations. A failed capacity test on the original list is infeasibility and cannot establish a duty.

In the third row, M = 10 and the limit is 16. M for the A,B combination is 18. Either combination involving C uses only 12. The fact that two cases must be separated says nothing by itself about whether a specific named question is unavoidable.

Draw an edge between two identities if **some** optimal plan leaves them together. A fact is required if and only if it is constant on every connected component. Indeed, a possible shared transcript forces equal values at its endpoints. Equality propagates along paths. Conversely each terminal cell of each optimal plan lies inside a component. [Distinction.lean](Distinction.lean) proves this characterization for arbitrary readouts. The graph can be connected even if some pairs have no edge.

## Checks and scope

The registered extension compares 791 cost multisets of lengths 1 through 7, with each cost from 1 through 5, against direct adaptive partition recursion at budgets 0 through 8. All 7,119 comparisons agree. The pair test and component analysis are exploratory consequences. For 11,880 choices of a pair, prohibiting separating questions in the recursion gives the same minimum budget as compression. [Additional tests](../../tests/test_hephaestus019_weighted.py) enumerate terminal partitions for labeled prices 1 through 3, two to four candidates and budgets 1 through 5.

This theorem allows every binary subset query. Costs are additive and protected subjects need no further intervention. The pair test does not cover overlapping safeguards, restricted questions, noisy answers, multiple urgent subjects or private lotteries. The question of whether a controller should be permitted to gather the implied evidence remains open.
