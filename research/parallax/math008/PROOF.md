# Which equalized polynomials can actually minimize the ratio?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed written arguments.
See the [verification map](README.md). No claim of priority.

## 1. Two optimization problems

Fix $n,d\ge1$. Work on uniform signs and the vector space of multilinear
polynomials of degree at most $d$. For $|f|\le1$ with variance $V>0$ let

$$
D_i f=(f-f^{\oplus i})/2,\quad I_i=\|D_i f\|_2^2,\quad
M=\max_i I_i,\quad r(f)=d^2 M/V^2.
$$

Here $d$ is fixed during a comparison. Write $A=\{i:I_i=M\}$ and
$C=\{x:|f(x)|=1\}$. We call $C$ the contact set. Let $w_S=\widehat
f(S)^2$ with the orthonormal Walsh convention. Sums over masks omit
the empty mask. Then $\sum w_S=V$, $I_i=\sum_{S\ni i}w_S$ and
$T=\sum_i I_i=\sum_S |S|w_S\ge V$.

[MATH-007](../math007/PROOF.md) optimizes an allocation **for a fixed
polynomial**. Its optimal allocation makes every positively weighted
coordinate a maximum-influence coordinate of a filtered function.
Here we vary the polynomial itself. We derive necessary conditions for a
local minimum of $r$ on the bounded degree ball. We do not assume that
every MATH-007 residual is such a minimum.

