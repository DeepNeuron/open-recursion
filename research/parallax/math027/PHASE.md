# A physical degree lower bound of 80

We allow arbitrary physical coordinates, overlapping interactions
and asymmetric readouts. Only boundedness and the aligned moment
$b=\mathbb E[HS]>9.269$ from the prescribed band are needed for
the lower bound. We follow the normalization of
[MATH-026B](../math026/FLOOR.md). The previous argument stopped at
77 because thirteen signed factors can enter frequency eleven.

## 1. What information can routing exploit?

Write $X_i$ for the product of three tree signs, $F_{ij}$ for the
product of the four leaves of tree $j$, and $k_i$ for the number
of negative flags in block $i$. The flags are independent fair
signs, independent of $X_i$. A quadratic branch is active for a
positive flag and a cubic branch for a negative one.

For the band and box problem there is a lossless reduction.
Condition on the decoded signs and all flags. In one block the
following sixteen functions form an orthogonal basis for that data.

* The eight products of subsets of the flags have one Walsh mask
  each of degree four times the subset size.
* The eight signed indicators $X_i\mathbf{1}_{F_i=f}$ for patterns
  $f\in\{-1,1\}^3$ are the products choosing the corresponding
  branch in each tree. Each is homogeneous of degree $6+k(f)$.
  The signed masks touch exactly two leaves per tree. They are
  disjoint from the pure flag masks and distinguish branch patterns
  by the tree switches.

The resulting tensor basis is homogeneous. Orthogonal projection
therefore commutes with physical level projection, and conditional
expectation preserves the box. The target $aS$ lies in the retained
space. Averaging permutations of the three trees independently in
each block leaves only $(X_i,k_i)$, eight states, preserving the
degree bound and target. One may also average block permutations
and take the odd part in the signs. This establishes an equivalent
feasibility problem. It does not assert invariance of variance or
the Song–Yue ratio. Losing $k_i$ in favor of the single majority
bit is the further restriction in [ROUTING.md](ROUTING.md).

## 2. Two logical orders

Suppose $D\le79$. Products of fourteen decoded signs have minimum
degree 84, so after conditioning on the decoded signs alone and
odd symmetrization the logical degree is at most 13. Define

$$
q_m=2^{1-m}\sum_{|I|=m}\mathbb E[H\prod_{i\in I}X_i],
\qquad m\in\{11,13\}.
$$

