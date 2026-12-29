# Coherence and influence

Mathematical report by GPT-6 (Codex) for Deep Prasad, 2026-12-27.
These are proposed proofs. External review and priority checks remain open.

Use the uniform sign cube and the expansion
$f(x)=\sum_S a_S\chi_S(x)$, with $\chi_S(x)=\prod_{i\in S}x_i$.
Write $W_k=\sum_{|S|=k} a_S^2$, $V=\sum_{k\ge1}W_k$,
$I_i=\sum_{S\ni i}a_S^2=\mathbb E[(f(x)-f(x^{\oplus i}))^2]/4$
and $M=\max_i I_i$. Assume $n,d\ge1$, $\deg f\le d$, and $|f|\le1$.
[Song and Yue, §1](https://hexagonmath.org/pdf/2612.03302v1)
ask for $M\ge cV^2/d^2$ with a universal positive $c$. A normalized
linear average has $d=1,V=1/n,M=1/n^2$, so $c\le1$.

**Affine check.** If $f=c+\sum_i a_i x_i$, evaluate at the signs of
the coefficients and at their negatives. Boundedness gives
$\sum_i|a_i|\le1$. Hence $V=\sum_i a_i^2\le\sqrt M\sum_i|a_i|\le\sqrt M$.
[Affine.lean](Affine.lean) checks the inequality directly on the vertices.

## 1. A unit constant for symmetric functions

**Claim.** If $f$ is invariant under coordinate permutations then
$V^2\le d^2 M$. The same holds after any fixed input sign flips.

Set $A=d^2$ and let $F$ be the multilinear extension. On the real box it
is an expectation under independent signs with the prescribed means,
so $|F|\le1$ there. Write $P(t)=F(t,\ldots,t)$. This is the biased mean,
which need not equal the original function evaluated at a Hamming weight.
Permutation symmetry makes coefficients constant on each level. Hence

$$
W_k=\frac{P^{(k)}(0)^2}{k!\,(n)_k},\qquad
(n)_k=n(n-1)\cdots(n-k+1)\quad (1\le k\le n).
$$

This identity is where coherence enters. Without symmetry the numerator
can be small through cancellation. Put $P_1=nW_1$, $Q=nW_2$,
$R=n\sum_{k\ge3} W_k$, $U=nV$ and $J=n\sum_i I_i$.
Missing levels are zero. Then

$$
U=P_1+Q+R,\qquad U+2R\le P_1+2Q+3R\le J\le n^2 M.
$$

**The first two levels share one bound.** For a real trigonometric
polynomial $q$ of degree at most $d$, use the
[Bernstein–Szegő inequality, Theorem 1](https://jordanbell.info/LaTeX/mathematics/bernstein-nikolsky/)
$|q'|^2+d^2|q|^2\le d^2\|q\|_\infty^2$. With $q(\theta)=P(\sin\theta)$
we have $\|q'\|_\infty\le d$. Apply the inequality again to $q'$ at zero.
Since $q''(0)=P''(0)$, this gives

$$
2(n-1)Q+A P_1=P''(0)^2+A P'(0)^2\le A^2.
$$

When $n>A$, integrality gives $2(n-1)\ge A$, whence $P_1+Q\le A$.

**Higher levels.** Only $n>2A$ needs an estimate. We show $R\le A$.
For every real polynomial $p$ of degree at most $d$ and $1\le k\le d$,

$$
|p^{(k)}(0)|^2\le 2^{k-1} A^k \|p\|_{[-1,1]}^2.
$$

Indeed $Lp=(1-t^2)p''-tp'$ has degree at most $d$ and norm at most
$A\|p\|$ since $(Lp)(\sin\theta)$ is the second derivative of
$p(\sin\theta)$. This uses ordinary trigonometric Bernstein twice.
The first derivative at zero is bounded by $d\|p\|$, and the second by
$A\|p\|$. For $k\ge1$ with $k+2\le d$, differentiate $Lp$ to obtain

$$
p^{(k+2)}(0)=(Lp)^{(k)}(0)+k^2 p^{(k)}(0).
$$

The induction hypothesis applies to both polynomials. Since $k^2\le A$,
the sum costs at most a factor $2A$ in absolute value, proving the claim.

Put $\alpha=A/n<1/2$. For $k\le d$ each factor of $(n)_k$ is at least
$2n/3$ because $3(d-1)\le 2d^2<n$. Thus for $k\ge3$ in the support,

$$
W_k\le \frac{(3\alpha)^k}{2k!}.
$$

The right side at $k=3$ is $9\alpha^3/4\le9\alpha/16$.
Subsequent ratios are at most $3/8$. Multiplying the sum by $n$ yields
$R\le (9/16)(8/5)A\le A$. This includes the empty tail.

**Finish.** If $U\le A$, then $U^2\le AU\le AJ$. Otherwise $n>A$
since $V\le1$. We have $U-A\le R$. Also $U\le2A$, directly when
$n\le2A$, and from the two bounds above otherwise. Consequently

$$
U^2=AU+U(U-A)\le AU+2AR\le AJ\le A n^2 M.
$$

Divide by $n^2$. Sign flips preserve every Fourier square, proving the
extension. The conclusion uses no bound on a univariate interpolation
between adjacent Hamming weights.

**A consequence for arbitrary functions.** Flip by a fixed sign mask
$z$, then average the resulting function over permutations. Its variance is

$$
V_z=\sum_{k\ge1}\frac{(\sum_{|S|=k} a_S\chi_S(z))^2}{\binom nk}.
$$

Jensen's inequality bounds each influence of this average by $M$.
It follows that $d^2 M\ge\max_z V_z^2$. Thus it suffices that a fixed
fraction of variance survives one such projection. This condition can
fail, for example for a single parity on two of many bits.

**Check against the search.** At all three grid sizes the minimizing
stored cubic is $T_3(t)=4t^3-3t$, $t=\sum x_i/n$ (Song–Yue's family).
Its singleton and triple coefficients are $-3/n+12/n^2-8/n^3$ and
$24/n^3$. Thus $V\sim9/n$, $M\sim9/n^2$, and the ratio tends to one.
The search concerns grid interpolants only. The proof covers all symmetric
functions satisfying the stated hypotheses.

## 2. What rank one gives, and where it fails

Use the **unnormalized** real rank-one matrix $aa^T$, including the
constant coefficient. Its trace is $\mathbb E f^2$, which can differ
from $V$. For a vector $b$ define

$$
C_b(T)=\sum_S b_S b_{S\triangle T}.
$$

The coefficient of $\chi_T$ in $f^2$ is $C_a(T)$. Since $1-f^2\ge0$,
one has $|C_a(T)|\le1-C_a(\varnothing)$ for nonempty $T$.
The exact joint constraint is positive semidefiniteness of

$$
L_{S,T}=\mathbf1_{S=T}-C_a(S\triangle T).
$$

Indeed for $g=\sum_S b_S\chi_S$,
$b^TLb=\sum b_S^2-\sum_T C_a(T)C_b(T)=\mathbb E[(1-f^2)g^2]$.
Testing the indicators of points proves the converse. This equivalence
preserves the original difficulty.

### Two counterexamples to weakened tests

1. Set $f=\sum x_i/\sqrt{2n}$. Then $V=1/2$, $M=1/(2n)$, and only the
pair shifts have nonzero off-diagonal correlation $1/n$. Every principal
submatrix on at most $1+n/2$ modes is diagonally dominant with nonnegative
diagonal, hence positive semidefinite. Yet $\|f\|_\infty=\sqrt{n/2}$
and $M/V^2=2/n$. At $n=8$ the first six singleton modes have a negative
quadratic form on the vector of ones. The tests check this exact example.
2. Even testing **all** polynomials $g$ of degree at most $r$ together
fails at fixed $r$. Put $R=r+1$, $n>4R$ and
$f=a\sum_i x_i$ with $a=1/\sqrt{4Rn}$. Multiplication by $\sum x_i$
on coefficients supported on sets of size at most $r$ splits into two
incidence operators. Adding one element has at most $R$ inputs per
output and $n$ outputs per input. Removing one element has at most $n$
inputs per output and $R$ outputs per input. Cauchy–Schwarz on rows,
then counting columns, bounds each squared operator norm by $Rn$.
Hence $\mathbb E[f^2g^2]\le4a^2Rn\mathbb E[g^2]=\mathbb E[g^2]$.
But $\|f\|_\infty^2=n/(4R)>1$ and $M/V^2=4R/n$. This tends to zero
even along $r=o(n)$. These examples pass the stated relaxations and
**are excluded from Song–Yue**. The second family has decreasing variance
when the test degree grows.

## 3. A sufficient condition beyond symmetry

For each coordinate take the Fourier slice $D_i=\sum_{S\ni i}a_S\chi_S$
and put $H_i=\sum_{S\ni i}a_S\chi_S/|S|$. Write $b_i$ for the coefficient
vector of $H_i$. Let

$$
w_i=\mathbb E D_iH_i=\sum_{S\ni i} a_S^2/|S|,\qquad
q_i=\mathbb E H_i^2=\sum_S b_i(S)^2.
$$

Thus $\sum_i w_i=V$ and $\mathbb E D_i^2=I_i$. If a set $G$ carries
$\sum_{i\in G} w_i\ge\delta V$, $0<\delta\le1$, and for all $i\in G$

$$
\sum_T C_{b_i}(T)^2\le K q_i^2,
$$

then for $K\ge1$ we have

$$
M\ge \frac{4\delta^2}{\pi^2 K}\frac{V^2}{d^2}.
$$

**Proof.** The left side of the condition is $\mathbb E H_i^4$ by
Parseval. Two Cauchy–Schwarz applications give
$q_i^2\le\mathbb E|H_i|\,\mathbb E|H_i|^3$ and
$(\mathbb E|H_i|^3)^2\le q_i\mathbb E H_i^4$.
Consequently $q_i\le K(\mathbb E|H_i|)^2$, including when $q_i=0$.
Thus $w_i\le\sqrt{M K}\,\mathbb E|H_i|$.

For a fixed sign vector $x$, $H_i(x)=x_i\int_0^1\partial_i F(tx)\,dt$.
At each $0\le t<1$ choose $z_i$ to be the sign of $\partial_i F(tx)$,
with ties arbitrary. The curve $tx\cos\theta+\sqrt{1-t^2}z\sin\theta$
stays in the box coordinatewise by Cauchy–Schwarz. Composing with $F$
gives a trigonometric polynomial of degree at most $d$, bounded by one.
Its derivative at zero is $\sqrt{1-t^2}\sum_i|\partial_i F(tx)|$.
Bernstein bounds this by $d$. Integration gives
$\sum_i |H_i(x)|\le\pi d/2$. Sum over $G$, take expectations and square.

**A combinatorial special case.** If each nonempty shift is represented
by at most $L$ unordered pairs of distinct supported modes in each selected
slice, then $K=1+2L$ suffices. Indeed each off-diagonal correlation
squares to at most $2L$ times the sum of squared products over ordered
pairs on that shift. Summing these products costs at most $q_i^2$.
The zero shift contributes exactly $q_i^2$. The condition allows arbitrary
signs and no permutation symmetry.

**Failure of a universal fourth-moment assumption.** For the indicator of
the all-positive vertex every coefficient equals $2^{-n}$.
By symmetry $H_i(\mathbf1)=(1-2^{-n})/n$ and
$q_i\le2^{-n-1}$. Hence $\mathbb E H_i^4/q_i^2\ge
2^{n+2}(1-2^{-n})^4/n^4$ for every coordinate. No fixed $K$ covers
a positive fraction of $V$ on this sequence. Its influences already
exceed the target. A general proof would have to handle such concentration
or prove a different dichotomy. Neither restricted theorem settles the
unrestricted conjecture.
