# A degree-81 deficit and a test of simultaneous compatibility

## 1. What an extra degree buys

Use the [fixed wave](../math026/PROOF.md) on 441 independent blocks.
The sign $X_i$ of a block is independent of three fair flags. Its type
is the number of negative flags. Write $p_k=P_k/8$ with $P=(1,3,3,1)$,
$S=\sum_i X_i$ and $b=441a>9.269229$ for the prescribed projection
$aS$ on physical Walsh levels 6–9. A solution $H$ has $|H|\le1$ and
$\mathbb E[HS]=b$. All expectations without a specified bias are uniform.

By the [homogeneous conditional basis](../math027/PHASE.md), project
onto the signs and flags, average permutations of trees in each block
and permutations of blocks, and take the odd part under sign reversal.
This preserves the degree bound, box and target. The original readout
can be asymmetric. A sign times a type indicator costs $6+k$, and an
individual flag on a site with no signed factor costs four. For a
profile $u=(u_0,u_1,u_2,u_3)$ put $h=\sum u_k$ and $K=\sum k u_k$.
A term with $j$ additional flags needs $6h+K+4j\le81$.

* Order 11 permits $K\le15$. There are 21 new profiles at $K=15$.
  The limits on $j$ increase to 3, 2 and 1 at $K=3,7,11$ respectively.
* Order 13 permits $K\le3$ and no extra flags. Three new profiles
  join the previous four. Larger odd orders are impossible.
* Order 9 gains the all-type-3 profile. The response checks include
  all 420 lower profiles and 168 profiles at orders 11 and 13.

Let $C_r^{(n)}(s)$ denote the sum of the products over $r$ distinct
signs out of $n$ whose sum is $s$. Put
$q_r=2^{1-r}\mathbb E[H C_r^{(441)}(S)]$. At population counts $n$,
the sign polynomial is a sum of terms
$h_u(n)\prod_k C_{u_k}^{(n_k)}(s_k)$, where $s_k$ is the sum at type
$k$. Only profiles with $u\le n$ occur. The coefficient of one
order-eleven sign character with chosen types is $h_u(n)$. Its
contribution to $q_{11}$, after averaging over the other 430 types, is

$$
q_u=B_u\mathbb E_M h_u(u+M),\qquad
B_u=\frac{(441)_{11}\prod_k P_k^{u_k}}{1024\,8^{11}\prod_k u_k!}.
$$

Here $M$ counts independent types on the other sites and $(n)_r$
is a falling factorial. Counting supports and type assignments proves
the formula. For $K\ge12$ there is no budget for an outside flag,
so $h_u(n)$ is constant on admissible populations. Lower cubic counts
retain all their allowed freedom.

## 2. Recompute the signal threshold

The [five-node identity](../math027/PHASE.md) applies through sign order
13. Its coefficients depend only on the sign cube. Using the integer
bounds in [Transport.signal](../math028/Transport.lean) gives

$$
b < 8.658582+1.165217|q_{11}|+12|q_{13}|.
$$

The earlier estimate of $q_{13}$ needs revision. Independently bias
each flag to mean $w=11/13$. Then $t=(1-w)/(1+w)=1/12$. Given type
$k$, choose a sign of mean $\cos(\phi+k\theta)$, independently between
sites. The type probabilities become $p_k(1+w)^3t^k$. The amplitude
of frequency 13 in $\phi$ has complex coefficient

$$
A_{13}=(24/13)^{39}\sum_{K=0}^3 d_K t^K e^{iK\theta},
\qquad q_{13}=\sum_K d_K.
$$

Indeed the order-thirteen terms have no unused flags, and selecting
all positive frequencies contributes $2^{-12}$ in the real-amplitude
convention. Alternating the bounded expectation at 26 equally spaced
angles starting at a peak gives $|A_{13}|\le1$. Extracting each
frequency in $\theta$ yields

$$
|q_{13}|\le (13/24)^{39}(1+12+144+1728)<8\cdot10^{-8}.
$$

