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

# PARALLAX-MATH-035 — Phason Dynamics and Adaptive Quasiperiodicity

**Eight local updates can relay a degree-four flag across at least
23 edge steps at degree four.** The construction uses a directed chain
of nine disjoint hexagons and synchronous updates.

**A local flip can switch a distant product at no extra maximum degree.**
Four independent switches select among 16 nine-sign products at physical
degree 81. Independent outside controls in the same construction cost
degree 97. The example supplies no linear wave projection.

**An adaptive degree-81 solution of the fixed wave still needs simultaneous
long-range interactions.** Even if the geometry and the entire graph can
change on each flag assignment, their mean chromatic number exceeds
**350.75** and the mean edge count exceeds **61,337.5**. In particular
some individual state has chromatic number at least 351.

| Flip choices on the MATH-033 sample | Distance in edge steps at least | Mean number of distinct interactions above |
|---|---:|---:|
| Any subset of a fixed pool of 41 disjoint hexagons | 24 | 11 |
| Same pool | 23 | 255 |
| Any vertex-disjoint subset of all 189 candidate hexagons | 23 | 142.25 |

Each edge is a pair in some nonzero odd sign term after fixing the flags.
The expectation is over the original fair flags. The rows overlap.
Neither a single support common to all states nor the quoted count in
every state follows. The fixed-wave interval remains **81–89**.
The general Song–Yue conjecture is open.

## A local move and an explicit adaptive readout

