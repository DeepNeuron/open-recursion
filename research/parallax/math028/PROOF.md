# What a common phase misses

## The physical question and the relaxation

Use the [MATH-027 reduction and notation](../math027/PHASE.md).
There are $N=441$ independent blocks. Block $i$ has a fair decoded
sign $X_i$ independent of its three fair branch flags. Write $k_i$
for the number of cubic branches, with probabilities
$p=(1,3,3,1)/8$. A signed indicator $Y_{ik}=X_i{\bf1}_{k_i=k}$
is homogeneous of physical degree $6+k$. Each unused individual
flag contributes four. For $S=\sum_i X_i$ the target on physical
levels 6–9 is $aS$ with $b=Na=9.269229326\ldots$ as in
[MATH-026](../math026/PROOF.md). The box is $|H|\le1$ pointwise.
We may project to the signs and counts, average over block permutations
and take the odd part in the signs. These operations preserve feasibility.

Relax the box to just the following tests on this reduced space.

1. $|\mathbb E[H\mid X]|\le1$ on every sign vector.
2. Independently at each block choose **any** distribution on the four
   types. Given type $k$, choose the sign with mean
   $\operatorname{Re}(e^{i\phi}z_{ik})$, $|z_{ik}|\le1$. In the
   resulting expectation require amplitudes at frequencies 11 and 13
   to be at most one. The convention for amplitude is
   $\operatorname{Re}(A_m e^{im\phi})$.

Both tests follow from the box through degree 80. Indeed the sign
order is at most 13. Alternating samples at $2m$ equally spaced angles
isolate harmonic $m$ starting at its peak, since $3m>13$. The earlier
[degree-79 exclusion](../math027/PHASE.md) uses only these tests
and the prescribed signal, with one technical detail. Its coarse
coefficient bound used the box. For a fully box-free argument at 79
use instead the following bound.

For every $z$ with $|z|=1/2$ and $0\le w\le1/3$, the earlier
extraction gives $|Q(z,w)|\le1.001$. Fourier averaging in the argument
of $z$ bounds each coefficient of $z^K$ on this interval by
$1.001\,2^{13}$. Interpolate in $w$ on $0,1/9,2/9,3/9$.
Each Lagrange numerator has coefficient one-norm below 8 and each
denominator has magnitude at least $9^{-3}$. Thus the total
coefficient one-norm is below $14\cdot 1.001\cdot 2^{13}\cdot
4\cdot8\cdot9^3<10^{11}$. This suffices with the old $10^{-90}$
residual. Hence the relaxation still excludes degree 79 and below.

## The extra cubic branch at 80

For $m=11,13$, let $q_m=2^{1-m}\mathbb E[H K_m(S)]$, where
$K_m$ is the sum of all $m$-sign characters. At 80 the only signed
orders at least eleven are 11 with $K+4j\le14$ and 13 with
$K\le2,j=0$, where $K$ counts cubic branches and $j$ counts unused
flags. In the earlier biased probe set $t=(1-w)/(1+w)$ and use
type multipliers $1,z,y,z^3$ **before** dividing by $t^k$ in
the conditional sign mean. Here $|z|\le t$ and $|y|\le t^2$.
The top harmonic divided by $(1+w)^{39}$ is
$$
a_0+a_1 z+a_2 y+a_{11} z^2.
$$
The last two terms distinguish one double mark from two single marks.
At $w=0,z=y=1$ the sum is $q_{13}$. Setting $z=y=0$ and sending
$w$ to one bounds $2^{39}|a_0|$ by one. At $t=1/32$ Fourier
averaging over the circle in $z$ with $y=0$ isolates $a_1,a_{11}$.
Using the circle in $y$ with $z=0$ isolates $a_2$. Consequently
$2^{39}|a_1|<128$ and both quadratic magnitudes times $2^{39}$
are below $4096$, using $32^2(33/32)^{39}<4096$.

Tie $y=z^2$ again. Counting the single negative frequency among the
thirteen factors gives
$$
A_{11}=(1+w)^{33}Q(z,w)+(1+w)^{39}
[13a_0+(12z+\bar z)a_1+(12z^2+\bar z^2)a_2+
(11z^2+2|z|^2)a_{11}].
$$
At $z=i$ the last multipliers are $-13$ and $-9$. Their top
harmonics agree. Treating them as one coefficient would lose this
difference. The entire leakage for $0\le w\le1/3$ is below
$13(4/3)^{39}8321/2^{39}<0.015$ and $|q_{13}|\le8321/2^{39}$.

Write $Q=\sum c_{Kj}z^K w^j$, using the normalized order-eleven
inner products in [the phase expansion](../math027/PHASE.md).
Then $Q(1,0)=q_{11}$. The same five-node interpolation identity
gives
$$
9.269229 < b < 8.658582+1.165217|q_{11}|+12(16\cdot10^{-9}),
\qquad |q_{11}|>0.524.
$$

For a physical solution apply the earlier 32-sample rule $R$. Its
cost is below 0.504. All old monomial errors are below $10^{-90}$
and their total coefficient one-norm is below $10^{48}$ by the
earlier count, unchanged since $j\le3$. The four new absolute
errors $|{\bf1}_{j=0}-R(z^{14-4j}w^j)|$ are respectively below
0.561, 0.148, 0.040 and 0.011. Therefore
$$
0.524 < |q_{11}| < 0.512 + 0.561\sum_{j=0}^3 |c_{14-4j,j}|.
$$
The sum exceeds **0.021**. This bound includes unsigned information.

