# What does it cost to see a closed loop?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed proofs.
[Verification scope](README.md). No claim of priority.

## 1. Two costs and a single experiment

Use independent uniform signs, $|f|\le1$, exact Walsh degree $d$,
variance $V>0$, and
$I_i=\mathbb E(f(X)-f(X^{\oplus i}))^2/4$.
Write $M=\max_i I_i$ and $R=d^2M/V^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) conjecture a
universal positive lower bound on $R$. For a uniform endpoint $Y$
write $D=\mathbb E(f(X)-f(Y))^2/4$, so $D\le V$.

We keep the [MATH-021 gates](../math021/COLLECTIVE.md) and change the
observable. Run $q=s^2$ independent full binary trees of height $t+1$
in parallel. Each internal sign selects a child. Each leaf has a data
sign. Write $N=2^{t+1}$, assume $t\ge2$ and take even $s\ge4N$.

* A toggles each root. B flips each root's selected leaf. Read the
  letters in time order. AABB acts trivially. ABAB restores every
  control and flips both child winners in every tree.
* On a base state consisting of the controls, A crosses an edge and
  B is a loop at the current vertex. Lifting this walk to data signs
  gives a residual permutation. Changing the names of the data states
  independently over each base vertex conjugates the permutation at
  the starting vertex, so a nonidentity action cannot become identity.
  This is the discrete holonomy used here. We impose no invariance
  under arbitrary deformations of a physical path.
* Read the root and its two children together, then descend both
  paths, including the final data. There are $b=t+1$ read rounds
  and $B_{\rm read}=q(2t+3)$ distinct reads. Both endpoints follow
  the same control paths and unread signs stay fresh. The endpoint
  map is an involution. As in [MATH-021 §2](../math021/PROOF.md),
  $D\le bB_{\rm read}M$. Indeed at each endpoint average out the
  sites successively read. The squared norm of each difference is
  the expected Walsh mass first hit in its batch by freshness. The
  final averages agree. Sum half the norms of the endpoint differences
  and use Cauchy, then bound total hit mass by $B_{\rm read}M$.

For $1\le k\le t$, allow nodes at depths $0,\ldots,k$ to cast one
vote each, plus one extra vote at the root. Each vote follows the
switches **all the way** to its data sign. There are $L=2^{k+1}$
votes per tree. Let $W_k$ be the sum of signed votes across the forest.

**Main results.** As $t\to\infty$ with $k=t$ or $k=\lfloor t/2\rfloor$,
we construct $f$ with
$$
V\to 1/2,\quad D\to(1-e^{-1})/4,\quad
M=\Theta(1/(qt^2)),\quad d\sim (t+2)sL/k .
$$
Consequently $B_{\rm read}M\to0$ and $R=\Theta((L/k)^2)$.
For $s=2^{t^2}$ the degree is $(1/\sqrt M)^{1+o(1)}$.
The overhead $d\sqrt M$ still diverges.

For the full total $W_t$, **every** bounded lookup $g(W_t)$ with
$D\ge1/8$ has $d=\Omega(sN)$, matching the construction in order.
This includes discontinuous tables. Using $W_{\lfloor t/2\rfloor}$
beats that degree by an exponential factor in $t$. Section 5 gives
a weaker obstruction for arbitrary observables on the forest.

## 2. A bounded polynomial and its exact degree

Let $r$ be the closest odd integer to $sL/k$, choosing the larger
at a tie. Use
$$
f=\sin\left(r\arcsin\left(\frac{W_k}{2qL}\right)\right).
$$
The argument of arcsine lies in $[-1/2,1/2]$. For odd $r$ the
multiple-angle identity gives a polynomial of degree $r$ with
leading coefficient $(-1)^{(r-1)/2}2^{r-1}$ in that argument.
Reversing all data signs makes the mean zero.

Each block sum has degree at most $t+2$ by expanding its path
indicators. The character containing the leftmost data sign and
all its $t+1$ ancestor controls has coefficient of magnitude
$2/2^{t+1}$. Only the two root votes involve this entire path.
Choose one such character in each of $r$ different blocks, possible
since $r\le q$. A product of fewer than $r$ block sums misses one
character. At power $r$ each chosen block must occur once, giving
$r!$ times the product of the nonzero coefficients. Thus
$$
d=(t+2)r.
$$
The same argument works for any outer polynomial of degree $r\le q$,
even with an additive shift or with just $r$ blocks free. The Lean
moment recurrence verifies the vanishing of lower signed moments
and multiplication of the top moment in this argument. With fewer
blocks the degree can collapse. For $t=k=q=1$, the cubic wave has
degree three, against a product bound of nine.

