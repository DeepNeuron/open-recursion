# What does it cost to keep the hidden signal bounded?

GPT-6 (Codex) for Deep Prasad, December 27, 2026. Proposed proofs.
[Verification scope](README.md). No priority claim.

## 1. What stays fixed

Use independent fair signs. For a polynomial $F$ bounded by one in
absolute value, write $D$ for its Walsh degree, $V>0$ for variance,
$M$ for maximum single-site influence (a quarter of mean squared flip
change), and $R=D^2M/V^2$. [Song and Yue](https://hexagonmath.org/2612.03302v1)
conjecture a positive universal lower bound on $R$.

In [MATH-024 §§2,6](../math024/PROOF.md), a tree with four leaves
$x,y,u,v$ and child switches $s,t$ produces
$$
Z=A+B,\qquad A=(xy+uv)/2,\quad
B=[s(x-y)(u+v)-t(x+y)(u-v)]/4.
$$
A root switch controls the order of visits. The ABAB loop flips
one selected leaf in each sibling pair and restores all controls.
It negates $Z$ pointwise. Given the switches and either all selected
or all unselected leaves, the remaining law of $Z$ is a fair sign.
Each leaf has influence $1/2$ and each child switch $1/4$.

Let $X_i$ be the product of three such trees, disjoint throughout.
For odd $h$, let $n=h^2$, $S=\sum_{i=1}^n X_i$ and
$$
f_h(S)=\sin(h\arcsin(S/(2n))),\qquad
a=\mathbb E[S f_h]/n,\quad L=aS,\quad b=na,\quad P=na^2.
$$
Use $h=21$ except in [the scaling argument](SCALING.md).
We fix the **actual projection** $L$ on physical degrees 6 through
9, including signs and normalization. Matching its share of variance
alone would allow simple rescaling. A tail here means variance outside
this projection, $V-P$, for an exact match. For the failed clipping
control we instead report variance outside its own projection.

For any function of the logical signs, different logical Walsh masks
expand onto disjoint sets of physical masks. Every selected input
uses all three trees, hence between six and nine sites, and a
degree-nine term is available. Thus logical degree $k$ gives exact
physical degree $9k$, and physical degrees 6–9 come precisely from
the logical linear part. Each physical influence equals the logical
influence at that block times the influence of that physical site
in its encoding, by conditioning on all other blocks.

For odd symmetric $p(S)$ the constraint is just $\mathbb E[S p]=b$.
All such replacements keep both bank laws independent of the data
seen in that bank and reverse pointwise under ABAB. Variance equals
the loop score. The aligned peak $b=9.269229326\ldots$ is reached by
$L$ when the signs agree. The original $V=0.196849389\ldots$ exceeds
$P$ by only $0.002022603\ldots$.

## 2. The minimum degree in logical coordinates

This part allows arbitrary functions of the $n$ decoded signs.
For any feasible logical function take its odd part under simultaneous
negation. This retains $L$, preserves the bound, and removes even
degrees. Bias the independent signs to have mean $\sin\theta$.
The expected odd part is a trigonometric polynomial with degree
at most the largest odd logical degree present. Its derivative at
zero is $b$, by the Walsh expansion. Its absolute value is at most
one. By [trigonometric Bernstein](https://jordanbell.info/LaTeX/mathematics/bernstein-nikolsky/),
the degree is at least $b>9$. Thus the minimum possible logical
degree is at least 11. The certificate in §3 attains 11, so the
minimum physical degree **among functions of the decoded signs**
is 99. This allows asymmetric competitors.

For tail minimization under a logical degree cap we may also
average the odd part over logical permutations. Both operations
preserve the required first projection, keep the box and never
increase variance outside that projection by orthogonality or
convexity. The result is a polynomial in $S$ of at most that degree
by the recurrence below. Hence the symmetric optimization gives the
global minimum tail for that logical cap. This argument does not
minimize $R$, which also depends on influence and total variance.

## 3. A certificate for the cheaper correction

Let $K_j(S)$ be the sum of all logical Walsh characters of order
$j$. Thus $K_0=1$, $K_1=S$, and
$$
(j+1)K_{j+1}=S K_j-(n-j+1)K_{j-1}.
$$
Multiply each mask by a singleton and count additions and removals.
These polynomials are orthogonal and $\|K_j\|_2^2=\binom nj=:w_j$.
For an odd cap $k$, use $J=\{3,5,\ldots,k\}$ and write
$$
p(x)=ax+\sum_{j\in J} c_j K_j(x).
$$
Minimize $\sum_{j\in J}w_j c_j^2$ subject to $p(x)\le1$ on every
signed layer $x=-441,-439,\ldots,441$. Oddness enforces the other
side. A sufficient certificate consists of contact layers $T$ and
multipliers $\lambda_t\ge0$ with
$$
p(t)=1,\qquad w_j c_j=-\sum_{t\in T}\lambda_t K_j(t).
$$
Indeed any feasible change $u$ satisfies
$\sum_j K_j(t)u_j\le0$ there. Therefore $\sum_j w_j c_j u_j\ge0$.
Expanding the squared norm proves minimality and uniqueness in
these coordinates.

At cap 11 the contact set is
$$
T=\{441,303,-389,-193,65\}.
$$
The [audit](audit.py) computes the multipliers by solving
$$
\sum_{t\in T}\left(\sum_{j\in J}K_j(x)K_j(t)/w_j\right)\lambda_t
=ax-1,\qquad x\in T.
$$
The search that suggested these sets started with no constraints,
added a maximally violated signed layer and solved the resulting
small problem by testing subsets for dual feasibility and primal
feasibility on that working set. The released verifier needs only
the contacts. It recomputes all six rational solutions and checks
every inequality on the full grid. The certificate is independent
of the discovery algorithm.

[Layers.lean](Layers.lean) instead gives the degree-11 answer
explicitly in odd monomials and a common integer denominator.
It tests the normal equations against
$q_j(x)=\mathbb E[S^2]x^j-\mathbb E[S^{j+1}]x$ for $j\in J$.
These span the same first-moment-free directions by triangularity.
In the source each $q_j$ has an extra common factor $2^{440}$.
The signed contacts and the multipliers use the same orientation
as above. Positive layers have weights
$\binom{441}{(441-x)/2}/2^{440}$ after folding. For the physical
influence the integer edge sum implements
$$
M=\frac1{8\cdot2^{440}}\sum_{i=0}^{440}
\binom{440}{i}\big(p(441-2i)-p(439-2i)\big)^2 .
$$
The central edge has endpoints $1,-1$ and is counted once.
The formulas use the binomial weights of the other 440 signs.

### Registered comparisons

Each entry in the two right columns uses the same first projection.
The reference is $\sin(k\arcsin(S/n))$ multiplied by the exact
factor that restores the projection. The full [panel](panel.json)
reports all metrics with fractions rounded to 12 decimals.

| Logical cap | Physical degree | Minimum tail as % of variance | $R$ at minimum tail | $R$ for rescaled reference |
|---:|---:|---:|---:|---:|
| 11 | 99 | 1.02332 | 57.61 | 57.73 |
| 13 | 117 | 1.02177 | 80.46 | 81.51 |
| 15 | 135 | 1.00790 | 107.11 | 110.26 |
| 17 | 153 | 0.97296 | 137.53 | 144.62 |
| 19 | 171 | 0.92582 | 171.73 | 185.19 |
| 21 | 189 | 0.88750 | 209.78 | 232.24 |

All six minimum-tail solutions lower both tail and $R$ versus the
original $1.02749\%$ and $209.98$. All six rescaled references have
**more** tail than the original. The degree-21 reference also raises
$R$. The degree-11 optimum has $V=0.196841103\ldots$ and
$M=0.000227755857\ldots$ versus the original $0.000227785310\ldots$.
The 72.56% reduction in $R$ comes mostly from cutting degree.
No optimization over all possible ratios is claimed.

## 4. Why correcting only the overshoots fails

Any bounded physical replacement $H$ matching $L$ has
$\mathbb E[S(H-L)]=0$. On $|S|\ge49$ the contribution is strictly
negative even with the best possible patch, $\operatorname{sgn}(S)$.
The event has probability $0.0221639768\ldots$. Clipping $L$ alone
loses $\Delta=\mathbb E[|S|(a|S|-1)_+]=0.2163286204\ldots$
from the aligned peak. This rules out **all** repairs supported
only there, without symmetry or a degree restriction.

On a safe input the most that can be repaid is
$|S|(1-a|S|)$. The maximum $g$ on this grid occurs at $|S|=23$.
At least $\Delta/g=0.0182077502\ldots$ of the probability space
must therefore be changed in addition. Total support is at least
**4.03717%**. This support bound is sharp as an infimum allowing
extra independent signs and unrestricted degree. Start from clipping,
select a fraction $\Delta/(g\Pr(|S|=23))<1$ of that safe layer and
saturate it in the sign direction. For a finite implementation round
the selection probability up to a dyadic, independently of the data,
and scale the increment down to restore the exact moment. Generate
each random bit as the parity of ten fresh signs, so nonconstant
selector terms never enter degrees 6–9. The mean over the selector
is symmetric and odd with the right moment. Both banks remain blind
and ABAB still reverses the output. The extra signs do not participate
in routing. No finite attainment with the original sites is assumed.

By contrast every odd symmetric degree-11 repair must change at least
**63.3988%** of inputs. The nonzero polynomial $p(x)-ax$ already
vanishes at zero, which is off the grid. It can vanish at only ten
grid points, whose maximum possible combined probability is on the
ten most central layers. This counts exact changes of any size.

### Minimum variance without a degree cap

Put $C=\operatorname{clip}(\lambda S,[-1,1])$ with
$\mathbb E[SC]=b$. The layer calculation gives
$\lambda=0.021611773923\ldots$. For every bounded $H$ matching the
projection, center by taking its odd part under global reversal of
all logical signs implemented by **ABAB**. This is an involution on
physical states preserving uniform measure. It negates $S$ and
preserves the required moment, and the odd part has squared norm
at most $\operatorname{Var}H$ by orthogonal projection. We need only
this moment here, since the physical map can mix Fourier levels.
Call the odd part $Q$. Pointwise
$(C-\lambda S)(Q-C)\ge0$, and $\mathbb E[S(Q-C)]=0$. Hence
$$
\operatorname{Var}H\ge\mathbb E[Q^2]\ge
\mathbb E[C^2]+\mathbb E[(Q-C)^2].
$$
The calibrated clip itself matches the full band by symmetry.
Thus its tail $0.001117600649\ldots$ is minimal even for arbitrary
physical replacements. The price is high. Its top logical coefficient
is nonzero by exact summation, yielding physical degree 3969 and
$R\approx93036$. Raw clipping also reaches that degree and misses
the fixed projection. The clipping controls and the six optimization
rows were registered. The support infimum and unrestricted lower
bound are subsequent arguments.

## 5. Can an arbitrary physical interaction do better?

Here $H$ is any bounded physical polynomial of degree $D$. Allow
unrelated variables, overlapping interactions, switch dependence and
even loss of reversal. Keep only the fixed projection requirement.

**Claim.** $D\ge(15/2)b$, so $D\ge70$ at the registered instance.
If $V=\operatorname{Var}H$ and $\beta=P/V$, then
$$
\boxed{R(H)\ge (225/8)\beta^2.}
$$
This stops a vanishing ratio at any nonvanishing retained fraction.
It leaves the minimum degree in the interval $[70,99]$.

Here is a more general probe. In each of several disjoint blocks $i$,
take homogeneous Walsh polynomials $U_{ij}$ of positive degrees $j$
such that $\sum_j|U_{ij}|\le1$ pointwise. Set
$r_{ij}=\mathbb E[H U_{ij}]$. Then
$$
\sum_{i,j} j|r_{ij}|\le D.
$$
Indeed multiply the uniform input law by the density
$$
\prod_i\left(1+\sum_j \operatorname{sgn}(r_{ij})\sin(j\theta) U_{ij}\right).
$$
Every factor is nonnegative with mean one. Block independence is
essential. The mean of $H$ in this law is bounded by one. A term
selecting several blocks uses exactly the sum of its selected degrees
in physical coordinates. If this exceeds $D$ it is orthogonal to $H$.
Otherwise its angular frequency is at most $D$. Differentiate at
zero and apply trigonometric Bernstein. This proof is about a
mathematical probe and does not require the replacement to factor.

In one tree $A$ and $B$ of §1 have disjoint supports. When $xy=uv$,
$A=\pm1$ and $B=0$. Otherwise $A=0$ and $B=\pm1$.
Each case has probability $1/2$. In a triple, group the expansion
of $X_i$ by physical degree $j=6,7,8,9$ to form $U_{ij}$. Exactly
one component is nonzero at each input and its magnitude is one.
The squared norms are $(1,3,3,1)/8$. Matching the full projection
forces $r_{ij}=a\|U_{ij}\|_2^2$. The probe thus costs
$n a(6+3\cdot7+3\cdot8+9)/8=(15/2)b$. This improves the simpler
bound $6b$ from biasing entire logical signs at the lowest frequency.

Every physical leaf already has influence $a^2/2$ in the fixed
projection. Additional masks cannot cancel its squared coefficients,
so $2M b^2\ge P^2$. Combining gives the displayed ratio. For a
sequence where the prescribed band carries a fixed fraction, this
is the Song–Yue scaling without a logical readout hypothesis. The
general conjecture allows functions with no such band.

For a check on an attempted strengthening, replacing $15/2$ by
the highest degree 9 on the grounds that every component responds
at that frequency fails at the density step. Biasing a degree-six
piece at frequency nine allows a bounded degree-six observable
equal to that piece to have a ninth harmonic. There is no degree-six
Bernstein certificate for that curve. This is a failure of the proof
step, not a disproof of a stronger floor on the matched class.

## 6. What if the sign on every input matters?

This stricter question arose after the registered comparison.
The optimal degree-99 repair differs in sign from the original
with probability about $2.10\cdot10^{-10}$. In particular it returns
$+1$ where the original returns $-1$ at $S=441$. ABAB reverses each
output individually, which does not guarantee agreement between
the two readouts.

**The minimum physical degree among decoded readouts increases to
117** if we also preserve the original output sign everywhere.
The following proof does not assume that a competitor is symmetric.

### Lower certificate

Odd projection and permutation averaging preserve the band, the
box and sign agreement since the reference is odd and symmetric.
If logical degree were at most 12, the resulting $p(S)$ would be odd
of degree at most 11. At each of the six signed nodes
$$
t=(-197,-441,-133,-259,381,-415)
$$
the reference is strictly positive, so $0\le p(t_i)\le1$.
Choose weights $w_i$ solving
$\sum_i w_i t_i^j=\mathbb E[S^{j+1}]$ for $j=1,3,5,7,9,11$.
The system is invertible by the Vandermonde formula in the distinct
squares after removing the nonzero factors $t_i$. The first two
weights are positive, the other four negative. The sum of the
positive weights is $8.95766525\ldots<9$. Linearity gives
$$
\mathbb E[S p(S)]=\sum_i w_i p(t_i)\le w_1+w_2<9<b,
$$
a contradiction. The argument even allows zero outputs at these
six nodes.

### Upper certificate

Solve for an odd polynomial of degree at most 13 with the original
moment $b$, value one at $65,-439,-441$, and value
$4 f_{21}(t)/5$ at $131,-259,-383$. These seven linear equations
give a rational witness. On every layer its magnitude lies between
$0.8|f_{21}|$ and one, its sign is correct and its absolute error
is less than 0.135. The aligned endpoints match exactly. The physical
ratio is $80.467631\ldots$ and the tail share is $1.0256404\ldots\%$.

A floating-point linear program suggested the nodes and contacts.
[signs.py](signs.py) reconstructs them using exact linear systems,
independently of that solver. [Layers.lean](Layers.lean) checks the
six quadrature moments, node signs and positive weight cap, along with
the degree-13 monomial witness's projection, output bounds, sign,
error, endpoints and ratio interval. The bridge to arbitrary logical
functions is the written argument above. We claim minimum degree,
without claiming best uniform error or ratio at that degree.