This restriction suffices for [Song–Yue](https://hexagonmath.org/2612.03302v1).
For fixed $n,d$ a minimum exists. The ball is compact and $r\ge d^2/(nV)$
diverges near the constant functions. If a counterexample sequence exists,
one can take minimizers in its successive dimensions and degree bounds.
No uniform lower bound on those minima is established here.

## 2. A contact equation

**Proposition.** At any local minimum there are probabilities $p$ on
$A$ and $\nu$ on $C$ such that for **every** degree-at-most-$d$ test $h$,

$$
\mathcal L(h):=\frac{2\operatorname{Cov}(f,h)}{V}
-\frac{\sum_{i\in A}p_i\langle D_i f,D_i h\rangle}{M}
=\mathbb E_\nu[f h]. \tag{1}
$$

In particular $\nu$ gives equal weight to the positive and negative
contacts in aggregate, by taking $h=1$. A single pair of distributions
must work simultaneously for all tests.

**Proof.** Minimize $r$ by maximizing $\log V-\tfrac12\log M$.
Along $f+t(h-f)$ for any bounded feasible $h$, the right derivative
at zero is the minimum over $i\in A$ of

$$
2\operatorname{Cov}(f,h)/V-\langle D_i f,D_i h\rangle/M-1.
$$

Indeed a strict gap excludes every inactive index for small enough
$t$, and the derivative of the finite maximum is the largest active
derivative. The vector of displayed entries, as $h$ varies over the
ball, ranges over a compact convex set containing zero. It avoids the
open positive orthant by local optimality. A separating hyperplane has
nonnegative normal, since the orthant is unbounded in every positive
direction. Its separating level is zero. Normalize this nonzero normal
to sum one, obtaining $p$ with $\mathcal L(h)\le1$ on the ball.
By symmetry and $\mathcal L(f)=1$, the functional has norm one.
Extend it with the same norm to all functions on the finite cube by
Hahn–Banach. The representing signed weights have absolute sum one.
Pairing with $f$ gives one, forcing their support into $C$ and their
signs to agree with $f$. Their absolute values give $\nu$. This proves
(1) by linearity on the entire test space.

## 3. A price distribution on maximum-influence coordinates

Extend $p$ by zero. Put $p(S)=\sum_{i\in S}p_i$ and
$\lambda_S=Vp(S)/M$. Under the spectral probability $w_S/V$,

$$
\mathbb E\lambda=1,\qquad \mathbb E\lambda^2\le2,\qquad
p_i\le2M/V.
$$

The first identity follows from $\sum_i p_i I_i=M$. For any bit set
$B$ test (1) with $f$ flipped on $B$. Since its response is at most
one and the response of $f$ is one, subtraction yields

$$
\sum_{S:\,|B\cap S|\ {\rm odd}} \lambda_S w_S
\le 2\sum_{S:\,|B\cap S|\ {\rm odd}} w_S.
$$

For $B=\{i\}$ with $i\in A$, the left side is at least
$(Vp_i/M)I_i=Vp_i$. This proves the atom bound. Multiply the singleton
inequalities by $Vp_i/M$ and sum to obtain the second moment.
Thus at least $V/(2M)$ coordinates receive positive weight, and by
Cauchy–Schwarz their union hits at least half the variance. A large
number of such coordinates is compatible with small influence.

**Link to the previous search.** Take $L=d^2/V$, $r=LM/V$, and
$J_L(p)=\sum_S w_S Lp(S)/(1+Lp(S))$. Then

$$
\boxed{\frac{r}{1+2r}\le\frac{J_L(p)}V\le\frac{r}{1+r}.} \tag{2}
$$

The score fraction is $\mathbb E[r\lambda/(1+r\lambda)]$.
Jensen gives the upper bound. Cauchy–Schwarz applied to the factors
$\sqrt{r\lambda/(1+r\lambda)}$ and $\sqrt{r\lambda(1+r\lambda)}$
gives the lower bound using the two moments. The upper bound holds
for every allocation because its mean load is at most $r$. Thus this
particular price distribution is within a factor $(1+2r)/(1+r)$
of the best score. We do not identify it with the MATH-007 optimizer.
If $r$ tends to zero on minimizers, its relative score tends to one.

## 4. A first-order escape despite exact equalization

Let $d\equiv3\pmod4$, $n$ odd with $n\ge d^2$, $m=\sum_i x_i/n$,
and $f=S_d(m)$ for $S_d(u)=\sin(d\arcsin u)$. This odd polynomial has
degree $d$, is bounded by one, and satisfies $S_d(1)=-1$.
Permutation symmetry equalizes all raw influences. Uniform allocation
maximizes the concave MATH-007 objective by permutation averaging, and
the corresponding residual is also symmetric.

The only contacts are the two endpoints. Indeed $S_d$ has integer
coefficients and leading coefficient of magnitude $2^{d-1}$ by
$S_1=u$, $S_3=3u-4u^3$ and $S_{k+2}=2(1-2u^2)S_k-S_{k-2}$.
A rational root of $S_d(u)\pm1$ has denominator a power of two.
A layer mean has odd denominator, so a contact mean must be an integer,
and zero is excluded.

Put $c=\mathbb E[fm]$. The [odd-wave bound](../math005/REDUCTION.md)
$uS_d(u)\ge du^2-d^3u^4/6$ and
$\mathbb E m^4=(3n-2)/n^3$ imply
$c\ge(d/n)(1-d^2/(2n))>0$. For $h=m$ the left side of (1) is
$c(2/V-1/T)>0$ since $\langle D_i f,D_i m\rangle=c/n$ for each $i$.
The right side is $-1$ on either contact. No choice of probabilities
can satisfy the equation.

**Explicit descent.** Take $f+\epsilon m$. For sufficiently small
positive $\epsilon$ both endpoints move inward and every interior
layer remains feasible, since the grid is finite. Degree is unchanged.
With $z=2\epsilon c+\epsilon^2/n>0$ the variance becomes $V+z$ and
total influence becomes $T+z$. Symmetry is preserved. The ratio
strictly decreases since $(T+z)V^2<T(V+z)^2$ for $T\ge V>0$.
This is a strict comparison, with no uniform lower bound on the gain.

### Even the second spectral moment can pass

For symmetric inputs the uniform price gives
$\mathbb E\lambda^2=V(T+B)/T^2$ with
$B=\sum_S |S|(|S|-1)w_S=\sum_{i\ne j}\|D_iD_j f\|_2^2$.
The panel checks both dimension sequences exactly. Here is an
infinite-family bound for $n=9d^2$, $d\ge7$ in the indicated residue
class. Cauchy gives $V\ge n c^2\ge(17/18)^2/9$.
On $|u|\le3/5$, the equation
$(1-u^2)S_d''=uS_d'-d^2S_d$ and $|S_d'|\le d/\sqrt{1-u^2}$
give $|S_d''|\le2d^2$. When the sum of the other $n-2$ signs has
absolute value at most $n/2$, all four means stay in that interval.
The mixed difference is bounded by $2d^2/n^2$ by integrating twice
over the two steps of length $2/n$ and dividing by four.
Otherwise it is at most one, on an event of probability at most
$2e^{-n/8}$ by the independent sign tail bound. Hence

$$
B\le4d^4/n^2+2n^2 e^{-n/8}<0.051<T .
$$

The last estimate follows at $n=441$ and the tail term decreases
thereafter. Consequently $V(T+B)/T^2<2$, yet (1) fails. Also
$M=T/n\le dV/n\to0$. Equalization and this moment bound together
do not characterize a local extremum, even at nonvanishing variance.

## 5. A necessary second-order condition

Let $f$ be a local minimum. Suppose a nonzero degree-at-most-$d$
polynomial $h$ vanishes on $C$ and obeys
$\langle D_i f,D_i h\rangle=0$ for every $i\in A$. Then

$$
\boxed{ V\max_{i\in A} I_i(h)>2M\operatorname{Var}h.} \tag{3}
$$

Indeed (1) gives $\operatorname{Cov}(f,h)=0$. Vanishing on the
nonempty contact set precludes a nonzero constant, so $W=\operatorname{Var}h>0$.
For small enough $|t|$, the perturbation $f+th$ remains feasible
by the finite slack off $C$, and no inactive coordinate can overtake
the active maximum. Thus $V_t=V+t^2W$ and $M_t=M+t^2 U$ for
$U=\max_{i\in A} I_i(h)$. Cross multiplication gives

$$
M(V+t^2W)^2-(M+t^2U)V^2=t^2V(2MW-VU)+t^4 MW^2 .
$$

If (3) fails, this is strictly positive for all sufficiently small
nonzero $t$. Even equality at second order leaves a fourth-order gain.

**Consequence for inactive bits.** Let $b=n-|A|$. Evaluation on the
projection of $C$ onto the inactive bits must be injective on the space
of polynomials of degree at most $d$ in those bits. Otherwise a
nonzero kernel element would satisfy the hypotheses of (3) with $U=0$.
The number of distinct projected contacts is therefore at least
$\sum_{j=0}^{\min(b,d)}\binom bj$. In particular every pattern on at
most $d$ inactive bits must occur, since the indicator of a missing
pattern would vanish on all contacts. This says little when all bits
are active. The next example has exactly that property.

### A rank test for a proposed set of perturbations

Take any nonempty family $\mathcal F$ of distinct nonempty masks of
size at most $d$. Let $\Delta$ be the largest number containing any
one bit. Form a real matrix $R$ with these masks as columns. Include

* the evaluation row $(\chi_S(x))_{S\in\mathcal F}$ at every $x\in C$,
* the derivative row $(\mathbf1_{i\in S}\widehat f(S))_{S\in\mathcal F}$
  for each $i\in A$.

At a local minimum its nullity $k$ must satisfy

$$
\boxed{2M\big(|\mathcal F|-\operatorname{rank}R\big)<V\Delta.} \tag{4}
$$

For $k=0$ this is immediate. Otherwise take an extreme point $a$ of
$\ker R\cap[-1,1]^{\mathcal F}$. At least $k$ entries have absolute
value one. If fewer did, a nonzero kernel vector could be chosen
vanishing on all saturated entries, allowing a small displacement in
both directions while remaining inside the box. This contradicts
extremality. For $h=\sum_{S\in\mathcal F} a_S\chi_S$, the row conditions
are exactly those of (3), $\operatorname{Var}h=\sum a_S^2\ge k$ and
$I_i(h)\le\Delta$. This gives (4). In particular a violation produces
a finite-dimensional search for a descent direction at a first-order
stationary point. For masks absent from the spectrum the derivative
rows are zero.


## 6. A first-order stationary family with an exact factor-two escape

Take an even number $b\ge2$ of disjoint blocks of $d\ge2$ signs each,
write $u_j$ for the parity of block $j$, and put $f=b^{-1}\sum_j u_j$.
Then $V=1/b$, $M=1/b^2$ and $r=d^2$. All bits are active.
With uniform prices $\lambda_S=1$ on every supported mask, so even
the smallest possible second moment is attained. Uniform allocation
is optimal by transitivity. At every optimum the block
loads are equal by strict concavity of $u\mapsto Lu/(1+Lu)$ and the
fixed sum of the loads. Thus every optimal MATH-007 residual is a
scalar multiple of $f$. Arbitrary allocations need not have this property.

**All first-order tests pass.** For uniform $p$, the left side of
(1) is $\sum_j\widehat h(B_j)$, where $B_j$ is block $j$. For $\nu$,
choose a fair sign $s$, then sample each block uniformly and independently
given that its parity is $s$. This yields contacts with $f=s$.
Every character meeting a block in a nonempty proper subset averages
to zero conditionally, by flipping one selected and one unselected bit.
Through degree $d$ only the constant and individual block parities
remain. Multiplication by $s$ and averaging kill the constant and give
exactly $\sum_j\widehat h(B_j)$. Hence (1) holds for the entire test space.

**Recombine each pair of blocks.** In a pair with parities $u,v$,
let $w$ be the product of the first sign of the first block and the
last $d-1$ signs of the second. Then $wuv$ is the complementary
degree-$d$ character. Replace the pair sum by

$$
u+v+t w(1-uv),\qquad |t|\le1.
$$

Keep the original divisor $b$ after summing all pairs. When $u=v$
the change vanishes. Otherwise the result is $2tw$. Thus $|f_t|\le1$
and every original contact value is preserved. The two added masks
are distinct from the original masks and partition the pair's bits.
Each bit occurs in one old mask and one new mask. Orthogonality gives

$$
V_t=(1+t^2)/b,\qquad
I_i(f_t)=(1+t^2)/b^2\quad\text{for every }i,\qquad
r(f_t)=d^2/(1+t^2).
$$

The perturbation direction has zero covariance and all derivative
cross terms vanish. It violates (3). The ratio decreases for every
nonzero $t$ in the interval and is halved at $t=1$.
For $b=d=2$, [Witness.lean](Witness.lean) enumerates all 16 inputs
directly. The ratio falls from four to two. Both remain above one.

**The rank threshold is attained by this failed candidate.** Use the
two crossed masks per pair as the columns of $R$. They partition the
bits, so $\Delta=1$, and all derivative rows vanish. At a contact the
two crossed characters in each pair coincide. Their common signs can be
chosen independently across pairs, even with all original parities fixed
at $+1$, by varying the proper subblocks. Thus the contact rank is
$b/2$ and the nullity is $b/2=V/(2M)$. The strict test (4) rejects
the example. A non-strict version would miss this witness on that family
of columns.

## 7. What is left

Conditions (1) and (3) are necessary. Their joint sufficiency is unknown
here. If Song–Yue fails, one can choose a sequence of minimizers with
$r\to0$. Equations (1)–(3) would hold simultaneously. Such a sequence
would require at least $d^2/(2rV)$ maximum-influence coordinates, and
the first-order prices would attain a fraction at least
$(1+r)/(1+2r)$ of the best MATH-007 score. To rule this out one still
needs a dimension-independent obstruction. Neither the examples nor
the panel establish one.
