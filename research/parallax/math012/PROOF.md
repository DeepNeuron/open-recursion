# Can we see the coordinates that switch other responses?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Formal and experimental scope](README.md#verification).

## 1. Experiment and normalization

Let $|f|\le1$ on independent uniform signs, with multilinear extension
$F$, degree $d\ge1$, Walsh weights $w_S=\widehat f(S)^2$, variance
$V=\sum_{S\ne\varnothing}w_S>0$, and $I_i=\sum_{S\ni i}w_S$.
Write $M=\max I_i$, $R=d^2 M/V^2$, $L=d^2/V$ and $K=\lceil L\rceil$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) conjecture a
uniform positive lower bound on $R$.

Draw $t$ uniformly on $[0,1]$, independently of $X$. Observe
$g_i(t,X)=\partial_i F(\sqrt t X)$. The derivative is independent of
its own bit. A term on $j$ bits contributes $jt^{j-1}w_S$ to the
expected sum of squares, by Walsh orthogonality in each row. Thus

$$
\mathbb E_{t,X}\sum_i g_i^2=V,\qquad
\mathbb E_X g_i^2\le I_i\quad\text{at each }t.
$$

For a fixed controller set $B$, resample only its signs independently
to form $X^B$. Hold $t$ and the other signs fixed. For any square
integrable response field $u$, define the outside score

$$
D_u(B)=\tfrac12\mathbb E\sum_{i\notin B}
     (u_i(t,X)-u_i(t,X^B))^2.
$$

A controller receives credit only for changes in **other** coordinates.
The list is chosen from the function before drawing the evaluation
context. Averaging on each fiber (operator $P_B$) makes this the
squared norm of $(1-P_B)u$ restricted to outside rows, since the two
fiber draws are conditionally independent. The signed score uses $u=g$.
The magnitude score uses $u=|g|$ and ignores sign changes.
This is a mathematical intervention on a polynomial, with no claim about
physical causality.

## 2. Which interactions are detectable?

Let $H(B)$ be the sum of $w_S$ over masks meeting $B$, and $H_2(B)$
the same sum restricted to $|S|\ge2$. Here the subscript includes every
higher level. Row $i\in S$ carries mask $S\setminus\{i\}$ and integrated
mass $w_S/|S|$. For $i$ outside $B$ the mask is affected exactly when
$S$ meets $B$. Therefore

$$
D_g(B)=\sum_{S\cap B\ne\varnothing}
       \frac{|S\setminus B|}{|S|}w_S
\le H_2(B)\le H(B)\le |B|M.
$$

A pair wholly inside $B$ contributes zero. To expose buried interactions,
keep each member of $B$ independently with probability $1/2$, obtaining
$C\subseteq B$. For one hit mask of size $j\ge2$ with $m$ members in $B$,
the expected visible fraction is

$$
1-2^{-m}-\frac{m}{2j}\ge \tfrac14 .
$$

The first two terms give the chance of a hit. Subtract the expected
fraction selected, which vanishes on a miss. For $m=1$ use $j\ge2$.
For $m\ge2$ use $2^{-m}\le1/4$ and $m\le j$. Summing before choosing
a single outcome proves

$$
\boxed{\tfrac14 H_2(B)\le\mathbb E_C D_g(C)
       \le\max_{C\subseteq B} D_g(C)\le H_2(B).}
$$

**Sharpness even with optimal selection.** Normalize the sum of all
pair characters on $n\ge2$ signs by the number of pairs, and let $B$
be the entire vertex set. A crossing pair exposes half its mass. Thus
$D_g(C)/V=|C|(n-|C|)/(n(n-1))$. The maximum tends to $1/4$.
For this family $V=1/\binom n2$, so this is a test of the comparison
constant, far from a small-$R$ example.

**A one-coordinate consequence.** The score for $\{i\}$ lies between
$(I_i-w_{\{i\}})/2$ and $I_i-w_{\{i\}}$. Conversely the magnitude
score can vanish even when $I_i=1$. For $f=x_1x_2$ the two responses
are $\sqrt t x_2,\sqrt t x_1$. Resampling coordinate 1 changes the
second sign, giving signed score $1/2$ and magnitude score zero.
For three-bit majority $(a+b+c-abc)/2$, the other two responses
after choosing controller $a$ are $(1-tac)/2,(1-tab)/2$. These are
nonnegative. Both integrated scores equal $2\int_0^1 t^2/4\,dt=1/6$.

## 3. Adaptive localization and real magnitude changes

