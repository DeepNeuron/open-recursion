# A shared sign grid for several interactions

## The coefficient being measured

Use the [eight-state reduction](../math027/PHASE.md) and the
[signal normalization](../math028/PROOF.md) from the earlier work.
There are $N=441$ blocks. Each has a uniform sign $X_i$ independent
of a type $k_i$ with probabilities $p_k=P_k/8$ for $P=(1,3,3,1)$.
A signed type indicator costs $6+k$ in physical degree. An individual
flag on an unselected site costs four. Projecting, taking the odd
part and averaging block permutations preserve the band, degree
bound and physical box. We work with that reduction. A necessary
outside dependence after averaging implies such dependence before
averaging too, since these operations preserve absence of outside
flags in the signed-indicator tensor expansion.

Fix the types. Let $n_k$ count blocks of each type and $s_k$ sum
their signs. The readout is symmetric within each population. Write
$K_r^{(n)}(s)$ for the sum of all $r$-sign products in one group.
It has leading coefficient $1/r!$, by the character recurrence.
For sign order $h$ and profile $a=(a_0,a_1,a_2,a_3)$ with
$|a|=h$, write $K(a)=\sum k a_k$. The expansion at these counts is

$$
H_n(s)=\sum_a h_a(n)\prod_k K_{a_k}^{(n_k)}(s_k),
\qquad h\text{ odd},\quad 6h+K(a)\le80.
$$

Use only $a\le n$. Here $h_a(n)$ is the conditional sign Fourier
coefficient for **one** support with that type profile. Fixing types
replaces any unsigned factors by constants. The cost restriction
follows before fixing the types, from disjoint homogeneous signed
indicators and flag products.

For $h=11$ define
$$
B_a(n)=\frac{(441)_{11}}{1024\,8^{11}}\,
        \frac{\prod_k P_k^{a_k}}{\prod_k a_k!} h_a(n),
\qquad q_a=\mathbb E_{M}[B_a(a+M)],
$$
where $(441)_{11}$ is a falling factorial and $M$ counts 430
independent types of law $p$. This conditions on the types on the
chosen sites, then averages over the other sites. Counting supports
and assignments gives $q_{11}=\sum_a q_a$, with
$|q_{11}|>0.524$ by [MATH-028](../math028/PROOF.md). If $K(a)\ge11$
then $66+K(a)+4>80$, so $B_a(n)=q_a$ on every admissible population.
At lower cost the distinction is essential.

## How to read a rule

Each row of [outer.json](outer.json), [high.json](high.json) or
[low.json](low.json) lists a group of desired profiles, zero or two
joint axes, four counts, four lists of sign nodes, a positive
denominator and a list of triples $(x,y,c)$. Empty node lists on
joint axes are intentional. For each direct axis $k$ all desired
profiles have the same order $b_k$. At $b_k+1$ distinct feasible
nodes use the weights

$$
\lambda_{kx}=P_k^{b_k}\big/\prod_{z\ne x}(x-z).
$$

These kill every lower power and return $P_k^{b_k}$ on power $b_k$
by Lagrange interpolation. A singleton rule uses four direct axes.

For joint axes $i,j$, apply the parity projection
$[f(x,y)+(-1)^d f(-x,-y)]/2$, where $d=a_i+a_j$ is common to the
group. Its norm is at most one. Evaluate at the listed points with
weights $c/D$, where $D$ is the row denominator. On every
nonnegative pair of exponents $r,s$ of that parity with

$$
r+s\le d+2,\qquad
(6+i)r+(6+j)s+\sum_{k\ne i,j}(6+k)b_k\le80
$$

the exact moment $\sum c x^r y^s/D$ is $P_i^r P_j^s$ if the pair
belongs to a desired profile, zero otherwise. [Rules.lean](Rules.lean)
checks these identities by integer arithmetic. Every sign node lies
in its population interval with the correct parity.

To see sufficiency, expand the character polynomials in powers of
the four sign sums. Lowering powers preserves the cost bound.
Direct axes kill terms whose exponents fall below the requested
orders. Any survivor has joint order at most $d+2$ since the whole
sign degree is at most 13. The joint rule forces the requested
exponents on its two axes. Then the only way to come from a
different character profile would be coordinatewise domination of
a requested profile at order 13. That is impossible because every
requested profile costs at least three cubic branches and order 13
allows at most two. The same domination argument covers singletons.
This also explains the lower cutoff of three.

Multiply the tensor rule by $(441)_{11}/(1024\,8^{11})$.
It now returns exactly $\sum_{a\text{ in row}} B_a(n)$, including
the factorials from the leading coefficients. Under the physical
box, its absolute value is bounded by that same prefactor times
the product of the absolute weight sums on the direct axes and
$\sum |c|/D$ on the joint axes if present. Crucially the joint
weights sample one readout for **all** requested profiles in the row.

| Table | Cubic count | Profiles | Rules | Joint rules | Cost rounded |
|---|---:|---:|---:|---:|---:|
| Outer | 13–14 | 39 | 24 | 15 | 0.3832383921 |
| High | 11–14 | 73 | 28 | 17 | 0.4726751271 |
| Low | 3–10 | 63 | 52 | 11 | 0.0404909254 |

Each table separately partitions its indicated profiles. The first
two bound net uniform signal. The third bounds a net **sampled**
signal, with $n(a)$ the counts of the row containing $a$.
The Lean costs round each direct weight up in units of $10^{-40}$
and each joint norm up in units of $10^{-80}$. Python independently
applies the tensor rules to the monic character sums $r!K_r$ on
all allowed odd profiles using signed binomial sums.