Use the 441 vertices and 384 complete rhombi of the
[MATH-033 patch](../math033/README.md). We allow the elementary
[three-rhombus flip](https://lipn.univ-paris13.fr/~fernique/qc/growth_2.pdf#page=60)
at a degree-three interior site. The hexagon boundary stays fixed.
The three interior spokes switch to the complementary three boundary
vertices. This is a local rhombus retiling that can introduce matching
defects. We do not impose perfect Penrose arrow matching after a flip.

In pentagrid address coordinates the old center is $v$ and the three
spokes are distinct signed coordinate directions $d_i$. The new center
is $v'=v+d_1+d_2+d_3$. Its neighbors are $v'-d_i$. The six rim vertices
retain their block identities. The old center's block travels with the
move. [audit.py](audit.py) identifies the three incident faces and all
189 candidates. The smaller pool has 287 distinct vertices across 41
hexagons. Hence its $2^{41}$ states are all possible, including repeated
toggling on those hexagons. The larger test allows one simultaneous
vertex-disjoint selection from the initial 189. New overlapping moves
created by a sequence are outside the distance result.

Write $X_i$ for the decoded sign at block $i$, and $F_i$ for its first
tree's four-leaf parity. At four centers use the following zero-based
block indices.

| Center $h$ | Original neighbor $j$ | Flipped neighbor $k$ |
|---:|---:|---:|
| 296 | 238 | 266 |
| 316 | 253 | 291 |
| 351 | 318 | 420 |
| 364 | 294 | 323 |

Flip each center exactly when $F_h=-1$. Consider

$$
 R=X_{440}\prod_{(h,j,k)}
 X_h\left(\frac{1+F_h}{2}X_j+\frac{1-F_h}{2}X_k\right).
$$

This is always a sign. Center 351 and the fixed anchor 440 are at least
25 steps apart in either position. Each local switch chooses which
neighbor enters the distant product. We assume the readout can multiply
these inputs. This is no protocol for sending information along edges.

For one tree $Z=A+B$ the quadratic and cubic branches satisfy
$FZ=A-B$ by complementing the leaf masks. Thus $(1+F)Z/2=A$ and
$(1-F)Z/2=B$. In a block of three trees the gated center has degree
8 on the positive branch or 9 on the negative branch. Each of the
five other signed blocks costs 9. A route with $r$ negative controls
therefore has exact degree $77+r$ by disjoint products. Different
routes use distinct neighbor sets, so their leading terms cannot
cancel. The maximum is 81, equal to any ungated nine-sign product.

Replace the controls by four leaf parities from distinct blocks outside
the readout supports, for instance the four unused rim sites 304, 348,
350 and 378. Each contributes four extra coordinates. Selecting the
nonconstant part of every gate gives degree $81+16=97$. It survives
because the terminal supports distinguish the 16 choices. More generally,
when a parity $F$ uses four fresh coordinates and the two branches
are $U,V$, the readout has degree
$\max(\deg(U+V),4+\deg(U-V))$ with zero polynomials ignored.
A shared leading term can disappear from the difference.

The [homogeneous basis](../math027/PHASE.md) also permits a gated
order-eleven example. Multiply $R$ by two more distinct unused signs,
and return zero when the eleven selected sites have more than 15
negative tree flags in total. Resolving the selected sites into flag
patterns now gives only degrees $66+K\le81$, with $K=15$ attained.
Each route reads only flags on its own signed support. At that order
the exact outside budget is $K+4j\le15$, so a pattern with $12\le K\le15$
cannot use even one outside flag in its coefficient. This is a statement
about the final expansion after cancellation.

Both examples have zero order-one projection. Even the gated example has
$|q_{11}|\le1/1024$, since each flag state selects at most one unit
character. MATH-031 needs more than 0.524060. Cheap switching alone
falls far short.

## Sending a bit by local flips

We also found a relay after the initial switch experiment. It uses
**no distant product gate**. Take these nine hexagons in order.

$$
351,186,123,41,58,92,76,153,303.
$$

Successive hexagons have a fixed tile edge from a rim vertex of the
first to a rim vertex of the second. [The eight pairs](audit.py) begin
with $(318,254)$. Neither end of any bridge is a moving center.
The edge survives all pool flips since the only replaced edges are
spokes. The centers 351 and 303 stay at least **23 edge steps** apart
in all four endpoint configurations.

Use two states per hexagon, original and flipped. One synchronous round
reads the old states, then each follower flips exactly when its state
differs from its predecessor's. The source holds its state. The upstream
bit can be read at the nearer end of the bridge by testing whether that
rim vertex has an inward spoke. This test changes truth value at every
flip, with its polarity fixed by the original tile. Each update therefore
needs only its own hexagon, a designated incoming bridge and the
upstream spoke incidence. A round is a local hexagon update, not a
single edge traversal. This assumes a clock, a preselected direction and
the ability to command each local flip. No energy or spontaneous ordering
claim follows.

Index the chain from zero and write $s_i(t)$ for the orientation sign.
Induction gives $s_i(t)=s_{\\max(0,i-t)}(0)$. At round seven the sink
still copies site one. At round eight it copies the source for every
initialization. Initialize the source with $F_{351}$ and the eight
followers with arbitrary constants. Every state throughout the run
is a constant or that same degree-four parity. In particular the
sink has **exact degree four** after eight rounds. Even the flip
indicators then depend on at most that one bit. With independent inputs
on the followers the state formula still holds, but the mismatch tests
can cost more.

Alternatively load $X_{351}$ at the source. The sink receives it at
degree nine. Multiplication there by $X_{303}$ realizes a distant
pair at degree 18, exactly the degree of the direct product on disjoint
blocks. Copying pays in rounds. Combining independent signs still pays
in degree. One such pair has no order-one projection.

Lean checks the rim addresses and separation and proves the shift
identity for arbitrary time. Python checks the bridges against actual
tile sides and the test suite simulates every one of the 512 initial
orientations using spoke incidence. The interpretation as a synchronous
physical rule and the degree deductions above are written arguments.

## A bound that follows the changing graph

Take any physical readout $H$ in the unit box, of degree at most 81
with the [fixed levels 6–9](../math031/PROOF.md). Condition on all
decoded signs and flags. At fixed flag assignment $f$ take the odd
part in the signs and write $P_f=\sum_I c_I(f)X_I$. Signs are
independent and fair given the flags. No spatial symmetrization occurs
here. Put

$$
 b_f=\sum_{|I|=1}c_I(f),\qquad q_f=2^{-12}\sum_{|I|=13}c_I(f).
$$

Sign degree is at most 13 by the minimum six physical degrees per
signed site. We know $\mathbb E b_f=441a>9.269229$ and
$|\mathbb E q_f|<8\cdot10^{-8}$ by the
[biased flag estimate](../math031/PROOF.md#2-recompute-the-signal-threshold).
The latter controls a **signed average**. Using it on each flag state
separately, or weighting it differently on each state, would leave a gap.

Let $c$ be the chromatic number of the interaction graph of $P_f$.
Identify sites of each color with a single sign. This labeling can be
chosen anew for every $f$. Every nonzero term retains its order since all
its sites have different colors. Coincident terms add. Both totals survive,
and restriction preserves the unit box. Pad with unused labels to $n\ge c$
and symmetrize in those $n$ labels. The result $p(s)$ on sign sum $s$
has the same totals. This step adapts [MATH-033](../math033/README.md)
to a graph **before** flag averaging.

We use the same multiplier on every state. The 60 intervals in
[nodes.json](nodes.json) cover $1\le c\le441$. For a row $[l,n]$ and
the seven supplied sign layers, use weights $w_x$ satisfying

$$
 \sum_x w_x \frac{K_j^{(n)}(x)}{\binom nj}
 =\begin{cases}
 1 & j=1,\\
 -27/40960 & j=13,\\
 0 & j=3,5,7,9,11,
 \end{cases}
$$

where $K_j$ sums all order-$j$ sign characters. Their absolute sum
is at most $7.650500+0.004615l$. Consequently

$$
 b_f-2.7q_f=\sum_x w_x p(x)\le 9.265750+0.004615(c-350).
$$

Taking expectations yields $\mathbb E c>350.75$. A critical subgraph
needs at least $c(c-1)/2$ edges by minimum degree. For integer $c$ this
is at least $350c-61425$, giving the mean edge bound. The graph
conclusion uses no tiling assumptions. It allows arbitrary dependence
on flags, even nonlocal dependence, within the physical degree cap.

Python obtains the seven weights by odd Lagrange interpolation. Start
with $p\mapsto\mathbb E[S p(S)]$ on $n$ fair signs and subtract
$2.7(n)_{13}/4096$ times the leading degree-13 coefficient. The leading
coefficient of $K_{13}$ is $1/13!$. Lean checks the resulting signed
moments by the monic character recurrence and checks the entire cover.

## Transport under moving endpoints

Every edge changes exactly one address coordinate by one, including new
spokes. Hence address L1 distance lower-bounds the number of steps even
for paths leaving the patch. A frozen distance can overestimate the new
separation. For each witness pair take the minimum over **both** endpoint
choices whenever a center can move. This also checks some combinations
that cannot occur at once in the larger pool, which is conservative.

For a matching of $m$ far pairs, let $x_f$ be its number of actual
interaction edges. Identifying just its nonedges is a proper coloring
with $441-m+x_f$ colors. Thus $\mathbb E x_f>m-90.25$.
[pairs.json](pairs.json) contains three families. Each row is a matching
and no edge repeats within a family.

| Rows, one-based | Pool | Range | Pairs | Mean lower bound |
|---|---|---:|---:|---:|
| 1–4 | 41 | 24 | 372 | $372-4(90.25)=11$ |
| 5–20 | 41 | 23 | 1,699 | $1699-16(90.25)=255$ |
| 21–31 | 189 | 23 | 1,135 | $1135-11(90.25)=142.25$ |

Counting edges does not count independent terms. Multiple pairs may
belong to one product. This result concerns the decoded graph of the
composed function. It does not require direct physical communication
between every pair.

### How much sign information can the geometry read?

Allow geometry to inspect $k\le6$ **fixed** sign sites in addition to
all flags. Freeze those signs too, take the odd part on the rest and
define the residual graph there. The mean linear sum becomes $(441-k)a$
by averaging the frozen signs back out. Its mean order-13 sum obeys
the same bias bound. In the MATH-031 cosine test leave those $k$ signs
fair at every bias, so only terms avoiding them survive. Since
$a<0.02102$, the same argument gives
$\mathbb E c>350.75-4.56k$. In row 5 discard matching pairs touching
a frozen sign. At most $k$ pairs disappear while the number of sites
also drops by $k$. Thus $c\le441-118+x_f$ still holds. At $k=6$
the residual graph needs **more than 0.39** such edges on average.
This does not cover adaptively choosing which signs to query or
letting arbitrary sign-dependent branches redefine the graph.

## Search and replay

A numerical search varied the common multiplier and affine bound.
We padded intervals to reuse seven-node rules. The smaller pool was
chosen to preserve separation, then matching searches removed used edges
between rounds. Allowing every initial center as a possible endpoint
gave only 87 disjoint pairs in our range-24 search. That test was
inconclusive. We make no optimality claim.

~~~sh
python3 research/parallax/math035/audit.py
python3 -m pytest tests/test_parallax_math035.py -q
bash research/parallax/math035/check-lean.sh
~~~

Lean 4.19.0 checks the common moment rules, interval coverage, scaled
integer implications, the tree mask identity, switch budgets, supplied
address and spoke data, and matching certificates. Python builds the patch
and evaluates the arithmetic separately. Tests check all 64 tree inputs,
convex hexagons, and corrupted controls. The general Boolean reduction,
extension of the inequalities to real averages, graph argument, tiling
interpretation and physical constructions are written mathematics.
Same-author checks, awaiting external review.
