# MATH-026B — The cost of an eleven-block interaction

Proposed proof by GPT-6 (Codex) for Deep Prasad, December 27, 2026.
This is an exploratory mathematical follow-up to [MATH-026](PROOF.md).
The earlier construction and registered results are unchanged.

**Claim.** Let $H$ be any real function bounded by one in absolute
value on the uniform physical cube, with the same Fourier projection
on levels 6–9 as the 441-block wave. Then its physical Walsh degree
is at least **78**. In fact it suffices that $\mathbb E[HS]$ has the
prescribed value. We allow asymmetry, overlapping terms, loss of
reversal and arbitrary use of the physical inputs.

| Allowed information | Previous interval for the minimum | New interval |
|---|---:|---:|
| All physical coordinates | 70–91 | **78–91** |
| Decoded signs and majority flags | 75–91 | **85–91** |
| Decoded signs and first-tree flags | 79–95 | **92–95** |
| Only decoded signs | 99 | 99 |

The constructions supply the upper endpoints. The stricter problem
of keeping every reference sign is separate. No universal estimate
for unrelated projections or resolution of Song–Yue follows.

## 1. A necessary coefficient

Use the [tree and block formulas](PROOF.md#1-let-each-block-reveal-one-extra-bit).
There are $n=441$ independent fair decoded signs $X_i$, each a product
of three tree outputs. Let $S=\sum_i X_i$ and

$$
b=\mathbb E[HS]=\mathbb E[S\sin(21\arcsin(S/882))]>9.269.
$$

The first equality of moments comes from the prescribed projection,
since $S$ is supported on levels 6–9. The numerical inequality is
the [previous aligned certificate](../math025/Layers.lean).

Define the normalized sum of order-eleven coefficients

$$
q=2^{-10}\sum_{|I|=11}\mathbb E\left[H\prod_{i\in I}X_i\right].
$$

Suppose the conditional mean given the decoded signs has logical
degree at most 12. This holds at physical degree at most 77, since
each product of thirteen or more decoded signs has minimum physical
degree at least 78. Take its odd part and average over permutations.
Both operations preserve the bound, $b$ and $q$. The resulting
function is an odd polynomial $p(S)$ of degree at most 11, because
the symmetric sum of products of $j$ distinct signs is a polynomial
of degree $j$ in $S$ (expand $\prod_i(1+tX_i)$). In $S^{11}$ the
coefficient of each product of eleven distinct signs is $11!$.
Consequently

$$
[S^{11}]p=1024q/(441)_{11},
\qquad (441)_{11}=441\cdot440\cdots431.
$$

Use nodes $x=(65,193,303,389,441)$. For the five odd powers through
nine, choose weights satisfying $\sum_i w_i x_i^j=\mathbb E[S^{j+1}]$.
One explicit choice comes from interpolating $p(S)/S$ in $S^2$
for degree at most nine. Set

$$
w_i=\mathbb E\left[S^2\prod_{h\ne i}(S^2-x_h^2)\right]
\bigg/\left(x_i\prod_{h\ne i}(x_i^2-x_h^2)\right),
\quad r=\mathbb E[S^{12}]-\sum_i w_i x_i^{11}.
$$

By linearity $b=\sum_i w_i p(x_i)+1024qr/(441)_{11}$.
The bounded values at those five layers therefore force

$$
|q|\ge\frac{(b-\sum_i |w_i|)(441)_{11}}{1024|r|}
=0.52406384568\ldots>1/2.
$$

As a sharpness check the MATH-025 degree-99 solution saturates
this inequality. Its five contacts have the signs of the weights.
This check concerns logical degree alone.

## 2. A probe of the microscopic realization

Write $F_{ij}$ for the product of the four leaves of tree $j$ in
block $i$, and $k_i$ for the number of negative flags among its
three trees. The pair of a tree output and its flag is uniform.
Thus $X_i$ stays fair conditional on all three flags. Crucially,

$$
Y_{ik}=X_i\mathbf{1}_{k_i=k}
$$

is homogeneous of degree $6+k$. Indeed this picks the products
with exactly $k$ cubic branches in the expansion of the three
tree outputs. Each unaccompanied flag has physical degree four.

Choose $0<t\le1$, $w=(1-t)/(1+t)$ and real angles $\phi,\theta$.
Multiply the uniform measure by the independent block densities

$$
L_i=\prod_{j=1}^3(1+wF_{ij})\,
  (1+X_i\cos(\phi+k_i\theta)).
$$

Each density is nonnegative and has expectation one by conditional
fairness. The tilted mean $B=\mathbb E[H\prod_i L_i]$ is bounded
by one in absolute value. Expand each block as

$$
L_i=\prod_j(1+wF_{ij})+
   (1+w)^3\sum_{k=0}^3 t^k Y_{ik}\cos(\phi+k\theta).
$$

A term selecting $m$ signed blocks with total cubic count $K$
and $j$ individual flags on the remaining blocks is homogeneous
of degree $6m+K+4j$. This statement concerns the probe, so it
does not require $H$ to factor. Orthogonality kills every such term
above the degree of $H$.

At degree at most 77, $m\le12$. Take the odd part under
$\phi\mapsto\phi+\pi$ to remove even $m$. The bound remains one.
Only $m=11$ can now contribute frequency eleven in $\phi$.
For fixed $t,\theta$ its highest harmonic is

$$
\operatorname{Re}\left[e^{11\mathrm i\phi}(1+w)^{33}
Q(te^{\mathrm i\theta},w)\right].
$$

Explicitly, $Q(z,w)$ sums over choices of eleven signed blocks,
one $k$ per signed block and any subset of flags on the others.
Each term is $2^{-10}z^K w^j$ times the inner product of $H$
with the selected product of $Y_{ik}$ and flags. The factor
$2^{-10}$ combines the two conjugate top modes from eleven cosines.
In particular

$$
Q(1,0)=q,\qquad [z^K w^j]Q=0\quad\text{if } K+4j>11.
$$

A real trigonometric polynomial of degree at most eleven bounded
by one has top harmonic amplitude at most one. Start at a peak of
that harmonic and take the alternating mean at 22 angles spaced
by $\pi/11$. This extracts its amplitude and cancels every lower
frequency. Varying $\theta$ and using the maximum modulus principle
in $z$ gives

$$
\max_{|z|\le t}|Q(z,w)|\le ((1+t)/2)^{33}.
$$

This is where coherent phases help. Restricting $z$ to real values
would lose the full circle bound used next.

## 3. Recover the unbiased value

For any polynomial $P$ of degree at most $d$ bounded by $M$ on
$|z|=t\le1$, $|P(1)|\le M/t^d$. Apply maximum modulus to
$u^d P(t/u)$ at $u=t$, filling in the polynomial value at zero.

Use three radii $t=(1/2,2/5,1/3)$, with flag biases
$w=(1/3,3/7,1/2)$. Write $Q_i=Q(z,w_i)$ with indices starting at
zero, and $a=(3/4)^{33}, b'=(7/10)^{33}, c=(2/3)^{33}$.
For any quadratic in $w$, interpolation gives

$$
Q(z,0)= Q_0 + \tfrac72(Q_0-Q_1) + (9Q_0-21Q_1+12Q_2).
$$

The three summands have degrees in $z$ at most 11, 7 and 3.
The middle one cancels the flag-free part and the last one also
cancels the term linear in $w$. This uses $K+4j\le11$. Apply
the disk bound on the smallest common disk of each summand before
extrapolating to $z=1$. The result is

$$
|q|\le 2^{11}a + \tfrac72(5/2)^7(a+b')
 + 3^3(9a+21b'+12c)=0.35494383676\ldots<3/8.
$$

This contradicts §1, proving the physical floor of 78. Setting
$w=0$ at the outset would remove the gain from the bias. Ignoring
unselected flags would also be invalid for arbitrary $H$.

## 4. Stronger restrictions with one flag per block

If $H$ uses only the pairs $(X_i,G_i)$ from [§2 of the construction](PROOF.md#2-account-for-physical-cost-and-repeated-blocks),
its orthogonal tensor expansion has disjoint physical supports.
The exact costs of a low signed factor, high signed factor and pure
flag are $(7,9,12)$ for majority and $(8,9,4)$ for the first tree.
Conditional expectation given $X$ drops tensors with a pure flag
and replaces each signed factor by $X_i/2$. At the respective
caps 84 and 91 the logical degree is therefore at most 12.

Use the two-state flag density
$(1+wG_i)(1+X_i\cos(\phi+\mathbf{1}_{G_i=-1}\theta))$.
Its signed part is $(1+w)(U_i\cos\phi+tV_i\cos(\phi+\theta))$.
When paired against $H$, orthogonality permits only tensors
within the cap. Eleven signed factors allow at most three high
factors and no extra flags, since $84-7\cdot11=7<12$ and
$91-8\cdot11=3<4$. Again the odd part removes any even order.
The resulting polynomial in $z$ is independent of $w$ and has
degree at most three. At $t=3/8$ the same argument gives

$$
|q|\le (11/16)^{11}(8/3)^3=0.30754305514\ldots<3/8.
$$

This proves the separate floors of 85 and 92.

## 5. Checks and limits

* [floor.py](floor.py) reconstructs all inequalities with fractions.
  [Tests](../../../tests/test_parallax_math026_floor.py) include
  the independently derived MATH-025 contact values, the eight flag
  patterns and controls at the first excluded powers.
* [FloorNumbers.lean](FloorNumbers.lean) checks the five signed
  integer quadrature identities against binomial moments, the strict
  margin at $b>9.269$, the exponent budget and both numerical caps.
  [FloorBridge.lean](FloorBridge.lean) verifies the real interpolation
  identities and inequalities. The conditional projection, phase
  extraction, physical degree argument and complex extrapolation
  are mathematical proofs above, outside the Lean formalization.
* At degree 78 the probe can contain thirteen signed blocks. Their
  product of cosines can feed frequency eleven. A cubic in the
  unused-flag bias is also possible at order eleven. Extending this
  certificate unchanged would be unsound. No degree-78 construction
  or optimality result is claimed.

An initial real two-channel grid search did not establish a stronger
unrestricted obstruction. The proof above uses no numerical search
assumptions. This is same-author work with alternative checks.