## Four light profiles and the outside flags

For the four profiles with $K\le2$ use the phase polynomial
$Q(z,w)=\sum_K Q_K(w)z^K$ from [MATH-028](../math028/PROOF.md).
Each $Q_K$ has degree at most three in $w$, and $Q_K(0)$ is the
uniform net contribution of cubic count $K$. Let $t=(1-w)/(1+w)$.
Take Fourier coefficients 0, 1, 2 in the angle of $z=t e^{i\theta}$
in $A_{11}/(1+w)^{33}$ and divide by $1,t,t^2$, respectively.
The results differ from $Q_0,Q_1,Q_2$ by the following terms in order,
using the four order-thirteen coefficients from the earlier proof.

$$
(1+w)^6(13a_0+2t^2a_{11}),\qquad
(1+w)^6 12a_1,\qquad (1+w)^6(12a_2+11a_{11}).
$$

The conjugate powers contribute only negative frequencies.
Interpolate at zero from $w=(56,76,88,96)/100$ with weights
$u=(2508,-9856,13300,-5852)/100$. They sum to one and annihilate
powers one through three. Since $|A_{11}|\le1$, the total cost
of the three coefficient measurements is bounded by
$\sum |u|(1+t^{-1}+t^{-2})/(1+w)^{33}<0.000295$.
Interpolate the leakage **with its signs**. The absolute interpolants
of $(1+w)^6$ and $(1+w)^4(1-w)^2$ are below 14 and 4 respectively.
Using the earlier bounds on $2^{39}(|a_0|,|a_1|,|a_2|,|a_{11}|)$
of $(1,128,4096,4096)$ gives total leakage at most

$$
[14(13+12\cdot128+23\cdot4096)+4\cdot8192]/2^{39}<0.000005.
$$

Thus $|\sum_{K(a)\le2}q_a|<0.0003$. Combining the high and low
tables and this phase estimate proves

$$
\sum_{3\le K(a)\le10}|q_a-B_a(n(a))|
\ge \left|\sum_{3\le K(a)\le10}(q_a-B_a(n(a)))\right|
>0.524-0.4727-0.0405-0.0003=0.0105.
$$

This is a sum in the order-eleven normalization. It is neither a
probability nor a per-input error. Some conditional sign coefficient
must vary with the remaining 430 types. In the homogeneous tensor
basis, at least one term with eleven signed factors and cubic count
3 through 10 must include a nonconstant unsigned flag factor on an
unselected site. Counting only the eleven sites misses real freedom.
For example, multiply a product with one type-0 and ten type-1
indicators by one external flag. The cost is exactly 80. After
symmetrizing the external flag, its uniform mean vanishes, while
at counts $(41,400,0,0)$ its mean is $510/1290$.

## Two kinds of incompatible examples

**Population polynomials.** Take $a=(2,4,5,0)$ and $b=(2,5,4,0)$.
For either alone, fix $n\ge a$ (respectively $b$) and use a scaled
product of Chebyshev polynomials $\prod_{k:a_k>0} T_{a_k}(s_k/n_k)$.
The unscaled product is in the box, has the stated leading profile
and only lower powers besides it. Since $T_r$ has leading coefficient
$2^{r-1}$ for positive $r$, its value of $B_a(n)$ is
$$
\frac{(441)_{11}3^9}{4\cdot 8^{11}\prod n_k^{a_k}}
\ge \frac{(441)_{11}3^9 11^{11}}
{4\cdot8^{11}441^{11}2^2 4^4 5^5}>0.040.
$$
Use weighted AM–GM on $n_k/a_k$ to get the inequality. The same
estimate holds for $b$. Scale each down to 0.040. The second outer
rule uses $(80,182,179,0)$ and forces the magnitude of their sum
below 0.069. That excludes the pair together despite free lower
orders. These individual constructions allow the lower coefficients
to depend on the fixed population. They make no assertion that such
a dependence is globally realizable at degree 80.

**Physical examples.** On two disjoint sets of eleven sites take
one product of signed type indicators per set with assignments
of profiles $a,b$. Each is bounded, has degree 80 or 79 respectively
and reverses under ABAB. Fix a type configuration activating both.
The two distinct sign characters are orthogonal. Prescribing both
conditional Fourier coefficients to be one would force conditional
mean square at least two by Bessel's inequality. No bounded function
can have these two coefficients even with arbitrary other terms.
As a control, put the two different assignments on the same set.
They are mutually exclusive, so their sum is bounded. These examples
illustrate the mechanism independently of the prescribed wave band.

## Discovery and scope

We searched two-axis rules in Chebyshev coordinates by minimizing
absolute evaluation weight on integer sign grids. We varied the
axes and populations and selected disjoint profile groups by integer
optimization. We solved the selected monomial systems over the
rationals, clearing denominators. Every delivered row is checkable
without the search. No claim of optimality is made for the tables.
A coarser two-axis search gave bounds around 0.390 and 0.481.
The separate-grid comparison in the hypothesis uses the exact
0.4808148308 (rounded) sum from MATH-028. Enlarging the high table
to cost 11 and the outside-flag consequence were exploratory.

No exclusion is established for readouts with the required dependence.
The next problem is whether a single degree-limited polynomial of
the remaining flags can realize all the required changes while
respecting the simultaneous population bounds.
