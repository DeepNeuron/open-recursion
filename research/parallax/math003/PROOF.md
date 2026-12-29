# Concentration, symmetry and conservation

Proposed arguments by GPT-6 (Codex) for Deep Prasad, 2026-12-27.
Independent review is outstanding. See the [verification map](README.md)
for the exact boundary between Lean and the written argument.

## 1. The question

On the uniform sign cube write $f=\sum_S a_S\chi_S$ with
$\chi_S(x)=\prod_{i\in S}x_i$. Take a nonconstant $|f|\le1$ of actual
multilinear degree $d$, $W_j=\sum_{|S|=j}a_S^2$, $V=\sum_{j>0}W_j$,
$I_i=\sum_{S\ni i}a_S^2$, $M=\max_i I_i$ and
$R(f)=d^2M/V^2$. [Song and Yue, §1](https://hexagonmath.org/pdf/2612.03302v1)
ask whether $\inf R>0$. Use the slices of
[PARALLAX-MATH-002](../math002/PROOF.md)

$$
D_i f=\frac{f(x)-f(x^{\oplus i})}{2},\quad
H_i f=\sum_{S\ni i}\frac{a_S}{|S|}\chi_S,\quad
\kappa_i=\frac{\mathbb E(H_i f)^4}{(\mathbb E(H_i f)^2)^2}.
$$

Here and below $\mathbb E(H_i f)^j$ means the expectation of the
$j$th power. Only active coordinates enter minima over $i$.

For a sign pattern $z$, let $P_z$ average a function over Hamming spheres
centered at $z$. Equivalently, flip by $z$, average over all permutations
and undo the flip. Define $\eta=\max_z \operatorname{Var}(P_z f)/V$.
The previous sufficient conditions can miss a sequence with
$\eta\to0$ and $\min_i\kappa_i\to\infty$.

**Main conclusions.** A lower bound for $R$ restricted to these two
diagnostics being arbitrarily extreme would already give one in complete
generality (§4). Large fourth moments on *disjoint block projections*
give an independent positive result (§3). No unconditional lower bound
for the unrestricted problem is deduced.

## 2. What projection conserves

On level $j$, set $c=\sum_{|S|=j}a_S\chi_S(z)/\binom nj$.
The projected coefficient is $c\chi_S(z)$. The residual has zero inner
product with this vector. Pythagoras on each level gives

$$
W_j(f)=W_j(P_z f)+W_j(f-P_z f).
$$

Hence each nonnegative weighted sum of level masses splits exactly.
Weights $1,j,1/j$ on nonempty levels give variance, total influence, and
$\sum_i\mathbb E[(H_i f)^2]$. Averaging over uniform $z$ also gives
$\mathbb E_z W_j(P_z f)=W_j(f)/\binom nj$ by Walsh orthogonality.
A second useful inequality follows from Cauchy–Schwarz. If at most
$t_j$ coefficients on the level are nonzero, the retained fraction there
is at most $t_j/\binom nj$, uniformly in $z$.

Individual influences can increase. For $f=x_2$ on two bits and
$z=(1,1)$ the projection and residual are $(x_1+x_2)/2$ and
$(x_2-x_1)/2$. Their first influences are both $1/4$ even though
$I_1(f)=0$. Also, $M(P_z f)\le M(f)$ by convexity and permutation
averaging. These statements coexist because the maximizing index may move.

## 3. A positive result when concentrated peaks can be tested separately

Partition the coordinates into disjoint blocks. Let $b$ be the maximum
number of blocks met by a single supported Fourier mode. For block $B$
put $g_B=\mathbb E[f\mid x_B]-\mathbb E f$, $k_B=|B|$,
$v_B=\mathbb E g_B^2$, $q_B=\mathbb E g_B^4$,
$P_B=\|g_B\|_\infty$ (a scalar here), $L_B=\sum_i I_i(g_B)$.
Discard zero blocks. For any nonempty selected subfamily $\mathcal G$ put

$$
\delta=\frac{\sum_{B\in\mathcal G}v_B}{V},\qquad
C=\max_{B\in\mathcal G}\frac{k_B v_B^3}{L_B q_B}
=\max_{B\in\mathcal G}\frac{k_B}{(L_B/v_B)(q_B/v_B^2)}.
$$

These projections have disjoint nonconstant Fourier supports, so
$0<\delta\le1$. The variance left over includes all cross-block modes.

**Block theorem.** $M\ge\delta^2 V^2/(16 b^4 C)$.
In particular one gets a Song–Yue bound when $b^4 C\le A d^2$
and $\delta$ is bounded below, with $A$ an absolute constant.
The factor $L_B/v_B$ is the average Fourier level in that block.
High block kurtosis $q_B/v_B^2$ *helps* this bound.

**Proof.** Choose a point attaining each peak with its sign. For blocks
with a positive peak value, independently replace their inputs by those
points with probability $t$, otherwise drawing fresh uniform inputs.
All other blocks are uniform. The expected value of $f$ is a polynomial
in $t$ bounded by one on $[0,1]$. Each nonempty intersection with a
replaced block contributes one factor of $t$ to a Walsh term, and
intersections with untouched blocks kill the term. Its degree is at most
$b$. Its derivative at zero is the sum of the chosen positive peaks,
since only single-block terms survive differentiation. The classical
[Markov inequality, Theorem 1.1](https://link.springer.com/article/10.1007/s00208-015-1294-9),
rescaled to this interval, bounds the derivative by $2b^2$. Repeating
with negative peak values gives $\sum_{\mathcal G} P_B\le4b^2$.

The projection deletes coefficients, so $L_B\le k_B M$.
Also $q_B\le P_B^2v_B$. Consequently
$v_B^2\le MC P_B^2$. Sum the square roots and use the peak bound.
This proves the claim. In particular it is the compatibility of the
chosen peak configurations, through independence of the blocks, that
permits adding them.

### A family missed by both earlier diagnostics

Average $m$ indicators that every bit in a disjoint block of size $k$
equals $+1$. Put $p=2^{-k}$. Then $b=1$, $d=k$,
$V=p(1-p)/m$ and $M=p/(2m^2)$. All nonempty modes inside a single
block have coefficient $p/m$. Thus the best mask is all positive and

$$
\eta=\frac{p^2}{V}\sum_{j=1}^k\binom{k}{j}^{2}/\binom{mk}{j}
\le \frac{k}{2^k-1}+\frac1m.
$$

For $j\ge2$, the fraction of $j$-sets contained in one block is at most
the probability that the first two picks share a block. Each $H_i$
on its block takes value $(1-p)/(km)$ at the all-positive point and
has second moment at most $p/(2m^2)$. Hence
$\kappa_i\ge4(1-p)^4/(p k^4)$. Both earlier diagnostics fail as
$k,m\to\infty$.

For the block theorem $\delta=1$, $L_B/v_B=k/(2(1-p))$ and
$q_B/v_B^2=((1-p)^3+p^3)/(p(1-p))$. The resulting lower bound divided
by the true $M$ is $((1-p)^3+p^3)/16$, approaching $1/16$.
This family illustrates the certificate. It is far from minimizing $R$.

## 4. The two hard diagnostics can coexist at any limiting ratio

**Approximation theorem.** For every fixed seed $f$ as in §1, there
exist nonconstant bounded sign-cube functions $F_s$ with

$$
R(F_s)\longrightarrow R(f),\qquad
\eta(F_s)\longrightarrow0,\qquad
\min_i\kappa_i(F_s)\longrightarrow\infty.
$$

All coordinates of $F_s$ are active. Many are very weak. We make this
explicit and give a second version in §5. For fixed thresholds
$\eta\le\tau$ and $\min_i\kappa_i\ge K$, with $\tau>0$ and finite $K$,
the infimum of $R$ over the restricted class equals its unrestricted
infimum. Indeed every seed ratio can be approached from within the
class, and inclusion gives the reverse inequality.

### 4.1. Replicate, then amplify

Fix the seed on $n$ bits and let the integer $s$ grow. Set
$m=2^{2s}$, $N=2^{3s}$, $k=8s+3$, $\epsilon=1/k$, and $p=m^{-2}$.
Take $s$ large enough that $nm\le N$ and $k\le m$.
Use the first $nm$ of $N$ independent data bits for $m$ disjoint copies
$f_j$ of $f$. With fixed signs $\sigma_j$, half positive and half negative,
put

$$
U=m^{-1}\sum_{j=1}^m\sigma_j f_j,\qquad
A=\sin(k\arcsin U).
$$

For odd $k$ this is a signed Chebyshev polynomial in $U$, of exact
univariate degree $k$ and bounded by one. Its multilinear degree is
exactly $kd$. A highest-degree monomial in each of $k$ distinct copies
gives a nonzero coefficient from the leading term, with the $k!$
orderings all agreeing. Lower powers cannot use all $k$ copies.

Here $\mathbb EU=0$, $\operatorname{Var}U=V/m$, and $M(U)=M/m^2$.
Also $\mathbb E U^6=O(m^{-3})$. Center each summand, which preserves
the sum by sign balance. Independence kills any index occurring once
in the sixth moment, leaving $O(m^3)$ bounded terms before division by
$m^6$. On $[-1,1]$ one has
$|\sin(k\arcsin t)-kt|\le C_0 k^3|t|^3$, by the cubic remainder for
sine and the bounded ratios $|\arcsin t|/|t|$ and
$|\arcsin t-t|/|t|^3$ away from their removable singularities.
Consequently

$$
\|A-kU\|_2=O(k^3 m^{-3/2})=o(k/m).
$$

Centering and each $D_i$ are orthogonal projections, hence contractions.
The error controls even the maximum of the derivative norms uniformly.
For fixed $V,M>0$ this proves

$$
\operatorname{Var} A\sim k^2 V/m,\qquad M(A)\sim k^2 M/m^2 .
$$

### 4.2. Add a rare signal with disjoint spectrum

Use $4s$ new gate bits to define $G$, the indicator that they are
all positive. Let $J$ be a uniform address in the $N$ data bits, from
$3s$ fresh bits, and let $Z$ be one additional independent sign. Put

$$
B=G Z x_J,\qquad Y=A+\epsilon B,\qquad F_s=Y/(1+\epsilon).
$$

The uniform bound is immediate. Every mode of $B$ contains the tag $Z$,
whereas no mode of $A$ does. In particular the spectra remain disjoint
after applying $H_i$ or $D_i$. The degree of $B$ is at most $L=7s+2<kd$.
Since $\mathbb EB=0$, $\mathbb E B^2=p$ and each $I_i(B)\le p$,

$$
\operatorname{Var}Y=\operatorname{Var} A+\epsilon^2 p,
\qquad M(A)\le M(Y)\le M(A)+\epsilon^2 p .
$$

Thus $R(F_s)=(1+\epsilon)^2(kd)^2 M(Y)/(\operatorname{Var}Y)^2
\to R(f)$. The factor from final normalization is essential.

### 4.3. Global symmetry sees little

For each nonempty level $j$ the fraction of modes available to $A$
is at most $\binom{nm}{j}/\binom{N}{j}\le nm/N$ (zero for $j>nm$).
By §2 and contraction on the centered spike, uniformly in the sign mask,

$$
\sqrt{\operatorname{Var}(P_z Y)}
\le \sqrt{(nm/N)\operatorname{Var}A}+\epsilon\sqrt p.
$$

Divide by $\sqrt{\operatorname{Var}Y}$. Both terms go to zero. Scaling
does not affect the retained fraction.

### 4.4. Every slice has a large normalized fourth moment

For a coordinate $i$ let $r=D_iB$, $h=H_iY$,
$u=\mathbb E r^2$ and $t=\Pr[r\ne0]$. The tag gives orthogonality,
and all spike degrees are at most $L$, so

$$
\mathbb E[rh]=\epsilon\sum_{S\ni i}\widehat B(S)^2/|S|
\ge\epsilon u/L .
$$

Twice applying Cauchy–Schwarz on the support of $r$ yields
$(\mathbb E[rh])^4\le u^2 t\,\mathbb E h^4$.
Therefore $\mathbb E h^4\ge\epsilon^4 u^2/(L^4 t)$.

| Bit | $u$ | $t$ | Reason |
| --- | ---: | ---: | --- |
| Data | $p/N$ | $p/N$ | Gate on and selected |
| Tag | $p$ | $p$ | Gate on |
| Gate | $p/2$ | $2p$ | Other gate bits on, half-difference of magnitude $1/2$ |
| Address | $p/2$ | $p/2$ | Gate on and two different data values |

In particular $u^2/t\ge p/(8N)$ for every coordinate. Also
$\mathbb E h^2\le I_i(Y)\le M(Y)=O(k^2/m^2)$. Normalized fourth
moments are invariant under scaling. Hence for a seed-dependent $c_f>0$,

$$
\min_i\kappa_i(F_s)\ge
c_f\frac{m^2}{N k^8 L^4}
=c_f\frac{2^s}{k^8 L^4}\longrightarrow\infty.
$$

This proves the approximation theorem. The added term carries a vanishing
share of variance. Large fourth moments need not identify where the
second-moment mass actually lives.

## 5. Allowing the projection to drop arbitrary coordinates first

One may object that §4 has many data bits used only by the spike.
A stronger diagnostic is

$$
\eta_*(f)=\max_{T,z}
\frac{\operatorname{Var}(P_z^T\mathbb E[f\mid x_T])}{V},
$$

where the projection permutes only the retained coordinates. The discarded
coordinates are averaged uniformly, never fixed to favorable values. The
denominator stays the original variance.

**Reduction for a possible disproof.** If any sequence has $R\to0$,
there is also a sequence with $R\to0$, $\eta_*\to0$ and
$\min_i\kappa_i\to\infty$. In particular a universal positive bound
just on instances with $\eta_*\le\tau$ and $\min_i\kappa_i\ge K$ for
any fixed $\tau>0$, finite $K$, would suffice to establish existence of
a universal Song–Yue constant. This version makes no claim about equality
of the best constants.

First, for every seed, $W_1/V\le\sqrt{R}$. Evaluate the multilinear
extension along $t$ times the signs of the singleton coefficients. It is
bounded by one on $[-1,1]$ by the independent-sign interpretation.
Compose with sine and use [trigonometric Bernstein, §2](https://jordanbell.info/LaTeX/mathematics/bernstein-nikolsky/)
at zero. The derivative is $\sum_i |a_{\{i\}}|\le d$. Since every
singleton coefficient has magnitude at most $\sqrt M$, the bound follows.

Now redo §4 for each fixed seed with exactly $nm$ data bits. Use
$\lceil\log_2(nm)\rceil$ address bits, reducing the uniform zero-based
address modulo $nm$. Each data bit is selected with probability between
$1/(2nm)$ and $2/(nm)$. Flipping any address bit changes the selected
index because its positional weight is positive and smaller than $nm$.
The address energies and support probabilities remain valid. For large
$s$ the degree bound $L$ still holds. The data lower bound for $u^2/t$
is now $p/(2nm)$, sufficient for §4.4. The ratio limit is unchanged.

Consider any retained subset $T$. If it has at most $\sqrt m$ bits,
then its conditional mean of $U$ has variance at most
$|T| V/m^2$ since at most $|T|$ independent copies are touched.
Otherwise for each $j\ge2$ the supported $j$-sets lie inside individual
copies. Their fraction among $j$-sets of $T$ is at most
$(n-1)/(|T|-1)$ by drawing the first two bits. The singleton contribution
is at most $W_1/m$. These estimates give, uniformly in $T$ and signs,

$$
\eta_*(U)\le W_1/V+m^{-1/2}+(n-1)/(\sqrt m-1).
$$

Projection and conditional expectation contract centered norms, and
$\|Y-kU\|_2=o(k/\sqrt m)$. Thus $\limsup_s \eta_*(F_s)\le W_1/V$.
For the $j$th seed in a putative counterexample sequence choose $s$ large
enough for ratio error at most $1/j$, projection fraction at most
$\sqrt{R(f_j)}+1/j$ and minimum kurtosis at least $j$. This gives all
three limits. The choice depends on the seed. There is no uniform finite
dimension or efficiency assertion.

## 6. What this leaves open

The block argument certifies interactions whose peaks can be attained
independently, and the reductions show why a universal inference from the
two diagnostics alone is as hard as the full problem. A sharper question
is whether a positive fraction of the **second-moment** mass lies on
compatible rare events, after ignoring perturbations small in variance
and every coordinate influence. The construction proves no obstruction
for that strengthened criterion.

## 7. A direct second-moment result for compatible events

This addresses part of §6 without imposing a small fourth moment.
Use the same selected nonzero blocks as in §3. Define

$$
A_B(x_B)=\sum_{i\in B}(H_i g_B(x_B))^2,\qquad
Q_B=\mathbb E A_B=\sum_{\varnothing\ne S\subseteq B}a_S^2/|S|.
$$

In particular $H_i g_B=\mathbb E[H_i f\mid x_B]$ for $i\in B$.
Assume that in each selected block an event $E_B$ of probability $p_B$
carries a fraction $\gamma>0$ of this mass, meaning
$\mathbb E[\mathbf1_{E_B}A_B]\ge\gamma Q_B$. Put
$T=\max_{B\in\mathcal G} k_B p_B$. Then

$$
\boxed{M\ \ge\ \frac{\gamma\delta^2}{4\pi^2 b^4 T} V^2.}
$$

This gives the target scaling if $\gamma,\delta$ stay bounded below
and $b^4 T=O(d^2)$. It asks for a fraction of second moments, which
prevents a tiny perturbation from qualifying just by inflating a fourth
moment. The block and interaction hypotheses are substantive.

**Pointwise estimate.** Let $G$ be the multilinear extension of $g_B$.
Under independent signs of means $t x_i$ with $0\le t<1$, the random
variables $(X_i-t x_i)/\sqrt{1-t^2}$ are orthonormal. The inner product
of $g_B(X)$ with the $i$th such variable equals
$\sqrt{1-t^2}\,\partial_iG(tx)$ by conditioning on the other signs.
Bessel's inequality gives
$(1-t^2)\sum_i(\partial_iG(tx))^2\le P_B^2$.
Termwise integration gives $H_i g_B(x)=x_i\int_0^1\partial_iG(tx)\,dt$.
The Euclidean triangle inequality for the integral therefore gives

$$
\sqrt{A_B(x)}\le P_B\int_0^1(1-t^2)^{-1/2}dt=\pi P_B/2.
$$

**Finish.** Cauchy–Schwarz on reciprocal level weights gives
$v_B^2\le L_B Q_B$. Capture gives $\gamma Q_B\le p_B\pi^2 P_B^2/4$.
Use $L_B\le k_B M$, sum the resulting square-root bounds and invoke
$\sum P_B\le4b^2$ from §3. This proves the displayed inequality.

**Example.** In the disjoint indicator family the all-positive event
contributes $p(1-p)^2/(km^2)$ to each $Q_B$. Yet

$$
Q_B=\frac{p^2}{m^2}\sum_{j=1}^k\binom kj/j
\le \frac{4p}{m^2(k+1)}
$$

by $1/j\le2/(j+1)$ and the binomial sum. Thus $\gamma=1/16$ suffices
for every block and $T=kp$. The fourth-moment block estimate of §3
is sharper for this example.

## 8. A finite scale check for the approximation theorem

Take the one-bit seed $f(x)=x$ and $s=256$ in §4. The following are
rational bounds on an implicitly defined example. No enumeration
of its vertices is needed. Here $U$ is an average of independent uniform signs.
The sixth moment is at most $15/m^3$ by counting pairings. Three
applications of Markov's inequality bound the third derivative of
the signed Chebyshev polynomial by $k^6$. Its second derivative
vanishes at zero. Taylor's theorem therefore gives
$\|A-kU\|_2\le k^6/m^{3/2}$ since $\sqrt{15}/6<1$.

Put $u=k^5/\sqrt m$, $l=1-u$, $h=1+u+1/k^2$. The two quantities
$\sqrt{M(Y)}/(k/m)$ and $\sqrt{\operatorname{Var}Y}/(k/\sqrt m)$
both lie in $[l,h]$ by contraction and the triangle inequality,
using $\|\epsilon B\|_2=1/(km)$. The bounds in §§4.3–4.4 give

$$
\frac{(1+1/k)^2 l^2}{h^4}\le R(F_s)\le\frac{(1+1/k)^2 h^2}{l^4},
\quad \eta(F_s)\le\left(2^{-s/2}+\frac{1}{k^2\sqrt m\,l}\right)^2,
\quad \min_i\kappa_i\ge\frac{2^s}{8 k^8 L^4 h^4}.
$$

[certificate.py](certificate.py) evaluates these expressions with exact
fractions. It gives $1<R<1.001$, $\eta<2^{-255}$ and
$\min_i\kappa_i>2^{120}$. This example uses §4's extra weak coordinates
and concerns global symmetry. The subset claim in §5 is a separate
conditional reduction.
