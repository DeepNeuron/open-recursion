# Optimal contact separation and dual witnesses

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed written results.
The [verification map](README.md#verification) specifies what Lean checks.

## 1. A worst-case identity

Fix $n,d\ge1$ and work on independent uniform signs with Walsh characters
$\chi_S$. All functions below are real multilinear polynomials of degree
at most $d$. For $h$ define the representation cost

$$
P(h)=\min_{u}\sum_i\left(\sum_{S\ni i}|S|u_{iS}^2\right)^{1/2},
\qquad \sum_{i\in S}u_{iS}=\widehat h(S)\quad(S\ne\varnothing).
$$

Masks are restricted to size at most $d$. Constants are free. This is
the split cost of [MATH-009 §3](../math009/PROOF.md#3-a-sufficient-condition-involving-only-signed-contacts).
It is a seminorm by scaling and adding splits and applying rowwise
triangle inequalities. Minima exist by compactness on cost sublevels
of the split variables. In finite dimension the seminorm is continuous.

For $|f|\le1$ let $C(f)=\{x:|f(x)|=1\}$. Define $K(f)$ as the minimum
of $P(h)$ subject to $f(x)h(x)\ge1$ for $x\in C(f)$. The separator
may exceed one away from contacts. If a sign is missing a constant
suffices. Otherwise both labels bound its offset on cost sublevels.

**Theorem.** Over the whole bounded degree ball,

$$
\boxed{\max_f K(f)=\max_f P(f).}
$$

Indeed $K(f)\le P(f)$. Take a maximizer of $P$ on the compact ball.
For any separator $h$, the function $g=(1+t)f-th$ remains feasible
for sufficiently small $t>0$. At the positive wall the direction is
nonpositive, at the negative wall nonnegative, and the cube is finite.
Therefore

$$
(1+t)P(f)\le P(g)+tP(h)\le P(f)+tP(h).
$$

Thus $P(f)\le P(h)$ for every separator. [Optimal.extremal](Optimal.lean)
proves this implication for finite tables and sublinear costs.

The identity also holds within the subspace fixed by any coordinate
permutation group, even allowing unrestricted separators. Average any
separator over the group. Every contact retains its label and the cost
cannot increase by convexity and permutation invariance. Now the same
outward step stays in the subspace. The argument uses a **cost
maximizer**, which need not minimize the Song–Yue ratio.

## 2. The fully symmetric case

For permutation-invariant $h$ let $c_j$ be its coefficient on each mask
of size $j$. Averaging any split over all permutations preserves feasibility
and cannot increase cost. Stabilizing a mask permutes its members, so
the averaged split uses $c_j/j$ on each of them. Every row has the
same squared norm, and their sum is the variance. Hence

$$
P(h)^2=n\operatorname{Var}h,\qquad
\max_{f\ \mathrm{symmetric}} K(f)^2
=n\max_{f\ \mathrm{symmetric}}\operatorname{Var}f .
$$

### Primal and dual certificates

Use $x=0,\ldots,n$ for the number of minus signs, and $D=\min(n,d)$.
Set $w_j=\binom nj$ and $L_j(x)=[t^j](1-t)^x(1+t)^{n-x}$.
This last quantity sums all degree-$j$ characters at the layer. A
symmetric separator has the form $h(x)=z+\sum_{j=1}^D c_j L_j(x)$.
Uniformize a contact law within each layer, with layer probabilities
$\mu_x$. Require $\sum\mu_x f(x)=0$ and support on the contacts.
Its signed moment per mask is $b_j=\sum_x\mu_x f(x)L_j(x)/w_j$.
Averaging the margin and applying Cauchy gives

$$
1\le\sum_{j=1}^D w_j c_j b_j,\qquad
\frac{n}{\sum_{j=1}^D w_j b_j^2}
\le K(f)^2\le n\sum_{j=1}^D w_j c_j^2 .
$$

A matching pair certifies optimality even against nonsymmetric
separators, by the averaging argument above. The [verifier](separation.py)
checks probability, support, balance, every contact margin and equality
of these bounds with exact fractions. It computes the primal variance
directly on the grid.

**Why a finite support search suffices.** Minimize half the weighted
squared coefficient norm subject to the linear contact margins. At
an optimum the objective gradient is a nonnegative combination of
the tight signed constraint normals. Otherwise finite-dimensional
separation gives a feasible improving direction, using the same
finite-slack argument as in §1. Remove linearly dependent normals by
moving the coefficients along a dependence until a multiplier first
vanishes. At most $D+1$ independent normals remain. For these layers
write $a_x$ for the multiplier times its label. Stationarity gives

$$
\sum_x a_x=0,\quad w_j c_j=\sum_x a_x L_j(x).
$$

Solve $h(x)=f(x)$ on the proposed support with these substitutions.
The coefficient matrix has a Gram block with entries
$\sum_{j\ge1} L_j(x)L_j(y)/w_j$ and a border of ones with zero corner.
It is invertible for independent normals. A homogeneous solution
has zero quadratic form on the Gram block by the border equation,
so the combination of augmented evaluation vectors vanishes, forcing
all coefficients and then the offset to vanish. Accept a solution
with $f(x)a_x\ge0$ and all margins satisfied. Normalizing the absolute
multipliers gives the matching law since
$\sum|a_x|=\sum a_x h(x)=\sum w_j c_j^2$. This also explains why the
search can skip singular systems.

**Worst-case enumeration.** A bounded symmetric table is a polynomial
of degree at most $D$ on this grid, since the $L_j$ have successive
degrees $j$ (expand $(1+t)^n(1-2t/(1+t))^x$). A convex variance
maximum occurs at a vertex. Each vertex has at least $D+1$ tight
layers, or a nonzero polynomial vanishing on them allows a two-sided
perturbation. Interpolate at every choice of $D+1$ layers and signs,
fixing the first to plus by negation. Constant vertices cannot maximize.
A vertex with extra contacts may be counted several times.

### A counterexample to pointwise comparability

Let $m$ be the mean of $n\ge3$ signs and $f=(m+m^3)/2$, with actual
degree three. Only the endpoints are contacts. The equal endpoint
law has $b_1=b_3=1$, $b_2=0$. Give every singleton and triple coefficient
$1/(n+\binom n3)$ and use no other terms. This attains the dual bound,

$$
K(f)^2=\frac n{n+\binom n3},\qquad
P(f)^2=n\mathbb E f^2\ge n\mathbb E m^2/4=1/4.
$$

Thus $P(f)/K(f)$ is unbounded even at fixed degree. The registered
control $m^3$ on seven bits has the same contacts, $K^2=1/6$ and
$P^2=541/2401$. Section 1 exchanges maxima, not individual costs.

## 3. A degree-linear bound for many groups

Partition coordinates into any number of groups of sizes $n_b\ge N$.
Assume $g$ is invariant under **independent permutations within each
group** and $|g|\le1$. Write $L=N-d+1$. When $N\ge d^2$,

$$
K(g)\le P(g)\le d\sum_{j=1}^d
\frac{(\sqrt2)^{j-1}j^j}{(j!)^{3/2}}
\left(\frac d{\sqrt L}\right)^{j-1}
\le C d
$$

for an absolute constant $C$, independent of the number of groups.
If $N\ge17d^2$ then $P(g)\le2d$. This includes functions with
interactions across groups of unrestricted count up to the degree cap.
The group action here is stronger than permuting whole blocks.

**Low-degree coefficients.** Give the signs of group $b$ independent
mean $t_b$. Then $Q(t)=\mathbb E_t g$ has norm at most one on the box.
For an orbit with mask counts $\alpha_b$, $|\alpha|=j$, write $c_\alpha$
for the sum of its Fourier coefficients. Then
$Q_j(t)=\sum_{|\alpha|=j}c_\alpha t^\alpha$ is the homogeneous part.
We claim $\|Q_j\|_\infty\le d^j/j!$.

For a box point $v$ use the univariate polynomial $Q(sv)$ and take
its parity part matching $j$, still bounded by one. Let $r\le d$ be
the largest degree of that parity allowed by the cap. Interpolate at
the nonnegative Chebyshev extrema $x_i=\cos(i\pi/r)$ for
$0\le i\le k=\lfloor r/2\rfloor$, using the variable $y=x_i^2$.
For odd $r$ divide the values by $x_i>0$ first. In the Lagrange
polynomial at index $i$, the coefficient of $y^{\lfloor j/2\rfloor}$
has sign $(-1)^{k-\lfloor j/2\rfloor+i}$ or is zero. This follows
by expanding the numerator with nonnegative roots and counting
negative denominator factors in decreasing node order. Therefore the
alternating values $(-1)^i$ before any division maximize the absolute
coefficient. They are attained by $T_r(x)=\cos(r\arccos x)$.
Its differential equation
$(1-x^2)T_r''-xT_r'+r^2T_r=0$ gives
$T_r^{(a+2)}(0)=(a^2-r^2)T_r^{(a)}(0)$. Starting with absolute
values at most one and $r$ at orders zero and one bounds the desired
coefficient by $r^j/j!$.

**Polarization.** Use the symmetric $j$-linear form $T$ with diagonal
$Q_j$. A tuple of multiplicities $\alpha$ has entry
$c_\alpha\alpha!/j!$, where $\alpha!=\prod_b\alpha_b!$.
Let $R_b$ be the Euclidean norm of the row with first index $b$.
Polarizing by extracting the product of $j$ independent signs in
$Q_j(\sum_l\epsilon_l v_l)$ gives $\|T\|\le j^j\|Q_j\|_\infty/j!$,
with the input vectors in the sup-norm unit ball. The real
[mixed Littlewood inequality](https://arxiv.org/abs/1501.00965)
gives

$$
\sum_b R_b\le(\sqrt2)^{j-1}\|T\|
\le(\sqrt2)^{j-1}j^j d^j/(j!)^2 .
$$

At $j=1$ this is ordinary linear duality. These are the rows of the
polarization tensor used in [MATH-006](../math006/PROOF.md). Here we
use them to bound the cost of a specific split.

**Counting the split.** Let $F_\alpha=\prod_b(n_b)_{\alpha_b}$ with
falling factorials, so the orbit size is $F_\alpha/\alpha!$.
By invariance the squared mass is $w_\alpha=c_\alpha^2\alpha!/F_\alpha$.
Split every coefficient equally among its $j$ members. All bits of
group $b$ receive equal squared charges. If $C_b$ is the sum of
their row norms at this level, then the contributions to $C_b^2$
and $R_b^2$ respectively are

$$
U_{b\alpha}=n_b\alpha_b w_\alpha/j,\qquad
B_{b\alpha}=c_\alpha^2\alpha!\alpha_b/(j\,j!).
$$

The first identity counts the $\alpha_b$ members per mask. The second
counts ordered tuples starting with $b$. If $\alpha_b>0$, retain
one factor $n_b$ in $F_\alpha$ and bound each other factor below
by $L$. Thus $F_\alpha U_{b\alpha}=n_b j! B_{b\alpha}$ and
$L^{j-1} U_{b\alpha}\le j! B_{b\alpha}$. Sum before taking square roots
to obtain $C_b\le\sqrt{j!/L^{j-1}}R_b$. Sum over $b$, then use the
triangle inequality over levels to obtain the claimed series.

**Constants.** Integration of $\log x$ gives $j^j/j!\le e^{j-1}$.
For $N\ge d^2$, $L\ge3d^2/4$, so the series is bounded by
$\sum_{j\ge1}5^{j-1}/\sqrt{j!}<\infty$. For the sharper large-group
bound the ratio of consecutive numerical coefficients is
$\sqrt2(1+1/j)^j/\sqrt{j+1}\le2$. Check $j=1,2$ directly and use
$e<\sqrt8$ thereafter. Thus the majorants decrease by a factor at
most $2d/\sqrt L\le1/2$ when $N\ge17d^2$. This proves the explicit
bound and gives $P(g)/d\le1+o(1)$ when $N/d^2\to\infty$.

**Sharp scale.** In one group take fixed odd $d$ and
$g=\sin(d\arcsin m)$. Since $g=dm+O_d(m^3)$, symmetry and
$\mathbb E m^4\le3/n^2$ give $n\operatorname{Var}g\to d^2$.
By §1 the largest optimal separator cost divided by $d$ tends to
one for each such $d$. This makes no assertion that the displayed
wave itself maximizes contact cost.

## 4. Consequences for influence

For any $f$ with variance $V$ write
$M=\max_i\sum_{S\ni i}\widehat f(S)^2$. For any predictor $g$,

$$
|\operatorname{Cov}(f,g)|
=\left|\sum_i\sum_{S\ni i}\widehat f(S)u_{iS}\right|
\le\sqrt M\,P(g)
$$

by rowwise Cauchy since $|S|\ge1$. Consequently the unrestricted
separator claim from §1 would give the
[Song–Yue scale](https://hexagonmath.org/pdf/2612.03302v1) directly
by taking $g=f$. The restricted claim about ratio minimizers in
[MATH-009](../math009/PROOF.md) is a different sufficient condition.

For $N\ge17d^2$, invariant $f$ therefore satisfies
$M\ge V^2/(4d^2)$. More generally average a bounded $f$ over these
permutations. This orthogonal projection $g$ is bounded, preserves
the mean and has covariance with $f$ equal to its own variance.
Capturing a fraction $\delta$ of $V$ gives $M\ge\delta^2 V^2/(4d^2)$.

One can also allow up to $d^2$ arbitrary exceptional coordinates.
Suppose averaging them out leaves a function $g$ with the stated
large-group symmetry. Its variance $W$ is at least $V-d^2M$ by
a union bound on the discarded masks. If $W\ge V/2$, apply the
covariance inequality to get $M\ge V^2/(16d^2)$. Otherwise
$d^2 M>V/2\ge V^2/2$, giving the same conclusion. This last
corollary is an influence bound. It does not claim an equally
small separator for the original exceptional-coordinate input.

The remaining obstacle is uniform control when many groups are small
or no such projection captures significant variance. No unconditional
degree-linear separator theorem or counterexample is established here.
