# Can a singular limit hide all influential coordinates?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Verification scope](README.md#verification).

## 1. Three scales and a counterexample to the weak claim

On independent uniform signs let $|f|\le1$ have actual degree $d\ge1$,
Walsh weights $w_S=\widehat f(S)^2$, variance $V=\sum_{S\ne\varnothing}w_S>0$,
influences $I_i=\sum_{S\ni i} w_S$, $M=\max_i I_i$ and
$R=d^2 M/V^2$. Use the vertex derivative $g_i=\partial_i F$ of the
multilinear extension $F$, so $I_i=\mathbb E g_i^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) conjecture a
uniform positive lower bound on $R$.

[MATH-015](../math015/PROOF.md) and [MATH-016](../math016/PROOF.md)
give necessary properties of a sequence with $R\to0$. Its normalized
noise stability must jump in the limit, and its derivative energy
must concentrate on rare inputs in each shell retaining a fixed
fraction of energy. The second conclusion gives **no exponential
rate in degree** and allows leakage. Exact sparsity is stronger.

Take $m$ disjoint copies of a product of $d$ pair averages,

$$
f_{d,m}=\frac1m\sum_{b=1}^m\prod_{\ell=1}^d
\frac{x_{b,\ell}+y_{b,\ell}}2 .
$$

Each copy has mean zero, is bounded by one and has squared norm
$2^{-d}$. Every Walsh term has size $d$, so normalized noise stability
is $q^d$ at bit correlation $q$. A vertex derivative has absolute
value $1/(2m)$ on exactly a $2^{1-d}$ fraction of the inputs and
vanishes elsewhere. At every positive radius the same support persists
by homogeneity. Thus

$$
V=2^{-d}/m,\quad M=2^{-d-1}/m^2,\quad M/V=1/(2m),\quad R=d^2 2^{d-1}.
$$

Let both $m$ and $d$ grow. The limiting curve jumps at one, all
derivative supports shrink exponentially, and even $M/V\to0$.
The variance decays too. This refutes the weak incompatibility,
while the Song–Yue ratio diverges. It says nothing about constant
variance under these three requirements.

## 2. A gap in the support of real cube polynomials

**Lemma.** Let $g$ be a nonzero real polynomial on the sign cube,
in multilinear form of degree $r$. Set
$\rho=2^r\Pr(g\ne0)$. Then $\rho\ge1$. If $\rho<5/4$ then
$\rho=1$ and $g$ depends on at most $2r$ coordinates. The strict
cutoff is sharp. The sum of four signs has degree one and is nonzero
on 10 of 16 inputs, with four relevant variables.

Here is a self-contained argument. The case of constants is immediate.
For the elementary lower bound, choose a degree-$r$ mask $A$ with
coefficient $c\ne0$. On fixing the other signs $y$, at least one
assignment $x$ to $A$ gives a nonzero value because its top coefficient
remains $c$. In particular any nonzero polynomial of degree at most
$k$ is supported on at least a $2^{-k}$ fraction.

For each $y$ use the signed weights
$\mu_y(x)=2^{-r}g(x,y)\chi_A(x)/c$. Their sum is one. Denote the
support size by $N_y$. Then $\mathbb E_y N_y=\rho$ and the moments

$$
m_B(y)=\sum_x\mu_y(x)\chi_B(x),\qquad B\subseteq A,
$$

have degree at most $|B|$ in $y$. Indeed they use exactly terms of
$g$ with intersection $A\setminus B$ on $A$.

If $\rho<5/4$, fewer than one quarter of the fibers have $N_y>1$.
On every singleton fiber the weights form a unit point mass.
Thus each affine first moment $\ell_i=m_{\{i\}}$ takes values in
$\{-1,1\}$ on more than three quarters of the outside assignments.
The degree-two support bound applied to $\ell_i^2-1$ forces this
polynomial to vanish on the entire cube. An affine sign-valued form
is a constant sign or a signed coordinate, by comparing the quadratic
and linear coefficients in its square.

