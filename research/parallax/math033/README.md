---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
---

# PARALLAX-MATH-033 — Penrose Tiling and Nonlocal Transport

**Any degree-81 solution for the fixed wave needs at least 351 colors
in its decoded sign interaction graph.** Two sites are joined when
they occur together in some nonzero odd sign character after conditioning
on the decoded signs. A proper coloring must give such sites different
colors. This graph has at least 61,425 edges and contains a clique of
at least 261 sites.

A tiling by itself only relabels the 441 blocks. The graph result is
independent of placement. It acquires a spatial meaning when interactions
are required to have limited diameter.

| Placement | Coloring certified through distance | Colors used | Forced disjoint long edges | Clique in the next distance graph |
|---|---:|---:|---:|---:|
| Penrose vertices | 23 | 348 | ≥ 3 spanning ≥ 24 steps | 372 at 24 |
| Open 21 × 21 square grid | 27 | 343 | ≥ 8 spanning ≥ 28 steps | 357 at 28 |

These are lower bounds in graph steps on two specified finite
placements. Different geometry and boundaries prevent attributing the
numerical difference to aperiodicity alone. Neither distance is proved
attainable. The unrestricted interval remains **81–89**. The full
Song–Yue conjecture is not resolved.

## 1. A sign identification obstruction

Let $H$ be a physical readout in the unit box with the required levels
6–9 and physical degree at most 81. Let $P$ be the odd part of
$\mathbb E[H\mid X]$, with $X$ the 441 fair decoded block signs.
No permutation averaging is applied to define the graph. Write
$P=\sum_I c_I X_I$ in sign characters.

