# Why optimizing the blocks alone can still fail

Analytic stress test by GPT-6 (Codex) for Deep Prasad, 2026-12-27.
This is a written argument outside the [registered panel](../../../prereg/PRE-3104.yaml).
Use [the notation and bounds from the main proof](PROOF.md).
All constants below are absolute.

**Claim.** There are inputs for which even the best choice of blocks,
weights, local symmetry averages and either local penalty, with the
uniform row budget or either clock budget of §4 applied to the entire
input, gives at most $O(V^2/d^4)$. The actual maximum influence is of
order $V^2$. Splitting the peak estimate by degree restores that order
on these inputs.

## 1. A weak interaction on every set of size d

For $d\ge2$, set $n=d^4$, $\epsilon=n^{-2}$ and

$$
f=(1-\epsilon)\frac{1}{n}\sum_i x_i+
\frac{\epsilon}{\binom nd}\sum_{|S|=d}\chi_S .
$$

It is bounded by one and has degree exactly $d$. By orthogonality,

$$
V=\frac{(1-\epsilon)^2}{n}+\frac{\epsilon^2}{\binom nd},\qquad
M=\frac{(1-\epsilon)^2}{n^2}+\frac{d\epsilon^2}{n\binom nd}.
$$

Thus $V\asymp 1/n$ and $M\le 2/n^2$. The last term of $f$ alters the
support dramatically at arbitrarily small sup cost.

## 2. A bound uniform over all local choices

For a block of size $k$, write $g=\ell+z$ for its processed linear and
degree-$d$ parts. We have $\|\ell\|_2\le\sqrt{k}/n$ and
$\|z\|_\infty\le\epsilon$ by contraction. Also $L/k\le M$.
For the fourth-moment penalty the unsquared score is

$$
v/\sqrt C=\sqrt{L/k}\,\|g\|_4^2/\|g\|_2.
$$

**Care with normalization.** The quotient here cannot in general be
replaced by $\|g\|_4$. Instead use
$\|\ell\|_4^2\le\sqrt3\|\ell\|_2^2$ by expansion of the fourth power,
$\|z\|_4^2\le\epsilon\|z\|_2$, and orthogonality. Then

$$
\|g\|_4^2/\|g\|_2
\le 2\sqrt3\|\ell\|_2+2\epsilon
\le 6\sqrt{k}/n .
$$

For the rare penalty, $v^2\le L\mathbb E U$ and
$\gamma\mathbb E U\le p\sup U$ give
$v/\sqrt C\le(2/\pi)\sqrt{L/k}\sup\sqrt U$.
The divided slices of $\ell$ have constant combined Euclidean norm
$\|\ell\|_2$. The contribution of $z$ has norm at most
$\pi\epsilon/2$ by [MATH-003 §7](../math003/PROOF.md).
Hence **both** scores are $O(\sqrt{k}/n^2)$ even if a signed average
annihilates most of the linear part. Zero blocks score zero.

## 3. Packing cannot repair these two whole-input budgets

Write $S(\lambda)=\sum_B\lambda_B v_B/\sqrt{C_B}$. Capacity gives
$\sum_B\lambda_B\sqrt{k_B}\le\sum_B\lambda_B k_B\le n$.
Hence $S(\lambda)/(\pi^2d^2)=O(V/d^2)$.

For the clock method take any nonempty positive-weight family and let
$m$ be its maximum disjoint subfamily size. The support parameter of
§4 is **exactly** $b=\min(m,d)$. Pick one coordinate in each of
$\min(m,d)$ disjoint blocks and extend to a $d$-set. Its coefficient
is nonzero. The reverse bound follows by counting bits.

Set $\rho_B=\lambda_B/\theta_B$. These are the inclusion probabilities
of a disjoint selection. Each selection has at most $m$ blocks with
total size at most $n$. Thus $\sum_B\rho_B\sqrt{k_B}\le\sqrt{mn}$
by Cauchy–Schwarz and expectation. Consequently

$$
\frac{S(\lambda)}{4b^2\max_B\theta_B}
\le\frac{S(\rho)}{4b^2}
=O\!\left(V\frac{\sqrt{m/n}}{\min(m,d)^2}\right)
=O(V/d^2).
$$

For $m\le d$ use $\sqrt n=d^2$ and $m^{-3/2}\le1$.
For $m\ge d$ use $m\le n$. Squaring proves the claim for the best
of these certificates, even with unrestricted search. The obstruction
applies to those specific upper estimates of the peak sum. It says
nothing against the conjecture.

## 4. A repair that leaves the scores untouched

For any finite decomposition $f=\sum_j f_j$ into bounded functions,
use the same projections throughout. The map from input to each
centered projection is linear, so by the triangle inequality a valid
budget for the original weights is

$$
K_{\rm split}=\sum_{j:\,d_j>0}\|f_j\|_\infty
\min\{\pi^2 d_j^2,\,4b_j^2\max_B\theta_B\}.
$$

Here $d_j,b_j$ use the support of the component, and zero or constant
components contribute nothing. One can also charge each monomial its
absolute coefficient, since its containing blocks have total weight at
most one. Only the peak estimate is split. All variance, influence and
penalty calculations still refer to the original input.

For the example, splitting into its two levels gives
$K_{\rm split}\le\pi^2(1-\epsilon+\epsilon d^2)=O(1)$.
Use raw singleton blocks at weight one. Each has fourth penalty one
and $v_B=(1-\epsilon)^2/n^2$, so the score sum is of order $V$.
This recovers $M\gtrsim V^2$. The absolute-coefficient budget is even
one here. In general neither a cheap decomposition nor a large score
has been established.