Compare $\mu_y$ to the unit mass at $\ell(y)$. If they differ anywhere,
take the smallest order $k$ of a moment that differs as a function,
and let $B$ exhibit it. Necessarily $k\ge2$. The discrepancy
$m_B-\prod_{i\in B}\ell_i$ has degree at most $k$, so it is nonzero
on a fraction at least $1/Q$ for $Q=2^k$. On each such fiber, project
the signed difference to the $B$ coordinates. All lower moments
vanish. Walsh inversion on these $k$ signs gives a nonzero multiple
of the full parity at every pattern. Thus $N_y+1\ge Q$. Consequently

$$
\rho\ge 1+(Q-2)/Q\ge3/2,
$$

a contradiction. All fibers are unit masses at $\ell(y)$.
Recovering $g$ uses just $A$ and at most $r$ outside coordinates.
This proof allows negative coefficients and signed fiber weights.

**Wider range, weaker conclusion.** If $\rho<3/2$, at most $9r$
coordinates are relevant. This extension is outside PRE-3117. Each
first moment takes values in $\{-1,1\}$ on more than half the cube.
If nine of its slopes were nonzero, fix all other coordinates and
flip signs to make those nine slopes positive. Each prescribed value
then defines an antichain of subsets of nine elements. Each antichain
has at most 126 members, since a random maximal chain meets it at most
once and hits each particular subset with probability at least $1/126$.
Two such levels cover at most 252 of 512 assignments. So at most
eight outside coordinates occur per first moment.

If a further outside variable were relevant, take a moment of least
order $k\ge2$ depending on it. Couple the two fibers at opposite
values of this variable with all other outside signs fixed. Their
order-$k$ moment difference has degree at most $k-1$, so differs from
zero on at least $2/Q$ of these pairs. As above, the sum of the two
support sizes there is at least $Q$. Elsewhere it is at least two.
This gives $\rho\ge1+(Q/2-1)2/Q\ge3/2$, again impossible.
At $\rho=2$, a product of $r-1$ one-sign indicators times a sum of
arbitrarily many odd-in-number fresh signs has degree $r$ and
unbounded relevance. We make no optimality claim for $3/2$.