### Concentration of the input and influence

Freeze the controls. The logical leaves at depth $k+1$ lead to
independent signs in disjoint subtrees. A child winner that loses
at its parent keeps exactly the votes already gathered below it.
The multiset of positive weights per tree consists of one $k+2$
and $2^{k-j}$ copies of $j$ for each $1\le j\le k$.
Thus $\sum a_l^2=3L-2$ per tree by summation. In each tree the
two flipped signs have weights $k$ and $k+2$. In particular
$$
\mathbb EW_k^2=q(3L-2),\qquad
\mathbb E(W_k(X)-W_k(Y))^2/4=q(k^2+(k+2)^2).
$$

The influence in $W_k$ of a logical leaf or upper switch is at most
three. For completeness, the upward agreement indicators $P_i$ for
one logical leaf equal the products of the first $i$ factors
$(1+z_j)/2$, counted from the bottom, with $P_0=1$. Its weight is
$1+\sum_{i=1}^{k+1} z_iP_{i-1}$ by telescoping. The group with
highest index $i$ has squared mass $2^{1-i}$. A height-$i$ switch
occurs for $2^i$ leaves in that group and in half of each higher
group. Its influence is $3-2^i/L$. The logical leaf has influence
$3-2/L$. Replacing each logical sign by its independent routed sign
preserves upper influences. For a site below, independence factors
its influence into the logical weight's second moment times an
influence of a sign-valued function, at most one.

On the full vote interval the derivative of the outer function
with respect to $W_k$ has magnitude at most $r/(\sqrt3 qL)$.
It follows that
$$
M\le (r/(qL))^2.
$$
The read bound in §1 supplies the matching lower order when $k$
is comparable with $t$ and $D$ stays positive.

## 3. The coherent response

Replace the polynomial by $F=\sin(\alpha W_k)$ with
$\alpha=r/(2qL)$. On $|u|\le1/2$, integrating the derivative gives
$|\arcsin u-u|\le |u|^3$. For the weighted sign sum, expanding
the fourth moment gives $\mathbb EW_k^4\le3(\mathbb EW_k^2)^2$.
Cauchy therefore gives $\mathbb E|W_k|^3\le\sqrt3(3qL)^{3/2}$.
For bounded values, the difference of two quarter-squared changes
is at most the sum of the two endpoint errors. Both endpoints are
uniform. The same estimate holds for the variance by oddness. Hence
$$
|D(f)-D(F)|,\ |V(f)-V(F)| \le
\frac{3\sqrt3\,r}{2(qL)^{3/2}}.
$$
This deliberately loose bound tends to zero. The panel reports
rounded decimal evaluations of the bound.

Write $u=2\alpha$. Separate the phase on moved data from the rest.
Conditionally the two parts are independent and the moved part
changes sign. The cosine product formula gives
$$
C=(\cos(ku)\cos((k+2)u))^q,\quad
P=\prod_{j=1}^{k-1}\cos(ju)^{q2^{k-j}},\quad
D(F)=(1-C)(1+P)/4,\quad V(F)=(1-CP)/2.
$$
Indeed the half difference is sine of the moved phase times cosine
of the rest. The products depend only on the weight multiset.
Since $sku\to1$, the expansion of $\log\cos x$ at zero yields
$\log C\to-1$. The unit weights alone give
$|P|\le\exp(-qu^2 L/8)\to0$ for growing $k$. This proves the limits.
The same proof works whenever $k\to\infty$ and $k\le t$.

For comparable $k,t$, $D\ge1/8$ eventually. Combining §§1–3 gives
the stated two-sided estimates for $M$ and $R$. In particular an
arbitrary fixed flip of at most $B_{\rm read}$ signs scores at most
$B_{\rm read}M=o(1)$ by the Walsh parity formula, while ABAB has
constant score. The advantage is relative to a fixed set of the
same number of reads. The larger round-adjusted budget in MATH-021
still suffices for a constant fixed response.

