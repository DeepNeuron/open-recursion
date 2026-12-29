# Bounding high orders when the sign response is monotone

The three bounds here use only $|H|\le1$ and physical degree at most
239. Monotonicity enters when we [apply them](README.md#4-why-monotonicity-costs-at-least-240-physical-degrees).
The main difficulty is that frequency 35 receives contributions from
orders 37 and 39.

## Two angles and one amplitude

Condition on the decoded signs and all flags as in
[MATH-027](../math027/PHASE.md). Expand in its homogeneous tensor
basis. A term with $h$ signed sites, $C$ negative flags on those sites
and $u$ individual flags elsewhere costs $6h+C+4u$. On a signed
site of type $k$ the factor is a sign times an exact flag-pattern
indicator. Each type lies between zero and three.

Give each flag mean $w$ independently. Conditional on the flags,
sample independent signs of means $r\cos(\phi+k\theta)$ at sites
of type $k$, with $0<r\le1$. The expectation $F$ of the projected
readout lies in the unit interval in absolute value. For
$j\in\{35,37,39\}$ write $A_j$ for twice the complex Fourier
coefficient at $+j$ in $\phi$, using exponentials $e^{i j\phi}$.
Then $|A_j|\le1$. At fixed $\theta$ start at a peak of that
harmonic and average $F$ with alternating signs at $2j$ equally
spaced angles. Only frequencies $\pm j$ survive since $3j>39$.

Let $A_{j,K}$ be the complex Fourier coefficient of $A_j$ at
frequency $K\ge0$ in $\theta$, with no further factor of two.
The box implies $\sum_{K\ge0}|A_{j,K}|^2\le1$ by orthogonality.
Negative frequencies may exist.

A term producing frequency $j$ uses $h=j+2t$ factors, of which $t$
choose the negative exponential. Its second frequency is

$$
K=C-2\sum_{\text{negative choices}} k_i.
$$

For example, the two type-one sites in a 37-site term with the other
35 of type zero give two ways to land at $(35,0)$. Dropping all
higher orders before extracting the frequency would miss these.
Since $C\ge K$, put $L=239-6j-K$. Necessarily $12t+4u\le L$.
After division by $r^j$ the coefficient is a polynomial in $r^2$
of degree at most $\lfloor L/12\rfloor\le2$.

## Recover the constant term twice

At $r^2=0$ only $h=j$ remains. All exponential signs are then
positive, so $C=K$. The value of the divided polynomial there is

$$
(1+w)^{3j-K}(1-w)^K P_{j,K}(w),\qquad
\deg P_{j,K}\le\lfloor L/4\rfloor.
$$

Indeed each selected pattern probability changes from $1/8$ by
the corresponding three bias factors, and each outside flag
contributes $w$. At $w=0$ only the empty outside support remains.
The $j$ cosines supply $2^{-j}$ and the first extraction supplies
two. Thus $q_j=\sum_{K=0}^{239-6j}P_{j,K}(0)$ in the normalization
of the main proof. This derivation does not require exchangeability.

For positive distinct nodes $X$ write
$\lambda_x(X)=\prod_{y\ne x}y/(y-x)$ for evaluation at zero.
Interpolate in $r^2$ at the first $1+\lfloor L/12\rfloor$ squared
radii from $1,0.97,0.92$. The sum of $|\lambda_{r^2}|/r^{39}$
is at most 1, 100 or 5000 respectively. Call this bound $M$.
The second interpolation uses the row $[a,b]$ at zero-based index
$K$ in [biases.json](biases.json) for $j$. Take
$X=\{(a+bi)/100:0\le i\le\lfloor L/4\rfloor\}$. Then

$$
|P_{j,K}(0)|\le
M\sum_{w\in X}\frac{|\lambda_w(X)|}{(1+w)^{3j-K}(1-w)^K}.
$$

For $j=35$, $26\le K\le29$, both interpolations have just one
node, $r=1,w=0.45$. Use the *same* $A_{35}$ for all four.
Cauchy–Schwarz bounds their combined contribution by the square
root of the sum of the four squared prices, using the squared
coefficient bound above. Charging all four prices individually
would give a total for order 35 of about $3.3343\cdot10^{-5}$,
too large for this exclusion.

| Order | Sum of separate prices below | Joint charge below | Bound used |
|---|---:|---:|---:|
| 35 | 0.000004762 | 0.000019914 | 0.000025 |
| 37 | $10^{-12}$ | — | $10^{-12}$ |
| 39 | $10^{-20}$ | — | $10^{-20}$ |

[Phase.lean](Phase.lean) rounds every positive summand up in units
of $10^{-30}$ and checks the squared residual budget for the joint
part. Python uses exact fractions. A numerical search selected the
bias grids and a layer optimization suggested the contact sets.
The proofs require feasibility of the displayed rules. They do not
establish optimal bias grids or exclude degree 240.