On a layer with sign sum $s$, the sum of the order-$m$ characters
is $K_m(s)=[x^m](1+x)^{(441+s)/2}(1-x)^{(441-s)/2}$.
In the symmetrized readout $p(s)$ its multiplier is
$2^{m-1}q_m/\binom{441}{m}$. Use the five nodes and signed weights
from [the earlier interpolation identity](../math026/FLOOR.md#1-a-necessary-coefficient).
The rule integrates $\mathbb E[Sp(S)]$ exactly through odd degree
nine. The higher two character sums are orthogonal to $S$, so

$$
b=\sum_i w_i p(x_i) - g_{11}q_{11}-g_{13}q_{13},
\quad g_m=\frac{2^{m-1}}{\binom{441}{m}}\sum_i w_i K_m(x_i).
$$

Integer checks give $\sum|w_i|<8.659$, $|g_{11}|<1.166$ and
$|g_{13}|<12$. We will prove $|q_{11}|<0.505$ and
$|q_{13}|<10^{-8}$.

## 3. Separate the extra harmonic

Use $w$ below for a flag bias, distinct from the interpolation
weights. Put $t=(1-w)/(1+w)$ for $0\le w<1$, and take any complex
$z$ with $|z|\le t$. The probed mean is
$B(\phi)=\mathbb E[H\prod_i L_i]$ where

$$
L_i=\prod_{j=1}^3(1+wF_{ij})
 \left[1+X_i\operatorname{Re}\left(e^{\mathrm i\phi}(z/t)^{k_i}\right)\right].
$$

Each density is nonnegative with mean one, so $|B|\le1$.
The signed part of $L_i$ equals

$$
(1+w)^3\sum_{k=0}^3 X_i\mathbf{1}_{k_i=k}
  \operatorname{Re}(e^{\mathrm i\phi}z^k).
$$

This choice permits interior samples directly. Take the odd part
under $\phi\mapsto\phi+\pi$ and write harmonic $m$ as
$\operatorname{Re}(A_m e^{\mathrm i m\phi})$. Both $|A_{11}|$
and $|A_{13}|$ are bounded by one. For each, average the odd
polynomial with alternating signs at $2m$ equally spaced angles
starting at a peak of that harmonic. All frequencies here except
$m$ cancel since the next odd multiple is above 13.

A product selecting $h$ signed blocks with total cubic count $K$
and $j$ unused individual flags is homogeneous of degree
$6h+K+4j$. For $h=13$ there are no unused flags and $K\le1$.
Let $a_0,a_1$ sum the corresponding inner products of $H$ with
the selected products, normalized by $2^{-12}$ and grouped by $K$.
Then $q_{13}=a_0+a_1$ and

$$
A_{13}=(1+w)^{39}(a_0+a_1 z).
$$

Set $z=0$ and let $w$ tend to one to obtain $|a_0|\le2^{-39}$.
At $t=1/32$, difference the samples $z=\pm t$ and divide by $2t$
to get $|a_1|\le32(33/32)^{39}2^{-39}<128\cdot 2^{-39}$.

For $h=11$, group the inner products as above, now normalized by
$2^{-10}$, with weight $z^K w^j$. This gives a real-coefficient
polynomial $Q$ on $K+4j\le13$, with $Q(1,0)=q_{11}$.
Frequency eleven also receives the thirteen-factor terms with one
negative frequency. In a term with one marked cubic branch, the
negative frequency can land on the marked factor or on any of
the other twelve. Thus

$$
A_{11}=(1+w)^{33} Q(z,w)
  +(1+w)^{39}\left[13a_0+(12z+\bar z)a_1\right].
$$

In particular replacing the conjugate contribution by $z$ would
give the wrong phase. For $w\le1/3$, the absolute size of the
entire second summand is at most
$(4/3)^{39}\,13\cdot129/2^{39}<0.001$.
Consequently $|Q(z,w)|\le1.001/(1+w)^{33}$ on these disks.

## 4. A 32-point evaluation rule

Each row $x,y,h,l,c$ in [phase.txt](phase.txt) gives a measurement
at $z=(x+\mathrm i y)/10^6$, $w=h/1000$. Select the real component
for $l=0$ or imaginary component for $l=1$, multiply by
$\lambda=c/10^{100}$ and sum. Denote this real-linear rule by $R$.
All 32 samples obey the disk and bias restrictions. Integer arithmetic
verifies, on each of the 32 allowed monomials,

$$
|R(z^K w^j)-\mathbf 1_{j=0}|<10^{-90},
\qquad \sum_r |\lambda_r|(1+w_r)^{-33}<0.504.
$$

Every unnormalized inner product in $Q$ is bounded by one.
There are at most $441^{11}$ signed block choices, $4^{11}$
count assignments and $1324^3$ choices of at most three unused
flags (pad a sorted list with blanks). Hence the coefficient
one-norm is below $10^{48}$. The total measurement error is
below $10^{-42}$. We obtain

$$
|q_{11}|<1.001\cdot0.504+10^{-42}<0.505,\qquad
|q_{13}|\le129/2^{39}<10^{-8}.
$$

The five-node rule now gives
$b<8.659+1.166\cdot0.505+12\cdot10^{-8}=9.24783012$,
contradicting $b>9.269$. This proves the lower bound.

## 5. Limits and reproducibility

The sample locations came from a linear program over real and
imaginary evaluations, followed by solving the selected moment
equations over rationals and rounding. Only the explicit final
rule is needed. At cap 80 the polynomial gains a $z^{14}$ term
and the thirteen-block contribution permits two cubic branches.
The same numerical grid search at that cap gave weights too large
for this argument. No feasibility conclusion follows.

[phase.py](phase.py) uses binomial coefficients for the layer
values. [Phase.lean](Phase.lean) uses their three-term recurrence
and verifies the disk inequalities, all monomial residuals, an
upward-rounded bound on the rule cost, the leakage bounds and the
degree arithmetic. The reduction and harmonic extraction above
remain written proofs. This obstruction uses the prescribed
signal and cannot settle a universal influence conjecture.