Thus $|q_{11}|>0.524060$. Python also checks this with the exact
wave slope and unrounded interpolation constants.

## 3. Pairing the profiles

A direct grid at type $k$ with $r+1$ distinct feasible sums assigns
weight $P_k^r/\prod_{y\ne x}(x-y)$ to node $x$. It kills lower
powers and extracts $P_k^r$ from $s_k^r$. Four such grids for an
order-eleven profile of count 15, scaled by
$D=(441)_{11}/(1024\,8^{11})$, therefore return $q_u$.
The leading coefficient of $C_r$ is $1/r!$. No order-thirteen
profile can dominate $u$ since it would need $K\ge15$.

Summing the 21 singleton costs gives
$\sum_{K=15}|q_u|<0.360471$, forcing a net contribution of magnitude
greater than 0.163589 from $K\le14$.

For the 41 profiles at counts 14 and 15, use [pairs.json](pairs.json).
Its 17 two-profile rules and seven singletons form a partition.
Each row records a group, paired axes, population counts, direct
grids, positive denominator and signed triples $(x,y,c)$. On paired
axes $i,j$ let $d=u_i+u_j$ and project to parity $d$ by averaging
$f(x,y)$ and $(-1)^d f(-x,-y)$. Assign weight $c/\mathrm{den}$
to the projected sample. For every $r+s\le d+2$ of this parity with

$$
(6+i)r+(6+j)s+\sum_{k\ne i,j}(6+k)u_k\le81
$$

the rule returns $P_i^r P_j^s$ on $x^r y^s$ for the group's desired
pairs of exponents and zero for every other such pair.

To see sufficiency, the direct axes kill any lower power than the
specified order. Surviving powers therefore fit the displayed budget
and have paired degree at most $d+2$. A contribution to a desired
pair must come from a character profile dominating the full desired
profile. Order 13 cannot do that even under the new cap. Thus the
scaled rule returns exactly the sum of $q_u$ over the group, independent
of every other coefficient. This includes lower orders that vary
with the population. The absolute cost is $D$ times the product of
the direct absolute weight sums times $\sum |c|/\mathrm{den}$ for
a pair. Each bounded readout obeys the resulting inequality.

Adding costs and using the triangle inequality gives

$$
\left|\sum_{K\ge14}q_u\right|\le
\sum_{G}\left|\sum_{u\in G}q_u\right|
<0.519564,\qquad
\left|\sum_{K\le13}q_u\right|>0.004496.
$$

This excludes confinement of the order-eleven signal to the two
highest cubic counts. It does not exclude a mixed solution.

## 4. One mixed readout passing 293 measurements

Let $v_u$ be the positive integers in [lift.json](lift.json) divided
by $10^{14}$, supported at counts 13–15. Their sum is 0.5241. Use

$$
H=\sum_{r=1,3,5,7,9} L_r C_r^{(441)}(S)/\binom{441}r
-\sum_u (v_u/B_u)\prod_k C_{u_k}^{(n_k)}(s_k).
$$

Take $L_1=b$ and $(L_3,L_5,L_7,L_9)$ equal to
$(-168881816116,860820848089,-1789384853045,1625854986880)/10^9$.
The second sum uses only available profiles. Every lower order
costs at most $9r\le81$. The higher terms have minimum physical
degree at least 18, so the band is exact. Now $q_u=-v_u$ and
$q_{13}=0$. The following tests hold simultaneously.

1. **Condition on the signs.** Averaging over the types gives the
   same lower orders plus $L_{11} C_{11}^{(441)}(S)/\binom{441}{11}$
   with $L_{11}=-1024(0.5241)$. The peak over all sign sums is
   0.999995135 rounded.
