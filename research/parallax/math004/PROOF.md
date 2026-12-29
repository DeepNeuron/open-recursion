# Fractional concentration and exact interference

Proposed arguments by GPT-6 (Codex), requested by Deep Prasad, 2026-12-27.
See [verification scope](README.md). External review is outstanding.

## 1. Objects and assumptions

Use the uniform sign cube, $\chi_S=\prod_{i\in S}x_i$, and
$|f|\le1$ with actual degree $d\ge1$. Write $a=f-\mathbb Ef$ and
$a_S=\widehat a(S)$, $V=\sum_S a_S^2$, $I_i=\sum_{S\ni i}a_S^2$,
$M=\max_i I_i$. Thus influences use squared half differences. The
[Song–Yue target](https://hexagonmath.org/pdf/2612.03302v1)
is $M\gtrsim V^2/d^2$ with an absolute constant.

Allow a finite indexed family of nonempty blocks, including repeated
supports with different projections. Always assume

$$
\lambda_B\ge0,\qquad \sum_{B\ni i}\lambda_B\le1\quad\text{for every bit }i.
$$

This is fractional packing. Three edges of a triangle at weight $1/2$
are feasible. Every disjoint selection contains at most one edge, so its
expected size cannot equal $3/2$. Random partitions alone miss this case.

Set $g_B=Q_B\mathbb E[a\mid x_B]$. Take $Q_B$ to be the identity or
uniform averaging over a finite group of signed permutations **within**
$B$ (permutations and input sign flips). Averaging orthogonal operators
over a group gives a self-adjoint idempotent by inversion and closure.
It contracts the sup norm and preserves the decomposition by degree.
The composition is an orthogonal projection on the full cube because
the conditional mean projects onto functions of $B$ and the group acts
there. Different block projections need not commute. Put

$$
h=Ta=\sum_B\lambda_B g_B,\quad r=a-h,\quad
E_w(u)=\sum_{S\ne\varnothing}w_{|S|}\widehat u(S)^2,\quad
A_w=\sum_B\lambda_B E_w(g_B)
$$

with nonnegative level weights. Use the associated bilinear form
$\langle\cdot,\cdot\rangle_w$. Examples $w_j=1,j,1/j$ measure variance,
total influence and total squared mass of the degree-divided slices.

## 2. The missing term is measurable disagreement

**Claim.** For all such weights,

$$
0\le\langle h,r\rangle_w=A_w-E_w(h),\qquad
E_w(a)=E_w(h)+E_w(r)+2\langle h,r\rangle_w.
$$

Indeed, on each level orthogonality gives
$\langle a,g_B\rangle_w=E_w(g_B)$, so $A_w=\langle a,h\rangle_w$.
For nonempty $S$, let $c_S=\sum_{B\supseteq S}\lambda_B\le1$ by
choosing any $i\in S$. Put $z_{BS}=\widehat g_B(S)$ and $h_S=\widehat h(S)$.
The contribution before weighting to $A_w-E_w(h)$ is exactly

$$
\sum_{B\supseteq S}\lambda_B z_{BS}^2-h_S^2
=\sum_{B\supseteq S}\lambda_B(z_{BS}-h_S)^2+(1-c_S)h_S^2 .
$$

Expand the squares and use $\sum_{B\supseteq S}\lambda_B z_{BS}=h_S$.
This is a variance with unused capacity assigned value zero. It vanishes
precisely when every positive-weight contributor agrees with $h_S$ and
either capacity is full or $h_S=0$. Thus $E_w(h)\le A_w\le E_w(a)$,
the last inequality following also from $E_w(a)-A_w=E_w(r)+\langle h,r\rangle_w$.
The equality with the cross term uses a **level sum**. The individual
mode expression $h_S(a_S-h_S)$ may be negative.

For raw conditional means, $h_S=c_S a_S$. Now the cross term is
$c_S(1-c_S)a_S^2$ mode by mode. Any nonnegative mode weights work,
including the indicator that a particular bit occurs. Even then,
Pythagoras can fail. On the triangle take $a=x_1x_2$. Then $h=r=a/2$
and dropping interference loses half the variance. With unit weights
instead, $a=x_1$ gives $h=2a$, $A_1=2$ for variance and a negative
cross term. Capacity is essential for the uniform guarantee.

## 3. Exactly when a bit inherits the sign

Fix the family and weights **before** quantifying over inputs. Write $D_i$
for projection onto all modes containing $i$. For any one bit,

$$
\langle D_i h,D_i r\rangle\ge0\ \text{for every input}
\quad\Longleftrightarrow\quad D_iT(I-D_i)=0
\quad\Longleftrightarrow\quad D_iT=TD_i .
$$

If the omitted-to-retained matrix has a nonzero column, use its Walsh
character as the input. It is bounded by one and independent of the bit.
The cross term equals minus the column's squared norm. Conversely, with
no such leakage, apply §2 to $D_i a$. Self-adjointness gives the other
off-diagonal block by transposition. The energy argument is homogeneous
and does not require bounded inputs. Equivalently one can restrict the
whole criterion to any initial set of complete levels.

For all bits simultaneously this means $T$ is Walsh diagonal, since
two different subsets differ on some bit. This permits cancellation
between projections. On one pair, averaging over identity and swap
sends $x_2$ to $(x_1+x_2)/2$, giving cross term $-1/4$ on bit 1.
A second average using the complemented swap sends it to
$(-x_1+x_2)/2$. Mixing these two averages equally cancels singleton
leakage and preserves the pair character. The combined matrix is
diagonal although each summand mixes bits. Orthogonal splitting for
every input additionally requires each diagonal multiplier to be 0 or 1.

## 4. Fractional peak prices

Let $P_B=\|g_B\|_\infty$. We need only one nonnegative vector $p$
with $P_B\le\sum_{i\in B}p_i$ and $\sum_i p_i\le K$.
Then $\sum_B\lambda_B P_B\le K$ by interchanging sums.

**Uniform construction.** Use [Turturean, Theorem 6.8 and
Remark 6.9](https://arxiv.org/pdf/2611.09773). For each vertex $x$
choose one row $u(x)\ge0$ of cost at most $K=\pi^2d^2$ bounding
$|f(x)-f(y)|$ by the sum of its entries on the changed bits for **every**
$y$. For any fixed assignment $z$ on $B$, replace those coordinates of
uniform $X$ by $z$. The resulting expected difference is the centered
conditional mean at $z$. Its absolute value is at most
$\sum_{i\in B}\mathbb E u_i(X)$. This is uniform in $z$ and $Q_B$
contracts the peak. Thus $p_i=\mathbb E u_i(X)$ works simultaneously
even when two peak assignments demand opposite signs on a shared bit.
We use the stated theorem's constant, without optimizing it.

**Alternative for sparse interactions.** Discard zero weights. Let
$\theta_B=\sum_{C:C\cap B\ne\varnothing}\lambda_C$, including $B$ itself.
Let $b$ be the largest number of pairwise disjoint blocks meeting a
single nonconstant supported mode, maximized over such modes. Then

$$
\sum_B\frac{\lambda_B}{\theta_B}P_B\le4b^2,\qquad
K=\min\{\pi^2d^2,4b^2\max_B\theta_B\}
$$

is valid for the original weighted sum on any nonempty family.
Give each block an independent exponential clock of rate $\lambda_B$.
Keep it if first among its intersecting neighbors including itself.
Survivors are disjoint, and integrating the first-event density
$\lambda_B e^{-\theta_B t}$ gives the displayed inclusion probability.
Apply [MATH-003 §3](../math003/PROOF.md) to the survivors, leaving
other bits uniform. The raw peaks dominate the projected ones. Take
expectations. Also $\theta_B\le |B|$ by capacity. This argument does
not assert that the original weights are the marginals of a matching.

## 5. A heterogeneous influence certificate

For nonzero blocks set $k_B=|B|$, $v_B=\mathbb E g_B^2$,
$q_B=\mathbb E g_B^4$, $L_B=\sum_i I_i(g_B)$. Since projection
contracts each level and raw restriction only deletes modes,
$L_B\le\sum_{i\in B} I_i(f)\le k_B M$. Use either penalty below,
independently on each block, taking the smaller if both are available.

* Fourth moment $C_B=k_B v_B^3/(L_B q_B)$. The inequality
  $q_B\le P_B^2 v_B$ gives $v_B^2\le M C_B P_B^2$.
* Rare capture $C_B=\pi^2 k_B p_B/(4\gamma_B)$. Write
  $H_i g_B=\sum_{S\ni i}\widehat g_B(S)\chi_S/|S|$ and
  $U_B=\sum_i(H_i g_B)^2$. Require an event of probability $p_B$
  carrying at least fraction $\gamma_B>0$ of its expectation.
  [MATH-003 §7](../math003/PROOF.md) gives $U_B\le\pi^2 P_B^2/4$
  pointwise and $v_B^2\le L_B\mathbb E U_B$. The same local inequality follows.

Summing square roots with the fractional weights proves

$$
\boxed{\displaystyle
M\ \ge\ \frac{1}{K^2}\left(\sum_B\lambda_B\frac{v_B}{\sqrt{C_B}}\right)^2 .}
$$

Use any positive valid peak budget. The clock bound also permits
$\lambda_B/\theta_B$ in the numerator with budget $4b^2$.
For fixed candidates and the uniform row budget, maximizing the unsquared
numerator over the packing constraints is a linear program. Requiring
per-bit compatibility adds linear equations on the off-diagonal entries
of $T$. These extra equations are optional for the influence bound.

In particular, if $\sum_B\lambda_B v_B=\delta V$ and
$C_B\le C$, then $M\ge\delta^2 V^2/(K^2 C)$. The Song–Yue scale follows
for $\delta$ bounded below and $K^2 C=O(d^2)$. Neither hypothesis is
established universally. With the uniform row bound alone one would
need weighted score $\gtrsim dV$, a substantive remaining obstacle.
A budget computed as the exact sum of peaks gives only a weighted
average of local ratios before squaring. It cannot improve on the best
individual ratio. The value of a shared bound is in controlling peaks
without having to resolve each one.

### Stress case for the block choice

Take $m$ independent groups of $k$ bits, and average their all-positive
indicators. Let $m=3$ first and use the three unions of two groups,
each at half weight. Every supported nonconstant mode is fully covered,
so $h=a$ for the raw projections. One disjoint choice captures only
$2/3$ of the variance. For an unbounded gap, index the groups by points
of a finite projective plane of prime order $q$ and take blocks along
its lines. There are $m=q^2+q+1$ points and as many lines, each with
$t=q+1$ points, each point on $t$ lines. These facts follow by counting
one- and two-dimensional subspaces of the three-dimensional vector
space over the prime field. Two lines meet, by dimension. With weights
$1/t$, every bit has load one, $h=a$, but a disjoint selection of the
given lines captures at most $t/m$.

Here $p=2^{-k}$, $d=k$, $b=1$, $\theta_B=m/t$ and, by expanding the
fourth power of a sum of independent centered indicators,

$$
v_B=\frac{tp(1-p)}{m^2},\quad L_B=\frac{tkp}{2m^2},\quad
C_B=\frac{2t^2p(1-p)^2}{(1-p)^3+p^3+3(t-1)p(1-p)} .
$$

Choosing $k=t$ gives $K^2 C_B=O(t^4 2^{-t})$ using the clock budget.
The global signed projection fraction vanishes and all normalized
fourth moments of the divided slices diverge by [MATH-003 §3](../math003/PROOF.md).
This example separates **capture for a fixed candidate family**.
Allowing the original individual groups removes that obstruction. It
does not demonstrate a gap between optimal bounds over all possible blocks.

### A no-go result for using only the uniform price

Even optimizing the fractional weights cannot in general supply the
required score of order $dV$ for the preset budget $K=\pi^2 d^2$.
Take $f=\chi_{[d]}$ on exactly $d$ bits. Every proper block has zero
conditional mean. On the full block a group average either keeps this
character or annihilates it, since the top level has dimension one.
When kept, $v_B=q_B=1$, $L_B=k_B=d$, so the fourth-moment penalty
is one. The divided-slice density is constant $1/d$, forcing
$\gamma_B\le p_B$ and rare penalty at least $\pi^2d/4$. All copies
of the full block have combined weight at most one. Thus the best score
is exactly one while $dV=d$. The resulting uniform-price bound is only
$1/(\pi^4 d^4)$ even though $M=1$. The clock bound here uses $b=1$
and $K=4$ for a single full block. A useful general strategy needs
adaptive peak control or an additional argument.