## Interpolate each population separately

For an order-eleven profile $\alpha=(a_0,a_1,a_2,a_3)$ of multiplicities
(now unrelated to the harmonic coefficients), put $K=\sum k a_k$.
Let $q_\alpha$ be the contribution to $q_{11}$ obtained by expanding
each $X_i=\sum_k Y_{ik}$ and keeping that profile. For $K=13,14$
there is no room for unused flags. By symmetry the corresponding part
of $H$ is a single coefficient $h_\alpha$ times the sum over disjoint
unordered sets of sizes $a_k$ of the products of the corresponding
$Y_{ik}$. Orthogonality gives
$$
q_\alpha = 2^{-10} h_\alpha (N)_{11}
            \prod_k p_k^{a_k}/a_k!,
$$
where $(N)_r$ is the falling factorial and the factorial denominators
are inside the product.

Fix counts $n_k$ with total $N$. Let $s_k$ be the sum of signs of
type $k$. The profile contributes $h_\alpha\prod_k K_{a_k}^{(n_k)}(s_k)$.
Each character sum has leading coefficient $1/a_k!$ by its three-term
recurrence. In group $k$ select $a_k+1$ distinct feasible sign sums
$G_k$ and apply the leading-coefficient rule with weights
$1/\prod_{y\in G_k,y\ne x}(x-y)$. Take the tensor product of the four rules.

Every signed order below eleven loses at least one factor by degree.
At order eleven only $\alpha$ survives. Every order-thirteen term
also dies. To escape it would have to dominate $\alpha$ coordinatewise,
which would cost at least $K$ cubic branches when only two are allowed.
Fixing the flags makes all unused flag factors constants. The physical
box on this Cartesian grid thus implies
$$
|q_\alpha|\le \frac{(N)_{11}}{1024}\prod_k
\left(p_k^{a_k}\sum_{x\in G_k}
\frac1{\prod_{y\in G_k,y\ne x}|x-y|}\right).
$$

[The grids](nodes.json) store multiplicities, counts and sign sums.
They approximate Chebyshev extrema on the appropriate parity lattice.
Each profile may use a different population because its coefficient
has no unused flags. The 39 bounds sum to **0.480814831** rounded,
of which less than **0.284** belongs to $K=14$. Hence
$|\sum_{K\le12}q_\alpha|>0.043$. The Lean calculation rounds each
one-dimensional absolute weight upward at precision $10^{-40}$.
The conclusion concerns the net signal. It does not bound the number
of physical inputs on which the readout is large.

## A physical lift that passes the relaxation and fails the box

Take $p(S)$ to be the conditional mean given all signs of the
[cubic degree-89 readout](../math027/ROUTING.md). Write
$p(S)=\sum_{r=1,3,\ldots,11} L_r K_r(S)/\binom Nr$ with
$L_r=\mathbb E[p(S)K_r(S)]$. It satisfies the conditional box and
$L_1=b$. To compute $q=L_{11}/1024$ directly from a monomial
$U^iV^jT^k$ at the top order, all eleven signed sites are distinct.
Their assigned majority flags have probability $2^{-11}$.
Only $U^{11}T$ can have $k>0$ there, and its conditional mean of
$T$ is eleven. Thus for the repaired coefficients $d_{ijk}$,
$$
q=\frac{(N)_{11}}{2^{21}}\sum_{i+j=11}11^k d_{ijk}
=-0.614271588\ldots
$$
where the decimal is rounded. Python checks all layers and Lean
computes this top coefficient independently.

Keep $aS$ unchanged. At orders 3, 5, 7 and 9 replace every factor
$X_i$ in each character by $Y_{i0}/p_0$. At order 11, for each
eleven-set average the products of $Y_{ik}/p_k$ over all assignments
of type multiplicities $\alpha=(2,5,3,1)$. Keep the same multipliers
$L_r/\binom Nr$. Conditional expectation restores every original
character. The changed terms are homogeneous of degrees $6r$ for
$r<11$ and $66+14=80$ for $r=11$. This preserves the band and
pointwise ABAB reversal because every product is odd in the signs
and the loop fixes the flags.

Frequency thirteen vanishes. In frequency eleven, take absolute
values inside the assignment sum. This replaces all complex
multipliers by one. The resulting nonnegative sum is affine in
each block's type probabilities separately. Its maximum is attained
by deterministic types, and setting all multipliers to one realizes
the bound. With population counts $n$ the amplitude there is
$$
|q|\frac{\prod_k (n_k)_{a_k} p_k^{-a_k}}{(N)_{11}}.
$$
The maximum occurs at $(80,201,120,40)$. Starting at $n_k=a_k$,
the successive multiplication factors $(n_k+1)/(n_k+1-a_k)$
decrease. At this allocation every next factor is at most every
last accepted factor, proving optimality. A dynamic program in
the tests checks it independently. The peak is **0.987989558**
rounded. This proves the relaxed minimum is 80.

Yet the grid bound for this one profile is **0.071190472** rounded.
Even changing all lower orders cannot repair this profile with its
coefficient fixed. A direct failed input has all signs positive and
all types 3. Only $aS$ remains and equals $b>9$ while the wave
equals $-1$. This is a failure of the proposed sufficiency test.
The unrestricted interval stays at **80–89**. A natural next search
would couple multiple profiles on the same sign grids and retain
the unused-flag terms on the degree boundary.
