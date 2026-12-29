# What do the signs on the contact set force?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed written proofs.
The [verification map](README.md#verification) states the formal scope.

## 1. The scale matters

On uniform independent signs let $f$ be multilinear of degree at most
$d\ge1$, bounded by one in absolute value, with $V=\operatorname{Var}f>0$.
Set $D_i f=(f-f^{\oplus i})/2$, $I_i=\mathbb E(D_i f)^2$,
$M=\max_i I_i$ and $r=d^2M/V^2$. Keep the cap fixed in comparisons.
Call $C=\{x:|f(x)|=1\}$ the contact set and $A=\{i:I_i=M\}$ the
active coordinates. Use the uniform Walsh basis $\chi_S=\prod_{i\in S}x_i$.
The [Song–Yue target](https://hexagonmath.org/2612.03302v1) is an
absolute positive lower bound on $r$.

**Compatibility at global minima.** For every positive odd $d$ and
$n=d^2$, every global minimizer satisfies

$$
9/256\le V\le1,\qquad 1\le r\le256/9,\qquad
9/(256d^2)\le M\le256/(9d^2).
$$

Indeed $V\le\sum I_i\le nM$ by Parseval. Hence $r\ge1/V$,
which also gives existence by compactness away from constants.
To bound $r$ from above, set $x=\sum X_i/(2n)$, $z=dx$,
$y=\sin(d\arcsin x)$. This odd degree-$d$ polynomial has mean zero
and is bounded by one. The [MATH-005 recurrence](../math005/REDUCTION.md)
gives $zy\ge z^2-z^4/6$ and the squared Lipschitz constant $4d^2$
on the half interval. By expansion $\mathbb E z^2=1/4$ and
$\mathbb E z^4=d^4(3n^2-2n)/(16n^4)\le3/16$. Thus

$$
\mathbb E y^2\ge 2\mathbb E zy-\mathbb E z^2
\ge 1/4-(3/16)/3=3/16 .
$$

A flip moves $x$ by $1/n$, so $I_i(y)\le d^2/n^2=1/d^2$.
Comparison with $y$ gives the claim. By [MATH-008 §5](../math008/PROOF.md#5-a-necessary-second-order-condition)
all its rank inequalities hold at these minima. Consequently even
global optimality, all those inequalities and nonvanishing variance
are compatible with $M\to0$. A failure of Song–Yue would need
$nV/d^2\to\infty$, since $r\ge d^2/(nV)$.

## 2. Signed moments

Use the [MATH-008 contact equation](../math008/PROOF.md#2-a-contact-equation).
At a local minimum there are probabilities $p$ on $A$ and $\nu$ on
$C$ for which every test $h$ through degree $d$ satisfies

$$
\mathbb E_\nu fh=2\operatorname{Cov}(f,h)/V
-\sum_i p_i\langle D_i f,D_i h\rangle/M.
$$

The next results need just this equation. For $1\le |S|\le d$ write
$c_S=\widehat f(S)$, $q_i=Vp_i/M$, $\lambda_S=\sum_{i\in S}q_i$ and
$\beta_S=\mathbb E_\nu f\chi_S$. Testing the constant gives
$\mathbb E_\nu f=0$. Testing characters gives

$$
V\beta_S=(2-\lambda_S)c_S .
$$

Testing $f-f^{\oplus i}$ gives a nonnegative response, since
$f(x)(f(x)-f(x^{\oplus i}))\ge0$ on $C$. Therefore

$$
\sum_{S\ni i}\lambda_S c_S^2\le2I_i.
$$

On $A$ the left side is at least $q_i M$, and off $A$ we have $q_i=0$.
Thus $0\le\lambda_S\le 2|S|$.

**Row estimate.** For the same pair of probability laws simultaneously
on every coordinate,

$$
\boxed{\quad V^2 R_i^2\le8 I_i,\qquad
R_i^2:=\sum_{S\ni i}\frac{\beta_S^2}{|S|}.\quad} \tag{1}
$$

Indeed $(2-\lambda)^2/k\le4+2\lambda$ for $k\ge1$ and
$0\le\lambda\le2k$, since $\lambda^2/k\le2\lambda$.
Multiply by $c_S^2$ and sum in the row. Using the flip inequality
gives $4 I_i+4 I_i$. The reciprocal size prevents a factor growing
with the degree. Section 5 forces any universal replacement for eight
in (1) to be at least three if it must work for every stationary pair.

## 3. A sufficient condition involving only signed contacts

A separator consists of an offset $z$ and coefficients $u_{iS}$,
indexed by $i\in S$ and $1\le|S|\le d$, such that

$$
h=z+\sum_i\sum_{S\ni i}u_{iS}\chi_S,\qquad
f(x)h(x)\ge1\quad(x\in C).
$$

No bound is imposed away from contacts. A coefficient may be divided
among all its coordinates. Charge the cost

$$
K(u)=\sum_i\left(\sum_{S\ni i}|S|u_{iS}^2\right)^{1/2}.
$$

**Theorem.** At contact stationarity every such separator satisfies
$V^2\le8M K(u)^2$. Thus cost at most $Ld$ gives $r\ge1/(8L^2)$.

Average the inequalities against $\nu$. The offset cancels by
balance. Weighted Cauchy–Schwarz row by row gives

$$
1\le\sum_{i,S\ni i}u_{iS}\beta_S\le K(u)\max_i R_i .
$$

Apply (1). In particular a sequence of minimizers with $r\to0$ must
have minimum cost divided by $d$ tending to infinity. This is a
necessary condition on such a sequence. Its converse has not been shown.

**Search interpretation.** The minimum $K_*$ is determined by the
contact vertices and their labels, with no coefficients of $f$ needed.
It exists since $h=f$ is feasible, the cost caps every coefficient,
and the two labels bound the offset on cost sublevels. In fact

$$
1/K_*=\min_{\mu}\max_i
\left(\sum_{S\ni i}\frac{(\mathbb E_\mu f\chi_S)^2}{|S|}\right)^{1/2}, \tag{2}
$$

over all probabilities on $C$ giving each sign half the mass.
To see this, fix the part without offset. The largest common signed
margin after optimizing the offset is half the difference between its
minimum on positive contacts and maximum on negative contacts.
This is its minimum signed average over balanced laws. Maximize over
the compact convex unit cost ball and interchange max and min by the
finite-dimensional bilinear minimax theorem. For fixed law, weighted
Cauchy gives the displayed maximum, attained by spending the whole
budget on a maximizing row in the direction $\beta_S/|S|$ with the
appropriate normalization (zero rows give zero). Rescaling yields (2).
The minimizing law in (2) need not be the stationary law in (1).

**Computing the cost for a fixed predictor.** The split itself can
be eliminated. For a probability vector $a$ write $a(S)=\sum_{i\in S}a_i$.
Then the least squared cost for that $h$ is

$$
\min_a\sum_{S\ne\varnothing}\frac{|S|\widehat h(S)^2}{a(S)} .
$$

Use zero for $0/0$ and infinity for a nonzero numerator over zero.
Indeed for nonnegative row norms $b_i$, $(\sum b_i)^2=\min_a\sum b_i^2/a_i$
by Cauchy with equality at proportional weights (any weights when all
rows vanish). Minimize jointly over splits and weights. For fixed $a$
each mask is independent. Cauchy gives the displayed value, attained
by shares $u_{iS}=a_i\widehat h(S)/a(S)$ on positive-load masks and
zero elsewhere when the objective is finite. These optimization
weights are free and need not equal the stationary prices.

**What would improve on counting?** Allocating $\widehat h(S)/|S|$
to each member gives $K\le\sqrt{n\operatorname{Var}h}$ by Cauchy.
For $h=f$ this just recovers the elementary dimension scale up to a
constant. A more useful option is a margin-one predictor supported on
masks all meeting a set of $b$ bits. Assign each coefficient to one
such bit. This gives $K^2\le b\sum_S |S|\widehat h(S)^2$.
Only the predictor needs this property. For instance, a linear
separator of slope coefficients with sum of absolute values at most
$Ld$ suffices regardless of ambient dimension.

## 4. Strict minima and individual parity tests

Here is a sufficient strictness criterion. Suppose $f$ is balanced
Boolean, the contact equation holds and the density of $\nu$ relative
to uniform is at least $\delta>0$. Then $f$ is a strict local minimum.

Indeed for a different nearby feasible $g$ put $t=\|g-f\|_\infty$ and
$e=\mathbb E|g-f|=1-\mathbb E fg\in(0,t]$. Since
$\mathbb E(g-f)^2\le te$, $v=\operatorname{Var}g\le1-2e+te$ and
$v\le1$. Test $g-f$ in the equation. Its left side is at most
$-\delta e$. Expanding the weighted edge squares and dropping
nonnegative quadratic terms gives

$$
M(g)/M\ge1+2\sum_i p_i\langle D_i f,D_i(g-f)\rangle/M
\ge1-4e+2\delta e .
$$

For $3t<\delta$ the right side strictly exceeds $v^2$ by squaring the
nonnegative bound $1-2e+te$ and using $e\le t$ and $\delta\le1$.
This proves strictness even if the comparison has a nonzero mean.

**A family with full contact rank.** Start at a single sign and
iterate $G(a,b,c,d)=(ab+bc-cd+ad)/2$ on disjoint copies. The gate
is a standard locally biased example, see [Gross and Grupel, §3](https://arxiv.org/pdf/1701.07667).
Writing $G=b(a+c)/2+d(a-c)/2$ gives $ab$ if $a=c$ and $ad$ otherwise.
At depth $j$ the degree is $D=2^j$ and $n=4^j=D^2$.

All masks are homogeneous of size $D$. The four product terms have
distinct pairs of occupied blocks so cannot cancel. The largest absolute
coefficient follows $b_{j+1}=b_j^2/2$, $b_0=1$, giving $2^{1-D}$.
Each bit belongs to two product terms of squared weight $1/4$ each
time, so every influence is $1/D$. With uniform prices all occupied
masks have load one. Uniform $\nu$ therefore satisfies the contact
equation, and strictness follows with $\delta=1$. All vertices are
contacts and Walsh orthogonality gives full column rank.

Every individual parity under this law has absolute signed correlation
at most $2^{1-D}$. Yet $R_i^2=I_i/D=1/D^2$. Equation (2) and the
equal split of $h=f$ give **exactly** $K_*=D$. Hence a proposed
universal cost bound of order smaller than $d$ fails already at strict
local minima. This family has $r=D$, far from a disproof of Song–Yue.

## 5. The constant-one attack

On $n\ge4$ signs let $P$ be the parity of the first $n-2$, let
$z,y$ be the last two and set

$$
f=P(1-z)/2+y(1+z)/2 .
$$

The output is balanced Boolean of degree $n-1$. Each data bit flips
the output on half the inputs, and the selector changes it exactly
when $P\ne y$. Thus $M=1/2$ on every bit. With uniform prices take
the contact density $2-2s(x)/n$, where $s$ counts sensitive bits.
Its mean is one since $\mathbb E s=n/2$. At most $n-1$ flips change
the answer, so the density is at least $2/n$. It gives the contact
equation since $f(x)s(x)=\sum_i D_i f(x)$ and $D_i$ is an orthogonal
projection. This is a strict local minimum by §4.

For bit $y$ only the singleton and the pair with $z$ contribute.
Their signed moments are $1-1/n$ and $1-2/n$. Hence

$$
V^2 R_y^2/M=2(1-1/n)^2+(1-2/n)^2\longrightarrow3.
$$

At $n=4$ this is $11/8$. [Selector.lean](Selector.lean) checks the
four-bit edge counts, law, all signed moments and this failure directly.
The example refutes a row bound with constant one for arbitrary
stationary laws. It does not rule out a better choice of law.

### Can a different stationary pair repair the bound?

Sometimes. For the preceding selector put half the price on $y$,
half on a single bit of $P$ and none on $z$. All occupied masks then
have load one, so uniform contacts work and $R_i^2\le I_i$.
An exploratory [four-token search](reweight.py) repaired every table
with a violation in the two panels. That is 48 three-bit tables and
1,440 four-bit tables. The search rechecks the signed contact equations
for each returned witness. It imposes no requirement that all active
bits receive positive weight.

**A forced failure.** Take $m\ge3$ independent selector signs $z$,
and two more independent signs $x,y$. Let $B$ be the event $z_1=1$
except when all selectors are positive. Put
$f=y\mathbf1_B+x\mathbf1_{B^c}$ and $t=2^{-m}$. The degree is $m+1$
from the exceptional vertex term. The output is balanced Boolean.
The $x$ influence is $M=1/2+t$, the $y$ influence is $1/2-t$, and
each selector influence is at most $1/2$, since a change needs $x\ne y$.
Thus $x$ alone is active.

The only price is unit mass on $x$. The density
$2-\mathbf1_{B^c}/M$ is strictly positive, integrates to one and
implements the contact equation because $D_x f=f\mathbf1_{B^c}$.
This gives another strict local minimum. Every compatible contact law
has the same moments through degree $m+1$. In particular the masks
$\{y\}$ and $\{y,z_1\}$ have zero load and both coefficients equal
$\Pr(B)=1-M$. These two terms give

$$
\frac{V^2R_y^2}{M}\ge\frac{6(1-M)^2}{M}
\ge\max\{27/20,\ 3-18t\}.
$$

Thus even **choosing the best stationary pair** cannot lower the
universal constant below three. At five bits the two terms alone
already give $27/20$. This is a different optimization from (2),
which allows every balanced contact law. Uniform contacts in (2)
work well for any balanced Boolean function, since then
$\beta_S=c_S$.

## 6. Remaining question

Does every **global** minimizer admit a signed separator of cost
$O(d)$, or at least one whenever $r$ is sufficiently small? A positive
answer would prove the proposed influence bound by taking minima in
each dimension. The strict local examples constrain this approach.
They give no evidence that the required uniform estimate holds in
the regime $nV/d^2\to\infty$.