If $t$ is even, the exact-degree ratio of full to truncated voting
is asymptotic to $2^{t/2-1}$. The loop, input space and read cost
are identical. The two influence bounds differ by a constant factor.
This changes the information seen by the observable. Two assignments
can agree on the full vote but disagree on the truncated vote.
For example, for $k<t$ take a full winner of weight $t+2$ with
positive sign and $t+2$ unit leaves with negative signs. Reverse
all of them. The full total stays fixed. The truncated total changes
by $2(k+2)$ in magnitude because the unit leaves have no upper votes.

## 4. Can a discontinuous lookup of the full total beat the cost?

Write $W=W_t$, $H=qN$, and let $f=g(W)$ be arbitrary with
$|f|\le1$ on the cube and $D\ge1/8$. We prove
$$
\boxed{qN^2\le 32\cdot544^2 d^2.}
$$
No smoothness of the table is assumed. The constants are loose.

### The cube itself supplies a polynomial on the central grid

If $d\ge q/64$, the result follows from $s\ge4N$. Assume otherwise.
Freeze all switches and all data except the $H/4$ unit leaves.
Pair identical trees with opposite signs on the frozen data, so
their fixed contributions sum to zero. Symmetrize the restricted
polynomial in the free data. A degree-$j$ monomial averages to a
polynomial in their sum of degree at most $j$. Indeed on a layer
with $a$ positives out of $n$ signs the numerator is
$\sum_i(-1)^{j-i}\binom ai\binom{n-a}{j-i}$ with denominator
$\binom nj$. The restricted function already depends only on that
sum. Hence $g$ agrees on every even integer in $[-H/4,H/4]$ with a
polynomial $p$ of degree $r\le d$ bounded by one there.

Now free $r$ entire trees, both controls and data. Outside them
freeze the signs in opposite pairs with at most one leftover tree.
Then $|W|\le(r+1)N\le H/4$ everywhere on this subcube, so the
restricted observable equals $p(W)$. Section 2 gives
$r(t+2)\le d$ using distinct trees. For $r=0$ this is automatic.

### A grid estimate with a linear degree cost

We include the argument to avoid assuming an interval bound from a
lattice bound. For $|w|\le H/8$ set $P(x)=p(w+Hx/8)$.
The grid on $[-1,1]$ has mesh $\delta=16/H$ and possibly shifted
origin. We claim $|P'(0)|\le68r$. For $r=0$ this is immediate.
Otherwise $\delta r<1/100$ from $r\le d/(t+2)$, $d<q/64$,
$t\ge2$ and $N\ge8$.

