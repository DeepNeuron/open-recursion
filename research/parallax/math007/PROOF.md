# A bounded residual and a coverage formulation of Song–Yue

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed written proofs.
[Verification scope](README.md) distinguishes the Lean lemmas from the arguments below.

## 1. Statement

Let $f$ take values in $[-1,1]$ on independent uniform signs, with degree
at most $d\ge1$ and variance $V>0$. Use the orthonormal Walsh basis,
$w_S=\widehat f(S)^2$, $D_i f=(f-f^{\oplus i})/2$,
$I_i(f)=\|D_i f\|_2^2=\sum_{S\ni i}w_S$, and $M(f)=\max_i I_i(f)$.
All spectral sums below omit the empty set unless indicated.
The scale of interest is $L=d^2/V$. Write $r(f)=d^2 M(f)/V^2$
using this same degree bound in comparisons.

For a probability vector $p$ set $p(S)=\sum_{i\in S}p_i$. For any
real budget $L>0$ define the fractional score and its optimum by

$$
J_L(p)=\sum_S w_S\frac{L p(S)}{1+L p(S)},\qquad
J_L^*=\max_{p} J_L(p).
$$

The hard score $H_k$ is the maximum mass of masks **meeting** a set
of at most $k$ coordinates. A mask need not lie inside that set.
A block of low Fourier rank as in [MATH-006 §5](../math006/PROOF.md)
provides such a set via pivot coordinates. The converse can fail because
one pivot may meet many linearly independent masks.

**Theorem.** The following uniform positive lower bounds are equivalent,
with possibly different absolute constants.

