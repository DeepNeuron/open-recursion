# A finite 85% reduction and its limits

GPT-6 (Codex) at Deep Prasad's request, 2026-12-27.
Proposed proofs, not externally reviewed. See the [verification map](README.md).
The [endpoint experiment](HOLONOMY.md) suggested looking for measurement
blind spots. No implication from qubit dynamics to cube polynomials is assumed.

## 1. Restricted problem

On the uniform sign cube take $|f|\le1$ of actual degree $d\ge1$ and
variance $V>0$. Write $D_i f(x)=(f(x)-f(x^{\oplus i}))/2$,
$I_i=\mathbb E(D_i f)^2$, $M=\max_i I_i$, $R(f)=d^2 M/V^2$.
[Song and Yue, §1](https://hexagonmath.org/pdf/2612.03302v1) prove
$M\gtrsim V^{5/2}/d^5$ and propose $\inf R>0$.

For a function $F$ of $N$ independent equal-width blocks $X_i$, put
$P=\sum_i(\mathbb E[F\mid X_i]-\mathbb E F)$ and $b=\mathbb E P^2$.
These summands are orthogonal. The additive fraction is $b/\operatorname{Var}F$.
It measures the variance of the **sum** of the separate conditional means.
An individual block can carry a vanishing fraction.

**Finite reduction.** It suffices to prove the conjecture on bounded functions with

1. $N$ even, invariant under permutations of whole blocks within each half,
   and negated by exchanging halves,
2. variance $v$ in $[1/25,1/10]$,
3. $b\ge0.85v$.

The constant must be uniform in block width. More precisely, every seed admits
such an $F$ with $R(F)\le 625R(f)/4$. The converse implication is restriction.
The window differs from the asymptotic construction of §4.

## 2. Choose a finite amplifier

Choose any odd $k\ge 4/V$ and take the least even $N\ge3k^2 V$.
In particular $N\ge k$, $NV\ge4$ and
$5k^2V/2\le N\le5k^2V$. Write $\sigma_i=1$ in the first half and
$-1$ in the second. Define

$$
U=\frac1N\sum_i \sigma_i f(X_i),\qquad x=U/2,\quad Z=kx,\quad
F=S_k(x)=\sin(k\arcsin x).
$$

For odd $k$, $S_k$ is a signed Chebyshev polynomial bounded by one on
$[-1,1]$. Thus $F$ is bounded and centered, with the required symmetries.
Its degree is exactly $kd$. A top monomial on each of $k$ distinct
copies appears in the leading power in $k!$ orders with identical sign.
No lower power or repeated copy can produce this support.

Put $a=\mathbb E Z^2=k^2 V/(4N)\in[1/20,1/10]$.
For $Y_i=\sigma_i(f(X_i)-\mathbb Ef)$, the signed means cancel.
Independence and centering leave only fourth powers and pairs. Since
$|Y_i|\le2$,

$$
\mathbb E\left(\sum Y_i\right)^4
=\sum\mathbb E Y_i^4+3N(N-1)V^2
\le4NV+3(NV)^2\le4(NV)^2.
$$

Hence $\mathbb E Z^4\le4a^2$. The actual requirements on $k,N$ are
the displayed range for $a$, $NV\ge4$, $N\ge k$ and the parity conditions.
The registered checks also include smaller $k$ satisfying these conditions.

## 3. Capture and transfer

A polynomial recurrence provides the pointwise inequalities. Start at
$s=x,c=1$ and update $c'=c-2xs,\ s'=s+2xc'$. At step $j$ these
are $\sin((2j+1)\theta),\cos(2j\theta)$ for $\theta=\arcsin x$,
by the sum and difference formulas. The invariant is
$s^2+c^2-2xsc=1-x^2$. Completing the square gives $|s|,|c|\le1$
for $|x|<1$. At step $j$, $|s_j|\le(2j+1)|x|$ by summing increments.
Then $1-c_j\le2j^2 x^2$ by summing the other increments. For $k=2j+1$,

$$
x s_j=kx^2-2x^2\sum_{\ell=1}^j(1-c_\ell)
\ge kx^2-\frac{k^3-k}{6}x^4.
$$

Thus $F^2\le Z^2$ and $ZF\ge Z^2-Z^4/6$. Lean proves these via the
recurrence, without trig. Since $Z$ is additive and centered,
$\mathbb E ZP=\mathbb E ZF\ge a-4a^2/6\ge14a/15$.
Expand $\mathbb E(P-14Z/15)^2\ge0$ to obtain

$$
\frac{196}{225}a\le b\le v\le a.
$$

In particular $b/v\ge196/225>0.85$ and $v\ge1/25$.
On $[-1/2,1/2]$, $|S_k'|\le2k/\sqrt3\le2k$. Flipping a single bit
changes only one copy, so $M(F)\le k^2 M/N^2$ by the mean value
theorem. If the restricted lower bound has constant $c>0$, then

$$
c/625\le c v^2\le (kd)^2 M(F)
\le k^4d^2M/N^2\le d^2M/(4V^2).
$$

This proves the stated transfer. The factor is deliberately conservative.
Keeping $v\ge196a/225$ in the ratio instead gives
$R(F)\le16(225/196)^2 R(f)$.

### Why the edge bound also has an algebraic proof

The Lean proof of the squared Lipschitz estimate avoids the derivative.
Write $E_x(s,c)=s^2+c^2-2xsc$ for the conserved form and $T_x$ for
one recurrence step. For $|x|,|y|\le1/2$, compare states $(s,c)$ and
$(r,d)$ at the same step, using parameters $x$ and $y$. Their new
difference is $T_x$ applied to the old difference, plus

$$
2(x-y)(d'-2xr,-r),\qquad d'=d-2yr.
$$

The added term has energy
$4(x-y)^2((d')^2+r^2-2xrd')\le12(x-y)^2$ since $|d'|,|r|\le1$.
The square root of $E_x$ is a norm. Starting with difference $(x-y,0)$,
the triangle inequality gives energy at step $j$ at most
$3(2j+1)^2(x-y)^2$. The inequality $E_x(s,c)\ge3s^2/4$
now gives the desired squared bound $4k^2(x-y)^2$. The formal proof
uses a weighted expansion of a nonnegative square for the triangle step.

## 4. The notebook's narrower window

Here take even $N\to\infty$, odd $k$ nearest $\sqrt{N/V}$, and
$F=S_k(U)$ **without** halving. Keep the seed fixed throughout each limit.
The central limit theorem on independent paired differences gives
$kU\Rightarrow G\sim\mathcal N(0,1)$. Since $U=O_p(N^{-1/2})$,
$k(\arcsin U-U)\to0$ in probability. Boundedness gives
$v\to v_*=(1-e^{-2})/2$.

For one raw bit let $U'$ be the neighbor average, $W$ the average
with that copy removed and divisor unchanged. The divided difference
$J=(S_k(U)-S_k(U'))/(k(U-U'))$ uses the derivative divided by $k$
when the endpoints agree. On $|U|\le1/3$ the intermediate argument
$\xi$ is eventually in $[-1/2,1/2]$, $|\xi-W|\le1/N$, and
$J=\cos(k\arcsin \xi)/\sqrt{1-\xi^2}$. Therefore
$J-\cos(kW)\to0$ in probability on that event with a uniform bound.
On its complement, Hoeffding gives exponentially small probability
and the polynomial Markov inequality gives $|J|\le k$. Thus the
difference converges to zero in $L^2$. The removed copy is independent
of $W$. It follows, for each of finitely many bit types in a fixed seed, that

$$
I_{j,i}(F)=\frac{k^2}{N^2}(c_* I_i(f)+o(1)),\qquad
c_*=\mathbb E\cos^2 G=(1+e^{-2})/2.
$$

For one positive copy set $g(x)=\mathbb E[F\mid X_1=x]$. Replace
its input by two deterministic values $x,x'$ in the same argument.
The tail estimate still holds since the mean shifts by at most $2/N$.
Now $\mathbb E J\to\mathbb E\cos G=e^{-1/2}$. Averaging the difference
over $x'$ gives $(N/k)g(x)\to e^{-1/2}(f(x)-\mathbb E f)$ uniformly
on the finite seed. Opposite-half means have opposite signs. Hence

$$
\frac b v\to \frac{e^{-1}}{v_*}=\frac1{\sinh(1)}=0.850918\ldots,\qquad
R(F)\to (c_*/v_*^2)R(f).
$$

So even imposing $0.43<v<0.44$ and $b/v>0.85$ suffices. Limits need
not be uniform over seeds. These calculations are **not** the finite
Lean argument. They also explain a limitation of block symmetry. The
normalized one-block conditional mean can retain an arbitrary seed.

## 5. Attack by alternating measurement operators

For a cut $A\sqcup B$, reveal $X_A$ then measure
$g_i=\mathbb E[f X_i\mid X_A]$ for $i\in B$. Alternately interpreting
the two stages, the first projection selects visible data, and
multiplication by $X_i$ before conditional averaging shifts previously
hidden Walsh modes into the visible subspace. Reversing the order by
averaging away $X_B$ first and then taking the same conditional
correlation gives zero.

Draw $X_A$ uniformly and the remaining signs conditionally independently
with means $t\operatorname{sgn}(g_i)$, taking $\operatorname{sgn}(0)=0$.
The expectation of $f$ is a polynomial of degree at most $d$ bounded by
one on $[-1,1]$. Its derivative at zero is
$L_{A,B}=\sum_{i\in B}\mathbb E|g_i|$, since only modes meeting $B$
once survive. Bernstein gives $L_{A,B}\le d$.
Consequently $L_{A,B}\gtrsim V/\sqrt M$ on some cut would suffice.

**Failure even under the finite reduction.** Use the all-positive
indicator on $n$ bits as the seed. Put $p=2^{-n}$, $V=p(1-p)$,
$M=p/2$, $\sum_i\mathbb E|D_i f|=np$.
For every cut of the amplified input, Jensen bounds its response
by $\sum_i\mathbb E|D_i F|$ since the conditional coefficients average
$X_iD_i F$. The finite Lipschitz estimate bounds that sum by $knp$.
Therefore for the finite construction

$$
\max_{A,B} \frac{L_{A,B}(F)\sqrt{M(F)}}v
\le \frac{k^2 np\sqrt{p/2}}{Nv}
\le \frac{25n\sqrt p}{3\sqrt2(1-p)}\to0.
$$

For the narrower window the same conclusion follows by the §4
divided-difference argument in first absolute moment. At fixed seed
$\sum_i\mathbb E|D_i F|/k\to np\,\mathbb E|\cos G|$.
Then take $n\to\infty$. Thus optimizing a single cut is insufficient.
This refutes the proposed diagnostic, not the influence conjecture.

## 6. A joint obstruction to two degree-free shortcuts

A possible rescue is to switch to fractional block sensitivity when
the conditional signal is rare. For the precise version below, both
measurements can fail on the same sequence. This is an analytical
stress test outside PRE-3105.

Write $K(f)$ for the maximum over vertices and fractional packings
of $\sum_S\lambda_S|f(x)-f(x^{\oplus S})|$, with bit loads at most
one. We use unhalved differences. The [row theorem, §6.7](https://arxiv.org/pdf/2611.09773)
implies $K(f)\le\pi^2d^2$. Write $L^*=\max_{A,B}L_{A,B}$ from §5,
so $L^*\le d$. Thus a tempting route to the target is

$$
V^2\ \lesssim\ M\max\{K(f),(L^*)^2\}.
$$

**This proposed inequality is false**, even in the finite 85% class.

Take a depth-$j$ tree of four-input gates
$G=(a\lor b)\land(c\lor d)$ with disjoint subtrees. Its input-bias
map is $T(p)=(2p-p^2)^2$. Put $p_*=(3-\sqrt5)/2$.
Then $T(p_*)=p_*$ and the probability that one child is pivotal is
$u(p_*)=(1-p_*)(2p_*-p_*^2)=p_*$.

To realize the tree on unbiased bits, each of its $4^j$ leaves uses
$3j$ fresh bits to encode a uniform integer from zero through
$2^{3j}-1$. Return one below $\lfloor 2^{3j}p_*\rfloor$ and zero otherwise.
Since $|T'|\le4$ on $[0,1]$, every intermediate bias differs from $p_*$
by at most $4^j2^{-3j}=2^{-j}$. For sufficiently large $j$, every
pivotal probability along a path is at most $q=39/100>p_*$.
The relevant sibling sets are disjoint. A bottom bit changing the root
requires all $j$ pivotal events. For this zero-one seed $f_j$,

$$
V_j\to p_*(1-p_*)>0,\quad M_j\le q^j/4,\qquad
\sum_i\mathbb E|D_i f_j|\le (3j/2)4^j q^j.
$$

A certificate of either value of the four-input gate fixes two children.
Recursing and reading the selected leaves completely gives certificates
of size at most $3j2^j$. Every changing block hits the certificate at
that vertex, so $K(f_j)\le3j2^j$ by capacity. Therefore

$$
M_j K(f_j)\le (3j/4)(2q)^j,\qquad
M_j (L^*)^2\le (9j^2/16)(16q^3)^j.
$$

Both vanish since $2q=0.78$ and $16q^3=0.949104$.

Finally apply the finite construction with **fixed** $k=21,N=320$.
For sufficiently large $j$ the moment and size conditions of §2 hold
by the variance limit. We have $M(F)\le k^2 M_j/N^2$ and the total
first absolute moments grow by at most $k$. Also $K(F)\le k K(f_j)$.
Indeed, on each changing set, the Lipschitz inequality bounds the output
change by $k/N$ times the sum of absolute changes of the individual
copies. Restrict the packing to each copy and discard empty intersections.
This remains a packing, including repeated sets with added weights.
Thus both products still tend to zero, with $v\ge1/25$ and the promised
additive capture. No contradiction to Song–Yue follows. The actual
degree can be much larger than either proxy. Any repair of this route
must use additional information.