For related results on minimum support and spectral constraints see
[Valyuzhenich (2024)](https://doi.org/10.1016/j.disc.2023.113816).
No priority claim is made.

## 3. Incompatibility near the minimum

Let $G$ consist of nonzero derivative rows of $f$ with vertex support
strictly below $(5/4)2^{1-d}$. By §2 each has degree $d-1$,
support $p=2^{1-d}$ and at most $\Delta=2(d-1)$ relevant inputs.
The same argument allows the wider threshold $(3/2)2^{1-d}$,
with $p=(3/2)2^{1-d}$ as an upper bound and $\Delta=9(d-1)$.
For $d=1$ the derivatives are constants.

Keep only coordinates in $G$ by averaging out the rest. Write
$u=\mathbb E[f\mid X_G]$ and $\delta=\operatorname{Var}(u)/V$.
This retains precisely the masks **entirely contained** in $G$.
For $i\in G$, put $h_i=\partial_i u$ and $P_i=\|h_i\|_\infty$.
As $h_i$ is the conditional expectation of $g_i$,

$$
I_i(u)=\mathbb E g_i h_i\le P_i\mathbb E |g_i|\le P_i\sqrt{pM}.
$$

Small support is needed only before projection. Averaging might
spread the response over additional inputs.

Join two retained coordinates when they share a nonzero mask of
$u$. Its maximum graph degree is at most $\Delta$. Greedily color
the square of this graph with at most $1+\Delta^2$ colors, since
each vertex has at most $\Delta+\Delta(\Delta-1)$ others within
distance two. In one color class the closed neighborhoods are
pairwise disjoint. Each $h_i$ can therefore be maximized in absolute
value simultaneously by fixing coordinates outside the class.
No mask contains two class members. The remaining function is affine
in the class signs and has range of length $2\sum P_i$ over the class.
Boundedness gives $\sum P_i\le1$ per class.

Summing and using $\operatorname{Var}(u)\le\sum_i I_i(u)$ yields

$$
\boxed{\delta V\le(1+\Delta^2)\sqrt{pM},\qquad
R\ge\frac{d^2\delta^2}{(1+\Delta^2)^2 p}.}
$$

In particular the first threshold gives
$R\ge\delta^2 2^{d-1}/(16d^2)$. A fixed positive retained fraction
forces a diverging ratio with degree. Equivalently a hypothetical
refuting sequence must have vanishing variance fraction on masks
made entirely of these extremely sparse rows. The complement must
touch almost every mask in variance weight. By the influence cap it
requires at least $(1-\delta)V/M$ labels, which is
$(1-\delta)/R$ times the scale $d^2/V$.

## 4. Approximate localization with overlapping blocks

This part permits arbitrary rare events and leakage. Take one block
$B_i$ containing each pivot $i$. Write $C=\max_j\#\{i:j\in B_i\}$
for maximum coordinate congestion. At squared radius $t$ let
$g_i(t,x)=\partial_i F(\sqrt t\,x)$ and
$h_i(t,x)=\mathbb E[g_i(t,X)\mid X_{B_i}=x_{B_i}]$.
Write $\int\sum$ for integration over $t\in[0,1]$ and summation over
pivots. Then by orthogonality and radial integration,

$$
\beta V=\int\sum\mathbb E h_i^2
=\int\sum\mathbb E g_i h_i
=\sum_{S\ne\varnothing}w_S
 \frac{\#\{i\in S:S\subseteq B_i\}}{|S|}.
$$

This defines the retained fraction $\beta\in[0,1]$. Each mask
contributes $w_S/|S|$ per retained pivot. The blocks are fixed
across radii and inputs.

**Peak budget.** Put $P_i=\|\mathbb E[f\mid X_{B_i}]-\mathbb Ef\|_\infty$.
Then $|h_i|\le P_i$ by the half-difference formula and interpolation
on the block. The coordinate price bound of [MATH-004 §4](../math004/PROOF.md)
gives $\sum_i P_i\le \pi^2 d^2 C$. To recall its external input,
[Turturean, Theorem 6.8](https://arxiv.org/pdf/2611.09773) supplies
nonnegative prices at each vertex $x$, of total cost at most
$\pi^2d^2$, bounding every absolute function difference by the price
of the changed coordinates. Replace a block of a random vertex by a
fixed assignment and average. The expected prices bound all the
centered block peaks simultaneously. Sum counting each bit at most
$C$ times. Section 3 above needs no such external bound.

**Rare-set inequality.** Let measurable events $E_{i,t}$ have
probability at most $p$ for each row and radius. Suppose the original
energy off those events satisfies
$\int\sum\mathbb E[g_i^2{\bf1}_{E_{i,t}^c}]\le\varepsilon V$.
On an event, $\mathbb E|g_i h_i|{\bf1}_E\le P_i\sqrt{pM}$
because $\mathbb E g_i^2\le M$. On the complement use Cauchy over
all rows, radii and inputs. The projection identity gives

$$
\boxed{\beta\le\pi^2dC\sqrt{pR}+\sqrt{\varepsilon\beta}.}
$$

For $\beta>0$ and $\varepsilon\le\beta/4$ this implies
$R\ge\beta^2/(4\pi^4d^2 C^2 p)$. Thus capturing a fixed positive
fraction with polynomial congestion, sufficiently small leakage and
exponentially small $p$ is incompatible with $R\to0$. The event
may vary with row and radius. Exact sparsity only at vertices would
not justify this hypothesis.

**A bound without specified events.** By [MATH-012 §3](../math012/PROOF.md),
$\int\sum\mathbb E |g_i|\le2d$. Weighted Cauchy then gives

$$
(\beta V)^2\le2d\int\sum\mathbb E[|g_i|h_i^2]
\le2d\,M\sum_i P_i,\qquad
\beta^2\le 2\pi^2 d C R .
$$

Here $\mathbb E|g_i h_i|\le M$ by contraction and Cauchy.
This estimate loses a degree factor even at constant congestion.

## 5. Remaining obstruction

These are sufficient structural conditions. The noise jump does
not imply the support cutoff, and the rare-set conclusion of MATH-016
gives neither exponential decay in $d$ nor a bounded-congestion family
of useful blocks. Small exact supports alone can coexist with many
weak dependencies as §2 illustrates. A next test is to approximate
derivative rows by local conditional means while bounding both
the lost energy and the load on each controller coordinate.