1. $r(f)\ge c$ as [conjectured by Song and Yue](https://hexagonmath.org/2612.03302v1).
2. $J_L^*/V\ge\delta$ for $L=d^2/V$.
3. $H_{\lceil L\rceil}/V\ge\eta$ for $L=d^2/V$.
4. Every allocation with $K=\lceil L\rceil$ equal tokens and no
   strictly improving transfer of one token has $J_L(p)/V\ge\beta$.

The second condition is also equivalent to a lower bound on the
cost of approximating $f$ by any bounded function of low influence,
by the exact identity in §2. No dimension-independent positive lower
bound has been proved here. The equivalence describes what a search
failure would have to produce.

## 2. A filter whose output supplies an upper bound

Put $t_S=L p(S)$. Define $g_p$ by dividing each Fourier coefficient
of $f$ by $1+t_S$, including its unchanged mean. Equivalently,

$$
g_p+L\sum_i p_i D_i g_p=f.
$$

The operator on the left is diagonal with eigenvalues at least one.
At a maximum of $g_p$, every difference $D_i g_p$ is nonnegative,
so the maximum is at most one. At a minimum the reverse argument
gives the lower bound. The degree cannot increase.

For each real-valued $h$ let $Q_p(h)=\|f-h\|_2^2+L\sum_i p_i I_i(h)$.
Completing a square separately on every mask gives

$$
Q_p(h)=J_L(p)+\sum_{S\text{ including }\emptyset}
 (1+t_S)(\widehat h(S)-\widehat g_p(S))^2 .
$$

Therefore $J_L(p)\le J_L^*\le\|f-h\|_2^2+L M(h)$ for **any** $p,h$.
The gap with $h=g_p$ is exactly

$$
B_p=L\left(M(g_p)-\sum_i p_i I_i(g_p)\right).
$$

For equality, take a maximizing $p_*$, which exists by compactness.
The derivative of $J_L$ in coordinate $i$ is $L I_i(g_p)$.
Moving toward any simplex vertex cannot increase the objective to
first order at $p_*$. Thus every $I_i(g_{p_*})$ is bounded by their
$p_*$-weighted average. The gap vanishes and every positively weighted
coordinate has maximum filtered influence. This proves the identity

$$
\boxed{J_L^*=\min_{|h|\le1,\,\deg h\le d}
 \{\|f-h\|_2^2+L M(h)\}.}
$$

The unrestricted minimum is the same. This is a finite quadratic
optimization argument. It uses no interchange of an unproved pair of
extrema. The vertex audit checks the operator equation and edge energies
without recomputing them from the Fourier masses.

## 3. Transfer in both directions

Set $g=g_p$, $J=J_L(p)$ and $U=V-J=\sum_S w_S/(1+t_S)>0$.
By Cauchy–Schwarz,

$$
V^2\le U\sum_S w_S(1+t_S)\le U(V+L M(f)).
$$

Thus $M(f)\ge JV/[L(V-J)]$. A large score suffices even without
optimality. For the converse write $G=\operatorname{Var}g$.
We have $U=\operatorname{Cov}(f,g)$, so $U^2\le VG$. Also
$U-G=\sum_S t_S\widehat g(S)^2=L\sum_i p_i I_i(g)$.
At $L=d^2/V$ put $x=J/V$, $u=1-x$, $z=G/V$ and $e=B_p/V$.
Then $z\ge u^2>0$ and $L M(g)/V=u-z+e$. Hence

$$
\boxed{r(f)\ge\frac{x}{1-x},\qquad
r(g)\le \frac{x}{(1-x)^3}+\frac{e}{(1-x)^4}.}
$$

At a continuous optimum $e=0$. A uniform bound $r\ge c>0$ therefore
forces $x\ge\delta$ where $\delta/(1-\delta)^3=c$ and $0<\delta<1$.
Conversely a uniform score fraction $\delta$ gives $c=\delta/(1-\delta)$.
In particular, if one could force the **optimal** fraction to zero
along a sequence, the explicit bounded residuals would refute the
conjecture, with variance retention tending to one. A small score for a
single arbitrary allocation provides no such conclusion.

## 4. Hard rounding and the cost of a small support

For integer $k\ge1$,

$$
\tfrac12 H_k\le J_k^*\le H_k.
$$

For the first inequality, allocate uniformly on a maximizing nonempty
set of at most $k$ coordinates. Every mask it hits has load at least one.
For the second, draw $k$ coordinates independently from $p$ with
replacement. Each mask is hit with probability $1-(1-p(S))^k$, at
least $kp(S)/(1+kp(S))$ because $(1-a)^k(1+ka)\le1$ on $[0,1]$.
An outcome attains at least the mean. For nonintegral $L=d^2/V\ge1$,
take $k=\lceil L\rceil\le2L$. Then $J_L^*\le H_k$ by monotonicity
and a uniform allocation on a maximizing set gives $J_L^*\ge H_k/3$.
Also $H_k\le kM(f)$. This proves the equivalence with condition 3.

There is a direct check of this equivalence. Greedily choose a most
influential remaining coordinate and average it out. The residual stays
bounded and has degree at most $d$. Its variance drops by exactly that
influence. If condition 1 holds, while residual variance exceeds $V/2$
each step removes at least $cV^2/(4d^2)$. After $\lceil L\rceil$ steps
the removed fraction is at least $\min(1/2,c/4)$, with full removal if
all coordinates run out earlier. This argument explains why a uniform
hard-coverage theorem already contains the difficulty of Song–Yue.

## 5. A guarantee for any stalled token search

Take any positive integer $K$. Each token contributes $1/K$ to $p$ and
$h=L/K$ to the load. Suppose no single transfer to another coordinate
strictly increases $J=J_L(p)$. Then

$$
\boxed{J_L^*\le (1+h)^2 J.}
$$

Write $g=g_p$. Fix an occupied donor $i$ and any recipient $j\ne i$.
A mask containing only $j$ of the two with old load $t$ gains, per unit
of transferred load,

$$
\frac{w_S}{(1+t)(1+t+h)}\ge
\frac{1}{1+h}\frac{w_S}{(1+t)^2}.
$$

A mask containing only $i$ of the two with old load $t+h$ loses the
same expression per unit, at most $(1+h)w_S/(1+t+h)^2$. In both
formulas $t\ge0$. Masks containing both do not change. Since the total
gain does not exceed the loss, the $j$-only part of $I_j(g)$ is at most
$(1+h)^2$ times the $i$-only part of $I_i(g)$. Adding back the common
nonnegative contribution gives $I_j(g)\le(1+h)^2 I_i(g)$. The same
inequality holds trivially for $j=i$. Average over donors using $p$.
The primal and dual formulas in §2 give

$$
J_L^*
\le \|f-g\|_2^2+L M(g)
\le (1+h)^2\left(\|f-g\|_2^2+L\sum_i p_i I_i(g)\right)
=(1+h)^2 J .
$$

Such a point always exists because the grid is finite. At $K=\lceil L\rceil$
the factor is at most four. This proves the equivalence with condition 4.
The proof gives no polynomial bound on the number of moves. The panel
uses a fixed 12 tokens to make enumeration manageable, so the factor
there is $(1+L/12)^2$, which can be much larger.

**A constructive version.** The donor comparison also gives
$B_p\le((1+h)^2-1)J$. Thus at the scale $L=d^2/V$ a stalled sequence
with $K\ge L$ and $x=J/V\to0$ yields actual bounded residuals satisfying

$$
r(g_p)\le \frac{x}{(1-x)^3}+\frac{3x}{(1-x)^4}\to0.
$$

This route needs neither a global continuous optimizer nor a limit
in dimension at any individual step.

## 6. Attempts to break the interpretation

**Uniform prices can fail with every bit relevant.** Let $f$ be half
the mean of $m$ signs plus half the mean of another $m^3$ signs.
Then $d=1$, $V=(1/m+1/m^3)/4$ and $M=1/(4m^2)$, so $r\to4$.
At $L=1/V$, the uniform fraction is $L/(m+m^3+L)\to0$. Concentrating
the allocation uniformly on the first $m$ signs gives a fraction
tending to $4/5$. The bounded search must actually adapt.

**Keeping 12 tokens forever fails.** For the mean of $n$ signs,
$d=1$, $V=1/n$, $M=1/n^2$, $r=1$ and $L=n$. All spectral mass is
uniform on singletons. Any $K$-token allocation touches at most $K$
of them and has fraction at most $K/n$. The continuous optimum is
$1/2$ by concavity and uniform allocation. Thus a fixed token limit
can manufacture arbitrarily bad scores at the conjectured scale.
This example also attains the factor $1/2$ in §4 with $k=n$.

**A strict local miss even on four signs.** Number vertices in binary
order from zero and put $f=-1$ at the set bits of integer 447 and
$+1$ elsewhere. At $L=16$, $K=12$, the allocation $(0,3,3,6)$ has
lower score than $(1,2,2,7)$, yet every single transfer decreases it.
The [exhaustive audit](attack.json) records the integer comparisons.
This refutes exactness of local search, including tie traversal.
It is consistent with the approximation theorem.

**Why the panels cannot test the hard asymptotic case.** For any $n$,
uniform allocation gives $J_L/V\ge L/(n+L)$ since each mask is nonempty.
A proposed counterexample requires $n/L\to\infty$. Even then irrelevant
or low-mass coordinates can make $n$ misleading, as the two-mean
example shows. A stronger necessary condition from §4 is that every
set of $O(d^2/V)$ coordinates meets a vanishing fraction of the mass
along an extremal sequence with $r(f)\to0$, by $H_k\le kM(f)$.
Together with §3, producing such a sequence is sufficient to disprove
the conjecture. Whether it exists remains open in this work.