2. **Common phase.** At a fixed type configuration, allow each
   sign mean to be $\operatorname{Re}(z_i e^{i\phi})$ with
   $|z_i|\le1$ and independent signs. The frequency-eleven amplitude
   is bounded by $\sum_u v_u\prod_k (n_k)_{u_k}p_k^{-u_k}/(441)_{11}$
   by the triangle inequality. This expression is the mean of the
   same formula on a uniform 32-site subsample with 441 replaced
   by 32. Sampling eleven distinct sites through that subset is
   uniform. Checking all 6,545 count vectors of size 32 gives an
   upper bound below 0.860. This also covers mixtures over types.
3. **Profiles separately.** At any population supporting $u$, a
   scaled product of $T_{u_k}(s_k/n_k)$ over positive orders can
   realize the specified leading coefficient within the box.
   By the leading powers of Chebyshev polynomials and weighted
   AM–GM, its capacity in $q_u$ units is at least
   $D\prod P_k^{u_k} 2^{11-z}(11/441)^{11}/\prod u_k^{u_k}$,
   where $z$ counts positive orders. All 60 magnitudes are smaller.
   These separate completions may use different lower coefficients.
4. **Joint measurements.** Apply the 269 normalized rows from
   [MATH-030](../math030/PROOF.md) to this same $H$, including all
   lower terms. Their largest absolute value is 0.959462 rounded.
   For the 24 new rows the peak ratio to cost is 0.99999 rounded.
   The count-13 contribution is only 0.00454176261931.

## 5. A different pairing breaks the control

At counts $(121,140,100,80)$ use [challenge.json](challenge.json).
It pairs $(3,3,3,2)$ with $(3,4,2,2)$ across two different groups
of the partition. Each magnitude separately is below the new cost.
The sum is 0.04900244777859 and the rule costs less than 0.046495.
Their ratio exceeds 1.053. **Every** readout retaining these two
coefficients at this degree fails the box, even if all remaining
coefficients are replaced. The particular lift also fails directly
on all type-3 sites with all signs positive, where the lower polynomial
alone exceeds 500. The paired test witnesses a failure that persists
under changes to those lower terms.

## 6. Redistribution across four profiles

The failed test invites a repair. Move a magnitude $t$ from
$(3,4,2,2)$ to $(2,5,2,2)$. These belong to the same original pair,
so this preserves all 24 group sums. To fix the first challenge
requires at least 0.00250760615. But [transfer.json](transfer.json)
pairs the receiver with $(2,6,1,2)$ at counts $(80,204,77,80)$.
It has room for less than 0.00246471809.

In fact arbitrary signed redistribution inside these four profiles
fails if their total is retained. The two new groups are disjoint.
The absolute value of their combined signed signal is 0.09065093308976.
Their costs are below 0.046494842 and 0.044113204. By the triangle
inequality, the net contribution of these four profiles must change
by more than **0.000042887**. Other coefficients can be varied freely.
This is a restriction on repairs of the mixed example. A different
initial choice of the four-profile total remains possible.

## 7. Discovery and verification limits

A preliminary search using common sign layers and single profiles
gave bounds above the threshold. An early trial overflowed fixed-width
products and was discarded. A grid screen for nonnegative allocations
suggested the two highest counts could pass older tests. We searched
two-axis grids for groups with shared other coordinates, minimized
absolute evaluation weight, and chose disjoint groups by integer
optimization. For each chosen grid the moment system was solved
again over the rationals. We chose the logical coefficients by
minimizing the sign-layer peak at fixed signal, split the paired
budgets in proportion to individual capacities and assigned the
remainder to count 13. Both challenges were selected after examining
the control. The second arose during exploratory repair after the first PR commit. Neither grid optimality nor blind evaluation is claimed.

Lean checks integer monomial moments including cost 81, coverage,
the budget inequalities and the finite controls stated in Bound.lean.
Python instead tests every allowed character response with binomial
sums, replays prior measurements and checks the subsampling bound.
The reduction, amplitude and interpolation arguments above remain
written proofs. These are same-author calculations. No claim about
feasibility for general mixed degree 81 or the full Song–Yue conjecture
follows.