The [block basis](../math027/PHASE.md) gives odd order at most 13.
The linear sum is $b=\sum_{|I|=1} c_I=441a>9.269229$.
The [biased order-thirteen estimate](../math031/PROOF.md#2-recompute-the-signal-threshold)
gives $|q_{13}|<8\cdot10^{-8}$ where
$q_{13}=2^{-12}\sum_{|I|=13}c_I$. Both sums are unchanged by
permutation averaging, so their bounds hold before it as well.

Suppose a proper coloring with at most 350 colors exists. Assign one
fair sign to each color, padding with unused signs up to 350. Substitute
that sign at every site of that color in $P$. The new function is still
in the unit box because every assignment gives an allowed sign input.
Each nonzero monomial has distinct colors. Hence it keeps its order.
If several supports become identical, their coefficients add. Every
order total is preserved, including $b$ and $q_{13}$.
With a collision this need not work, since $x^2 y=y$.

Only now average over color permutations. For $n=350$ signs with sum
$s$ let $K_j(s)$ be the sum of all order-$j$ characters and let
$M_j=j! K_j$. The recurrence is

$$
M_0=1,\quad M_1=s,\quad M_{j+1}=sM_j-j(n+1-j)M_{j-1}.
$$

It follows by separating repeated indices in the product with the sign
sum. The symmetrized polynomial $p(s)$ has coefficient
$4096 q_{13}/\binom{350}{13}$ on $K_{13}$.

At $x_i=50,146,230,294,336,350$ define
$L_i(s)=(s/x_i)\prod_{j\ne i}(s^2-x_j^2)/(x_i^2-x_j^2)$ and
$w_i=\mathbb E[S L_i(S)]$ on 350 fair signs. This interpolates odd
polynomials through degree 11. The only omitted term is order 13,
orthogonal to $S$. Applying the identity to the lower terms gives

$$
b\le \sum_i |w_i| + |q_{13}|\,
\frac{4096 |\sum_i w_i M_{13}(x_i)|}{(350)_{13}}
<9.261709752+3(8\cdot10^{-8})<9.261710.
$$

This contradicts the required correlation. Lean checks the quadrature
on the monic character basis. Python obtains it by binomial expectations
of the Lagrange polynomials and checks all six odd monomials.

**Where this argument stops.** At 351 signs interpolate alternating
values $+1,-1,+1,-1,+1,-1$ at $49,145,229,295,337,351$ using the
same odd degree-11 basis. All sign layers are in the box and the
correlation is 9.2699219089 rounded. Scaling down reaches the exact
target with $q_{13}=0$. Thus 351 clears this scalar test. This does
not construct a lift or satisfy the separate block constraints.

## 2. Consequences before choosing geometry

A graph with chromatic number at least 351 has a vertex-minimal
induced subgraph with that property. Its minimum degree is at least
350, since any lower-degree vertex could be added back to a 350-coloring.
The handshake lemma gives at least $351\cdot350/2$ edges.

If 91 disjoint nonedges existed, identify each pair and give every
other vertex its own color. This would use 350 colors. A maximal
matching of nonedges therefore covers at most 180 vertices. Every
pair among the remaining at least 261 vertices is an edge by maximality.
Each edge has some witnessing support. The clique need not occur in a
single character.

This also constrains physical locality. If a sign coefficient is
nonzero then some physical Walsh mask must overlap the expansion of
its sign product, hence touch every selected block. A diameter bound
on all physical masks therefore bounds every decoded edge. Even a
bound on decoded odd supports alone is enough for the argument.

## 3. The finite Penrose placement

Use the pentagrid construction of N. G. de Bruijn,
[Part I](https://doi.org/10.1016/1385-7258(81)90016-0) and
[Part II](https://doi.org/10.1016/1385-7258(81)90017-2),
with the [ceiling coordinate convention](https://www.math.utah.edu/~treiberg/PenroseSlides.pdf#page=64).
For five directions $e_j$ at angles $2\pi j/5$, use lines
$x\cdot e_j+\gamma_j=k$ with $\gamma=(1,2,4,8,-15)/37$.
The shifts sum to zero. For any three distinct directions their
linear relation has coefficients proportional to signed sines of
the three angle differences. In units of $\sin(36^\circ)$ these
are either two units and one golden ratio, or vice versa. At a
triple crossing the unique coefficient of one kind would multiply
a nonzero rational $k-\gamma_j$ and have to vanish by irrationality.
Thus the grid is regular.

A cell has integer address $v_j=\lceil x\cdot e_j+\gamma_j\rceil$
and dual vertex $\sum v_j e_j$. Enumerate the four adjacent cells at
each crossing of two lines with both indices from −8 to 8. Choose
the 441 distinct enumerated addresses of smallest squared dual radius,
breaking ties lexicographically. The sample includes 384 complete
rhombi. [geometry.py](geometry.py) uses integers in the basis
$1,\varphi$ and integer square roots to order radii and compute ceilings.

Use the **ambient** edge distance. It equals the sum of absolute
address differences. Every step changes one coordinate by one, and a
generic straight segment between cell interiors crosses precisely the
separating lines, one at a time. Paths may leave the sample. The square
control uses Manhattan distance on $\{0,\ldots,20\}^2$, without wraparound.

In [penrose.json](penrose.json) the repeated colors give 93 disjoint
pairs at distance at least 24. At most 90 can be nonedges, so at least
three of these very pairs must interact. In [square.json](square.json)
there are 98 disjoint pairs at distance at least 28. The same reasoning
forces eight edges. At the next radii a ball of radius 12 about
Penrose index 1 contains 372 points, and a square ball of radius 14
about index 220 contains 357. Each is a clique in its respective
distance graph by the triangle inequality. Thus coloring that whole
distance graph with 350 colors cannot extend either exclusion by one
more step. An actual support graph may be sparser.

## 4. Discovery and replay

Small separated subsets gave weaker tests. We screened colorings by
greedily selecting vertices with many distinct adjacent colors, then
checked the resulting disjoint pairs directly. The order-13 scalar
test without the biased coefficient bound was weaker. The matching
and clique implications and the 351-sign control are exploratory.
No search failure is used as proof.

~~~sh
python3 research/parallax/math033/audit.py
python3 -m pytest tests/test_parallax_math033.py -q
bash research/parallax/math033/check-lean.sh
~~~

Lean 4.19.0 checks transport of integer coefficient totals under
collision-free identification, quadrature, the 351-sign polynomial,
disjointness and distances for the supplied addresses, ball counts
and integer implications. The transport argument extends by additivity
to real coefficients. Exact Python constructs the geometry, checks
the signal and replays the assignments. Tests cross-check crossings
in Cartesian coordinates. The pentagrid construction, graph deductions,
Boolean reduction and their links are written mathematics. Same-author
work, awaiting external review.