The multilinear extension stays bounded by one on the box by vertex
interpolation. At $z=\sqrt t X$, choose $\sigma_i$ to match the sign
of $g_i$ and consider $F((\sin(\arcsin z_i+\sigma_i s))_i)$.
This trigonometric polynomial has degree at most $d$.
[Bernstein's inequality](https://arxiv.org/abs/1903.10801) bounds its
derivative at zero by $d$ in absolute value. Consequently

$$
\sum_i |g_i|\le d/\sqrt{1-t}\quad(t<1),\qquad
\mathbb E_{t,X}\sum_i |g_i|\le 2d.
$$

At $t=0$ this also gives $W_1=\sum_i w_{\{i\}}\le d\sqrt M$ by
bounding the largest absolute linear coefficient by $\sqrt M$.

**Selection and replay.** For $\lambda=\tau V/d$, $\tau>0$, keep
coordinates with $|g_i|>\lambda$. The expected support size is at most
$2L/\tau$, and the discarded expected squared energy is at most
$2\tau V$. An independent list at the same $t$ with that expected size
captures at most $2RV/\tau$, by the fixed-$t$ influence estimate.
At $\tau=1/4$ this is the half-energy versus $8R$ comparison in
fractions of $V$. There is no per-input size guarantee.

**Soft threshold.** Put $q_i=\operatorname{sign}(g_i)(|g_i|-\lambda)_+$
and $a_i=|q_i|$. Both scalar maps are 1-Lipschitz, so
$D_a(B)\le D_q(B)\le D_g(B)$. Also

$$
\|q-g\|_2^2\le\lambda\,\mathbb E\sum_i|g_i|\le 2\tau V,\qquad
\|a\|_2^2=\|q\|_2^2\ge (1-4\tau)V .
$$

Here vector norms sum over rows and average over both $t$ and $X$.
The second bound uses $x^2-(|x|-\lambda)_+^2\le 2\lambda |x|$.
Projection is contractive, so for every $B$

$$
D_g(B)\le 2D_q(B)+4\tau V .
$$

**Detectability with no size restriction.** Write $G_u(B)$ for the
same resampling score with all rows included. At each $t$,
$\mathbb E_X a_i\le\sqrt M$ by Cauchy. Thus
$\int\sum_i(\mathbb E_X a_i)^2\,dt\le 2d\sqrt M$.
Resampling every sign gives
$G_a([n])\ge (1-4\tau-2\sqrt R)V$.

For each fixed $t$, expand each row $u_i$ in Walsh characters of the
input. If $u_i$ is independent of its own bit, each nonconstant row mask
$T$ avoids $i$. Each squared coefficient integrated over $t$ gives a
nonnegative weight on $(i,T)$. Such an edge counts in $G_u(B)$ when
$T$ meets $B$. It counts in $D_u(B)$ if also $i\notin B$.
For each edge counted in $G_u(B)$ choose one witness in $T\cap B$.
Under fair thinning this witness survives and the target stays outside
with probability at least $1/4$. Thus $\max_{C\subseteq B}D_u(C)\ge
G_u(B)/4$. This applies to the nonlinear transformations $a,q$ too.

Taking $\tau=1/8$, there exists a fixed $C$ with

$$
\boxed{ D_a(C)/V\ \ge\ 1/8-\sqrt R/2 .}
$$

This detects changes in **amplitude**, even after removing small
responses. The list may be very large. In fact every such list obeys
$|C|/L\ge (1/8-\sqrt R/2)/R$ by the influence cap in §2.
A hypothetical sequence with $R\to0$ must have a substantial collective
switching signal while every set of at most a constant times $L$
has vanishing score relative to $V$. The estimate becomes vacuous at
$R\ge1/16$.

## 4. An equivalent signed controller question

Let $Q_\tau=\max_{|B|\le K}D_q(B)$ and $H_*=\max_{|B|\le K} H(B)$.
Thinning an optimum in §2, then using the soft-threshold comparison,
gives

$$
H_*\le W_1+8Q_\tau+16\tau V,\qquad
Q_\tau\le H_*\le KM.
$$

By [MATH-007 §§3–4](../math007/PROOF.md#3-transfer-in-both-directions),
a uniform positive lower bound on $H_*/V$ for the whole class is
equivalent to Song–Yue. Hence the following assertion is also equivalent.

> There exist absolute constants $\tau,\delta>0$ such that
> $W_1+Q_\tau\ge\delta V$ for every bounded nonconstant polynomial.

Indeed if $H_*\ge\eta V$, take $\tau=\eta/32$ to get
$W_1+Q_\tau\ge\eta V/16$. Conversely divide by $V$ and use
$W_1/V\le\sqrt R$ and $KM/V\le 2R$. Then
$\sqrt R+2R\ge\delta$, which suffices. The existential threshold here
can be much smaller than $1/8$. We have no proof for a predetermined
threshold, or for replacing $Q_\tau$ by magnitude-only outside scores.

**Disproof test.** Vanishing scores for a single threshold, or a single
heuristic list, are insufficient. A sequence with $W_1/V\to0$ and
$Q_\tau/V\to0$ for every fixed $\tau>0$ forces $H_*/V\to0$ by first
taking a limsup then sending $\tau$ to zero. The bounded filter of
MATH-007 then produces a counterexample sequence, possibly with different
polynomials. Alternatively the raw signed optimum tending to zero
relative to $V$, together with negligible linear mass, suffices directly
by §2 and the same filter.

## 5. Constructing one list

For explicit row weights, $G_u$ is a weighted coverage function. Starting
empty, add a controller of largest uncovered marginal weight until the
budget is exhausted or all remaining gains are zero. If optimum coverage
is $P$, the sum of remaining gains on an optimal list is at least the
gap to $P$. Each greedy step therefore shrinks the gap by a factor at
most $1-1/K$. Coverage reaches at least $(1-1/e)P$ for $K\ge1$.
Condition the fair coin decisions one at a time, choosing the branch
with larger conditional expected outside score. This never decreases
the expectation. An edge with no already selected witness and $b$
undecided witnesses is hit with probability $1-2^{-b}$. The target
survival factor is independent since $i\notin T$.

Thus [controllers.py](controllers.py) obtains at least
$(1-1/e)/4$ times the optimal outside score. For the raw field its
edge table is explicit, each $(i,S\setminus\{i\})$ having weight
$w_S/|S|$ for $|S|\ge2$. All-row derivative coverage can be less than
original mask coverage. For one selected bit in a four-bit parity it
is three quarters of that mask's weight. The implementation accepts
arbitrary explicit rational edges. It does not construct the integrated
clipped spectrum from samples, and no polynomial-time claim in the
dimension is made.

**Open step.** Can the signed response energy always be localized
on the controller side within the fixed budget when $W_1$ is small?
The magnitude result controls the total available energy. It leaves
precisely the problem of concentrating it or using sign information.