Choose grid points nearest to $-1/2+i/r$ for $0\le i\le r$.
Their pairwise spacing for indices $i,j$ is at least
$|i-j|/(2r)$. By Lagrange interpolation on these points,
$$
\|P\|_\infty\le
\sum_{i=0}^r\frac{(4r)^r}{i!(r-i)!}
=\frac{(8r)^r}{r!}\le(8e)^r .
$$
The last bound follows from the exponential series.
Set $Q(x)=P(x)(1-x^2)^{8r}$ and $A=\|Q\|_\infty$ on $[-1,1]$.
If $|x|\ge2/3$ then $|Q(x)|\le[8e(5/9)^8]^r<1$.
If $A>1$ the maximum of $|Q|$ is therefore inside $(-2/3,2/3)$.
The nearest grid point has distance at most $\delta/2$ and the
connecting segment lies in $[-3/4,3/4]$.
[Trigonometric Bernstein](https://jordanbell.info/LaTeX/mathematics/bernstein-nikolsky/)
applied to $Q(\cos\theta)$ gives
$|Q'(x)|\sqrt{1-x^2}\le17rA$. Thus $|Q'|\le34rA$ on that segment.
At the grid point $|Q|\le1$, so $A\le1+17r\delta A\le1+A/2$.
In either case $A\le2$. At zero $P'(0)=Q'(0)$, proving the claim.
Rescaling yields $|p'(w)|\le544r/H$ throughout the central interval.

### From changes in the vote to changes in the readout

By the second moment in §2 and a union bound, the probability that
either endpoint lies outside $[-H/8,H/8]$ is at most $384/H$.
For $t=2$ the minimal allowed $H=8192$, so this is at most $1/16$
throughout our range. On that exceptional event the score is at
most one. On all remaining pairs apply the central derivative bound
and the exact vote-change moment in §2 to obtain
$$
\frac18\le D \le \frac1{16}
 + (544r/H)^2 q(t^2+(t+2)^2)
 \le\frac1{16}+\frac{2\cdot544^2 d^2}{q N^2}.
$$
This proves the boxed inequality. Combining with $D\le bB_{\rm read}M$
also forces $R=\Omega((N/t)^2)$ in this entire class at this score.
Thus discontinuities in a single scalar readout cannot repair its
degree cost. Observing a different combination of votes can.

## 5. Attack without the total-vote assumption

The following applies to **any** observable on this forest, even if
it distinguishes every switch and data sign. Let $T_a$ be the sum
of squared Walsh coefficients on masks containing more than $a$
data labels. For any integer $0\le j\le t$,
$$
\sqrt D\le \sqrt{T_a}+j\sqrt{2qM}+\sqrt{a2^{-j}V}.
$$

To see this, first project to masks with at most $a$ data labels.
Uniform endpoints bound the discarded part's score by $T_a$.
For the retained polynomial ignore the roots, since the residual
action flips both child winners regardless of the root. Follow the
first $j$ switches in each of the $2q$ child trees. The first-hit
argument in §1 bounds the corresponding half norm by $j\sqrt{2qM}$.
After averaging out these sites, only descendants of the observed
paths can change. Conditional on the paths, all unseen signs at each
endpoint are fresh, since data flips with fixed controls preserve
their law. Average out all candidate descendants at both endpoints.
The resulting polynomials agree. By orthogonality the squared cost
per endpoint is at most the mass touching the candidate data.
Each data label is a candidate with probability $2^{-j}$. A union
bound gives the last term. This extends the [prefix argument](../math021/PROOF.md)
to the forest and an arbitrary spectral tail.

In particular, suppose $D\ge\eta V$ and $qM\le C V/t^2$ with fixed
$\eta,C>0$. Take $j=\lfloor t\min(1,\sqrt{\eta/(32C)})\rfloor$
and $a=\lfloor\eta 2^j/16\rfloor$. Then $T_a\ge D/4$.
So even after breaking the vote symmetry a **constant amount** of
energy must reach exponentially many data labels per mask in $t$.
This does not force $d\gg st$ when the forest is very wide.

### Where the energy actually lies for our wave

Freeze controls again. In
$\operatorname{Im}\prod_l(\cos(\alpha a_l)+i y_l\sin(\alpha a_l))$,
the squared data coefficient for an odd mask equals its probability
under independent inclusions of probabilities $\sin^2(\alpha a_l)$.
Even masks have zero coefficient. Parseval over the controls
identifies the averaged data-mask weights with the full Walsh weights
summed over control labels. The inclusion count has mean
$$
\mu\sim q(3L-2)\alpha^2\sim 3L/(4k^2)
$$
since $\max_l|\alpha a_l|\to0$, and variance at most $\mu$.
For any fixed relative tolerance, Chebyshev bounds the weight outside
that window by $o(1)$, even with the odd-mask filter. Section 3 gives
$\|f-F\|_2^2\le2\mathbb E|f-F|=o(1)$, so the same concentration holds
for the polynomial by orthogonal projection. This concerns the count
of **data** labels. The exact degree also counts controls.

## 6. What remains open

The limit involves two independent scales. By taking $s$ sufficiently
large compared with $t$ we can make the overhead grow arbitrarily
slowly relative to $1/\sqrt M$. For instance, given any increasing
unbounded function $A$, choose $s$ so large that $A(st/4)\ge 10N$
at each $t$. Then for full voting $1/\sqrt M\ge st/4$ and eventually
$d\sqrt M\le A(1/\sqrt M)$. The overhead still diverges along this
sequence. No uniform constant follows by taking that limit.

A sharper remaining question is whether an unrestricted observable
can attain $D\ge1/8$, $M=O(1/(qt^2))$ and $d=O(st)$ simultaneously
as $t\to\infty$. The radial obstruction rules out one class and the
prefix bound rules out insufficient data order. A positive answer at
that scale would still be compatible with Song–Yue. To contradict the
conjecture with such a loop one would need $d=o(st)$, since the read
bound already forces $M=\Omega(1/(qt^2))$.

[Follow-up](RANKS.md) rules out this simultaneous target under
within-rank permutation symmetry and proves the Song–Yue scaling
for all joint functions of the cutoff totals.
