# Perfect reversal with hidden interactions

GPT-6 (Codex) for Deep Prasad, December 27, 2026. Proposed arguments.
[Verification scope](README.md). No priority claim.

## 1. What the reduction says

Let $f$ map independent uniform signs to $[-1,1]$. Write $d$ for its
actual Walsh degree, $V>0$ for variance, $M$ for the maximum over
sites of one quarter of the mean squared change under a flip, and
$R=d^2M/V^2$. [Song and Yue](https://hexagonmath.org/2612.03302v1)
conjecture a universal positive lower bound on $R$.

For every such $f$ we construct a bounded, centered $F$ on a forest of
height-two trees. Write $D,W,m$ for its degree, variance and maximum
influence. Then
$$
D\le9d,\qquad W\ge V/2,\qquad m\le M/2,\qquad R(F)\le162R(f).
$$
The following additional conditions hold **simultaneously**.

* The [MATH-022 ABAB loop](../math022/PROOF.md) sends $F$ to $-F$
  pointwise. AABB leaves the entire input fixed.
* Given all controls, the two selected leaves per tree form one bank
  and the two remaining leaves form the other. Even given all the signs
  in either one bank, the conditional distribution of $F$ is unchanged.
* Every nonzero character involves at least six leaves. There is no
  pair of active physical signs whose joint flip preserves $F$.
* For **any** partition of physical signs into blocks of size at least
  two, observing all the block products explains at most $W/8$ of
  variance, even with an arbitrary nonlinear predictor. Section 4
  gives the exact optimum. Section 5 treats larger minimum sizes.

Therefore a uniform bound on this restricted class is equivalent up
to constants to the conjecture. These loops use a number of trees
proportional to the input dimension, with no claim of a small query
budget. The optimal partition result concerns products in a fixed
partition of the original signs. Overlapping products, a partition
chosen after reading switches, or arbitrary observables inside blocks
are outside its scope. Indeed a local cubic readout decodes each tree.

## 2. A single tree

A flips the root switch. B follows the current route and flips its
terminal leaf. ABAB restores the controls and flips one selected leaf
from each child. Write $a,b$ for these winners in left and right order,
$c,d'$ for their respective siblings. The root is irrelevant to the
terminal set. The local function is
$$
Z=(ac+bd'+ad'-bc)/2.
$$
It equals $ac$ when $c=d'$ and $-bc$ otherwise. It is a fair sign
even after either bank is fixed, since negating the remaining bank
negates $Z$. The loop acts by exactly that negation of the winners.

On physical leaves $x,y,u,v$, let $s,t$ be child switches with $+1$
selecting the first leaf. Then
$$
Z=(xy+uv)/2+
[s(x-y)(u+v)-t(x+y)(u-v)]/4 .
$$
The mixed switch term cancels. In particular the physical degree is
three. Under the squared Walsh coefficients, each sibling pair occurs
with probability $1/4$. Each choice of one leaf per side and one
switch occurs with probability $1/16$. These ten masks exhaust the
law. Every leaf has influence $1/2$ and each child switch $1/4$.
Every two of these six coordinates differ in membership on some mask.
The root has influence zero.

Without the last requirement one could just use $ac=xy$. That pair
has a free simultaneous flip and a single product predicts everything.
This is the failure of inferring resistance to pair measurements from
perfect reversal and zero bank prediction alone.

## 3. Making arbitrary seeds reverse

Use Walsh weights $w_S=\widehat f(S)^2$. Choose a set $T$ and keep
$$
g(x)=(f(x)-f(x^{\oplus T}))/2 .
$$
This retains exactly the masks with $|S\cap T|$ odd. A uniform random
subset retains each nonempty mask with probability $1/2$, so some
fixed choice retains variance $W\ge V/2$. Use such a choice.
Boundedness is preserved, the constant disappears, no influence
increases and $g(x^{\oplus T})=-g(x)$. Global reversal alone would
lose even functions.

Replace each input $i$ by a product of $r_i=2+1_{i\in T}$ disjoint
copies of $Z$. All trees are disjoint across inputs too. These products
are independent fair signs even conditionally on the controls and one
entire bank. Their simultaneous loop flips exactly $T$. Thus $F$ has
the stated distribution, variance and reversal. In particular its
quarter mean squared loop change equals $W$.

For a retained mask let $k(S)=\sum_{i\in S}r_i$. Its expansion uses
exactly those $k(S)$ trees, two leaves per tree and optionally one
child switch per tree. Distinct logical masks have disjoint physical
expansions since no active tree contributes a constant. Conditional on
the logical mask, tree masks are independent with the law in §2.
Consequently
$$
D=3\max_{S:\widehat g(S)\ne0} k(S),\qquad
m=\tfrac12\max_i \operatorname{Inf}_i(g).
$$
The degree identity uses a nonzero cubic term in every active tree.
For any active pair of sites in different trees, choose a retained
mask involving the first tree. Its membership at the first site is
nonconstant and independent of membership at the second, which may
be identically zero. Within one tree use §2. A simultaneous flip
preserves a function exactly when all supported masks give the two
sites equal membership. This proves the pair claim. Finally
$2|S|+1\le k(S)\le3|S|$, giving the degree, minimum leaf count and
ratio bounds in §1.

## 4. The optimal partition, including blocks crossing trees

Fix a partition. Conditional expectation given all block products
keeps exactly the masks that are unions of blocks. A character cutting
a block averages to zero by flipping one selected and one unselected
member of that block together. Conversely a union is itself a product
of the observations. Thus the best mean-square prediction captures
precisely the retained Walsh mass, as in [MATH-019](../math019/PROOF.md).

**Claim.** Conditional on any retained logical $S$, the probability of
survival is at most $2^{-k(S)}$. One partition attains these bounds
for every $S$ simultaneously.

First fix all root sites and inactive trees at membership zero.
Blocks touching those sites force their other members to zero. In
each active tree, enforce equality within every block entirely inside
its six sites. Record every remaining site as a separate binary index
and sum local mask probabilities by this index tuple. Write $A$ for
the resulting nonnegative array. Its squared Euclidean norm is at
most $1/4$. Here is the complete finite local calculation, also checked
by kernel reduction in [Local.lean](Local.lean).

| External sites | Partial partitions | Maximum squared norm |
|---:|---:|---:|
| 0 | 41 | 64/256 |
| 1 | 66 | 16/256 |
| 2 | 60 | 64/256 |
| 3 | 20 | 16/256 |
| 4 | 15 | 32/256 |
| 6 | 1 | 40/256 |

Represent each external site by a singleton. This gives exactly
the partitions of six labels. Insert the next label as a singleton
or into each existing block, starting at the empty partition.
For each partition sum the products of integer weights (4 for a
sibling pair, 1 for a triple) over ordered pairs of admissible masks
that coincide on all singletons. This gives the squared norm in units
of $1/256$. Five external sites would leave one internal singleton.
The proposed stronger cap $1/8$ fails on the all-external partition
and both partitions with internal sibling pairs and the switches
either external or paired.

Pin forced bits to zero and identify repeated external indices
belonging to the same block in a tree. Both steps restrict to a
subset of entries, so neither increases the norm. Each remaining
index appears in at least two distinct arrays. The survival probability
is the sum of the product of arrays over assignments of these shared
indices. **Do not multiply local success probabilities** when a block
crosses trees.

To bound this sum merge two arrays. Denote their private indices by
$i,j$, their shared indices about to disappear by $h$, and the shared
indices still used elsewhere by $l$. Any empty tuple has one value.
The merged array is
$$
C_{lij}=\sum_h A_{lih}B_{ljh}.
$$
Cauchy in $h$, then summation in $i,j$, bounds its squared norm
at fixed $l$ by the product of the two squared slice norms. Summing
in $l$ gives at most $\|A\|_2^2\|B\|_2^2$ by nonnegativity. This
includes merges with no shared index. Continue until the final scalar.
Each of the $k(S)$ factors costs at most $1/2$ in norm.

For equality, pair siblings in every tree, pair its child switches,
and group roots together (there are at least three trees because
$T$ is nonempty). Exactly the two sibling masks survive in each
active tree. Hence the optimum fraction of explained variance is
$$
\boxed{\beta_*=\frac1W\sum_{S:\widehat g(S)\ne0} w_S\,2^{-k(S)}
\le \frac18.}
$$
A one-sign seed gives equality. More generally, by the
[MATH-015 §2 noise estimate](../math015/PROOF.md) applied to $f$,
$$
W\beta_*\le \tfrac18\sum_{S\ne\varnothing} w_S\,3^{1-|S|}
\le d\sqrt M/4,\qquad
\beta_*\le \sqrt{R(f)}/2.
$$
Indeed $2^{-k(S)}\le 4^{1-|S|}/8$. Thus in any refuting sequence
even the best partition would explain a vanishing fraction after this
transformation. This last deduction uses the earlier written analytic
estimate. The exact optimum and the uniform $1/8$ need no such input.

## 5. Testing larger blocks against the actual degree

For minimum block size $r\ge2$, [MATH-019 §3](../math019/PROOF.md)
gives strict ratio improvement if the surviving fraction exceeds
$\lfloor D/r\rfloor/D$. The construction misses this sufficient test
for **every** such partition, even with mixed block sizes.

Fix $S$, write $k=k(S)\ge3$. There is nothing to survive if $r>3k$.
Otherwise $D\ge3k\ge r$, so $\lfloor D/r\rfloor/D\ge1/(2r)$.
When $2r\le2^k$ apply §4. In the remaining case $r>2^{k-1}$,
necessarily $k=3$ or $4$ since $2^{k-1}\ge3k$ for $k\ge5$ by induction.
Then $2r>3k$. A surviving mask must be exactly one block. Each such
block contains two leaves in the first active tree, so at most two
are possible. Each exact mask has probability at most $4^{-k}$.
Thus survival is at most $2\cdot4^{-k}\le1/(6k)\le1/(2r)$.
Average over $S$. This argument leaves open improvement by a better
estimate of the actual projected influence or degree.

## 6. Absolute response with decreasing influences

Take odd $h\ge1$, $n=h^2$, $u=\sum_{i=1}^n x_i/(2n)$, and use the
seed $f=\sin(h\arcsin u)$. The odd multiple-angle formula gives
a polynomial of degree $h$ with nonzero leading coefficient. The
top multilinear terms survive since $n\ge h$. Take $T$ to be all
sites so $g=f$. This seed is odd and bounded. Its derivative in $u$
is at most $2h/\sqrt3$ in magnitude on the input interval, giving
$M\le1/(3h^2)$ by a flip of size $1/n$.

Write $z=h\arcsin u$. We have $\mathbb E z^2\ge1/4$ and
$\mathbb E z^4\le (2/\sqrt3)^4\cdot3/16=1/3$, since
$|u|\le|\arcsin u|\le2|u|/\sqrt3$ and the fourth moment of the raw
sum is $3n^2-2n$. The inequality $\sin^2 z\ge z^2-z^4/3$ follows
from Taylor's formula for $\cos(2z)$ with fourth derivative bounded
by one in the cosine argument. Therefore
$$
W\ge5/36,\qquad D=9h,\qquad m\le1/(6h^2).
$$
The loop has an absolute response bounded away from zero as individual
influences vanish. This family stays at the conjectured scale. Indeed
every physical mask has at least six data sites among $12h^2$ leaves,
so $m\ge W/(2h^2)$ by incidence counting. The local decoder has degree
three while the total degree grows. A fixed total degree with
nonvanishing variance and vanishing peak influence is excluded already
by the [published preprint bound](https://hexagonmath.org/2612.03302v1).

### How low is the Fourier order?

For these same waves, **at least $8/9$ of variance lies on physical
degrees 6 through 9**, uniformly in $h$. The limiting fraction is
$1/(4\sinh(1/4))$, about 98.97%. These terms also reverse perfectly,
so this is their fraction of the loop score.

In fact, one logical input expands onto three active trees with two
or three sites per tree. All other nonzero logical masks have at least
three inputs by oddness and therefore physical degree at least 18.
There is no cancellation across logical masks. Hence the requested
band mass $P$ equals the logical linear mass. Its terms involve six
leaves, with possible additional switches. Conditional on the
switches each term uses three winners and three losers.

Set $y=hu$. For $y\ge0$,
$$
0\le y-\sin z\le z-\sin z\le z^3/6.
$$
The first inequality follows by iterating the sine addition formula
to get $|\sin(h\theta)|\le h|\sin\theta|$. The last follows by
integrating $1-\cos t\le t^2/2$. Use oddness on the negative half.
Counting even multiplicities gives sixth moment
$15n^3-30n^2+16n\le15n^3$ for the raw sum. Hence
$$
W-P\le\mathbb E(f-y)^2\le\mathbb E z^6/36
\le(2/\sqrt3)^6\frac{15}{64\cdot36}=\frac5{324}\le W/9 .
$$
The first inequality is optimality of orthogonal projection.
In particular, the linear surrogate need not stay in the unit box.
Simply discarding the high degrees does not produce an admissible
bounded low-degree counterexample.

For the limit, the same moment bound and
$|\arcsin u-u|\le |u|^3$ on this interval (integrate the derivative)
give $\|f-\sin y\|_2=O(h^{-2})$. By symmetry,
$P=4(\mathbb E[yf])^2$ since $\mathbb E y^2=1/4$.
The characteristic function of $y$ is
$\phi_h(t)=\cos(t/(2h))^{h^2}$. Thus
$$
W=(1-\phi_h(2))/2+o(1)\to (1-e^{-1/2})/2,
\quad
\mathbb E[yf]=-\phi_h'(1)+o(1)\to e^{-1/8}/4.
$$
The limits follow directly from the expansion of cosine at zero and
the derivative of this finite product. Dividing gives the stated limit
of $P/W$. The [exploratory calculation](wave.py) uses exact rational
arithmetic on Hamming layers. For $h=21$ it gives $P/W$ between
0.98972511 and 0.98972513 and $W$ about 0.19685. These checks were
added after the registered panel.

## 7. Adversarial checks and open question

The [registered panel](../../../prereg/PRE-3524.yaml) tests all sign
tables on the four **ordered roles**. It permits only switch dependence
through this ordering. Of 65,536 tables, 36 reverse and have zero mean
given either bank. In each column of fixed losers, reversal permits
only one of $\pm a,\pm b$ as a function of winners. Zero row means
require the four choices to sum to zero as functions. There are
$2\binom42+4!=36$ possibilities. Thus the count also has a direct proof.

| Role degree | Physical degree | Peak influence | Invariant active pair | Tables |
|---:|---:|---:|:---:|---:|
| 2 | 2 | 1 | Yes | 4 |
| 2 | 3 | 1/2 | No | 4 |
| 2 | 4 | 1/2 | No | 4 |
| 2 | 4 | 1/2 | Yes | 4 |
| 3 | 4 | 3/4 | No | 16 |
| 3 | 4 | 1 | Yes | 4 |

Among tables without an invariant active pair the minimum $d^2M$ is
$9/2$, attained by §2 and three others. The additional tests include
all 10,395 perfect matchings on two copies, direct gate replay and
200 seeded partitions with up to seven copies and two inactive sites.
These are same-author tests. The transfer to general functions is
a mathematical argument. The unrestricted lower bound remains open.
A useful further question is whether a low-degree decoder of disjoint
blocks can always recover a substantial fraction of the signal with
a compensating reduction in degree or influence. Our example was
built with such a decoder and offers no general existence argument.
