# Signed transport, private bits and a disjoint-orbit obstruction

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
See the [scope of verification](README.md#verification).

## 1. What is transported?

[Epistemic Holonomy](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a)
compares terminal observations after restricted words of operations.
[MATH-005](../math005/HOLONOMY.md) used an interleaved probe to expose
an invariant missed by grouped probes. Here the state is a sign vector,
transport is by signed permutations, and a terminal comparison measures
the mean squared difference of two function values on coupled inputs.
The two possible signs give an ordinary two-element group. The qubit
model and its traversal lower bounds do not enter the proofs.

On uniform independent signs write $f=\sum_S c_S\chi_S$, $|f|\le1$,
$\deg f\le d$, $V=\sum_{S\ne\emptyset}c_S^2>0$ and
$M=\max_i\sum_{S\ni i}c_S^2$. The [Song–Yue target](https://hexagonmath.org/2612.03302v1)
is a uniform positive lower bound on $r=d^2 M/V^2$.

Write $F_i$ for a sign flip. The signed swap $S_{ij}^a$ sends
$(x_i,x_j)$ to $(a x_j,a x_i)$, $a=\pm1$. Put
$e_{ij}^a=\mathbb E(f-f\circ S_{ij}^a)^2$.
Relative signs on edges admit vertex signs $a_{ij}=s_i s_j$ precisely
when every cycle has positive product. Necessity follows by cancellation.
For sufficiency fix a root sign per connected component and propagate
along paths. Two paths agree by the cycle condition. This solves sign
consistency only. The measured projection may still have negligible mass.

### Two paths with opposite signs

For a pair define $L_{ik}=\sum_{S: |S\cap\{i,k\}|=1}c_S^2$.
Averaging $f$ with $f\circ F_iF_k$ deletes exactly these masks. It
is the conditional mean given the product $x_ix_k$ and the other signs.
The two parallel comparisons give the **exact** cost

$$
4L_{ik}=e_{ik}^++e_{ik}^- .
$$

Indeed for each vertex one swap fixes it and the other flips both signs.
For three distinct indices, conjugation gives
$S_{ij}^a S_{jk}^b S_{ij}^a=S_{ik}^{ab}$.
Close the path with $S_{ik}^c$. If $abc=-1$, the endpoint is
$F_iF_k x$. Write $U=e_{ij}^a$, $B=e_{jk}^b$, $H=e_{ik}^c$. Then

$$
\boxed{4L_{ik}\le H+3(2U+B)\le4(H+2U+B).}
$$

Along the three-step path the square of the sum of increments is at most
three times the sum of squares. Every intermediate input is uniform
because these maps are bijections. This bounds the missing parallel
comparison. The second inequality follows by nonnegativity.
A negative loop alone does not license a fold. The errors matter.
For example $f=x_i$ loses all its variance under this fold.

For a proposed collection of pair folds the double flips commute.
The mass discarded by their joint averaging is at most the sum of
their individual costs by a union bound. The surviving masks are
constant in membership on each connected component. This produces
disjoint parity variables, including singleton components.
Sections 4–5 show why that restriction can be costly.

## 2. Overlapping products with private coordinates

Choose products $Y_j=s_j\chi_{B_j}(X)$ with one **private bit**
$p_j\in B_j$ in no other chosen product. They may share other bits.
Conditional on the nonprivate inputs, the private bits give independent
uniform signs $Y_j$. Thus $g(Y)=\mathbb E[f(X)\mid Y]$ is a bounded
function on a uniform cube. Define $B(J)$ by symmetric difference of
the $B_j$ over $j\in J$. Its private-bit pattern recovers $J$, so

$$
\widehat g(J)=\left(\prod_{j\in J}s_j\right)c_{B(J)},\qquad
D:=\deg g\le d,\qquad I_j(g)\le I_{p_j}(f).
$$

These statements follow by testing against the latent characters.
Projection deletes masks outside the image. In particular, flipping a
private bit changes just its own product, with no factor for how many
products share a center. This is a sufficient special case of cheap
coordinate transport, as in [MATH-006](../math006/PROOF.md).

Let $E=V-\operatorname{Var}g$. Average $g$ over permutations within
chosen latent groups to get $h$, and put $W=\operatorname{Var}h$.
The degree cannot increase. By convexity of squared norm each influence
of the average is bounded by $M$. If $D>0$ and each group size is at
least $17D^2$, [MATH-010 §4](../math010/PROOF.md#4-consequences-for-influence)
gives

$$
M\ge\frac{W^2}{4D^2}
\ge\frac{(V-E-\Delta)_+^2}{4D^2},\qquad
\Delta=\sum_b\frac1{2n_b}\sum_{i<j\in b}
\mathbb E(g-g\circ S_{ij}^+)^2 .
$$

Here $n_b$ is group size. The zero-variance projection gives a trivial
inequality. If $E+\Delta\le(1-\delta)V$, this proves
$r\ge\delta^2 d^2/(4D^2)$. The bound applies to any proposed groups
and signs after their actual residuals are checked.

### Why this normalization works

For completeness, $(\operatorname{Var}g-W)\le\Delta\le D(\operatorname{Var}g-W)$,
as proposed in [PR #247](https://github.com/DeepNeuron/open-recursion/pull/247).
On a Fourier orbit fix $k$ occupied slots out of $m$ in one group.
On its $k$-subsets the permutation operator
$A=\sum_{i<j}(I-S_{ij}^+)$ is self-adjoint. For
$e_R(S)=\mathbf1[R\subseteq S]$, $|R|=a\le k$, counting replacements yields

$$
Ae_R=a(m-a+1)e_R-(k-a+1)\sum_{i\in R}e_{R\setminus\{i\}} .
$$

Check the cases of zero, one or more elements missing from $R$.
On the span through order $a$ orthogonal to all lower orders the
operator therefore acts by $a(m-a+1)$. These spaces exhaust the
orbit because order $k$ contains all point indicators. After division
by $m$ each nonzero eigenvalue is between one and $a$.
On the product orbit the normalized eigenvalues add, giving a gap
of at least one off the constants and an upper bound of $D$.
The quadratic form is $\Delta$ since swaps are involutions.
For a single group the software computes this form by deleting one
member from each occupied mask. Two distinct masks have a common
one-element deletion exactly when they are adjacent in the same layer.

## 3. What the algorithm actually selects

[discovery.py](discovery.py) compares three proposal types on a sparse
Walsh table. The raw orbit uses signs of linear coefficients. Parallel
signed comparisons measure the mass lost by folding any pair. At each
distinct loss threshold join all edges at or below that threshold
and use the product in each connected component. Threshold zero
recovers exact membership classes, even when all pair coefficients
vanish. For positive thresholds a long path can accumulate errors. Finally, threshold the
absolute pair coefficients at each distinct nonzero value, propagate
the edge signs and require a private endpoint on each surviving edge.
Such a graph is a forest of stars. Negative cycles and invalid products
are rejected for this proposal. A weaker conflicting edge can disappear
at a higher threshold, but every proposal is evaluated on the **whole**
spectrum. Low-degree pair signs and signed-swap errors are distinct
observations. The former suggest an orientation, the latter quantify
a possible fold.

The code scores one full latent permutation group by exact orbit sums.
It reports the best width-eligible candidate separately from the best
unrestricted one. The triangle probe is an additional diagnostic for
a missing parallel comparison. Neither this heuristic nor the theory
assumes an efficient way to recover the entire spectrum from samples.

## 4. A family recovered from its pair coefficients

For odd $k\ge3$ let $m=17k^2$ and take $17k$ disjoint stars of $k$
leaves each. Write $X_c$ for a center and $X_e$ for the leaf of
edge $e$. Take arbitrary signs $\sigma_e$ and set

$$
Y_e=\sigma_e X_{c(e)}X_e,\qquad u=\frac{\sum_eY_e}{2m},
\qquad f(X)=G(Y)=\sin(k\arcsin u).
$$

The $Y_e$ are independent by the private leaves. The odd polynomial $G$
has degree $k$ and mean zero. Every top mask occurs by its nonzero
leading coefficient. Choosing $k$ edges in different stars shows that
the physical degree is $2k$. Put $Z=ku$. By binomial moments,
$\mathbb E Z^2=1/68$ and $\mathbb E Z^4\le3/68^2$.
The [MATH-005 odd-wave bound](../math005/REDUCTION.md) gives
$ZG\ge Z^2-Z^4/6$. Consequently

$$
V\ge 2\mathbb E ZG-\mathbb E Z^2\ge 1/68-1/68^2>1/70,\qquad
\mathbb E ZG\ge1/68-1/(2\cdot68^2)>0.
$$

On the half interval $|G'(u)|\le 2k/\sqrt3$ for the univariate wave.
Each latent flip changes $u$ by $1/m$, so the total latent influence
satisfies $T\le k^2/(3m)=1/51$. The common singleton coefficient is
$2\mathbb E ZG/k>0$. Every edge subset contributes its selected leaves
and precisely those centers with odd incidence. The map is injective.
Since the latent spectrum is odd, only a singleton edge can produce
a physical pair. The pair coefficients therefore reveal every edge
and its sign exactly. The star candidate recovers $G$ with
$D=k$, $m=17D^2$, $E=\Delta=0$ and $W=V$.

This is a stress test for the representation class. It does not
approach a counterexample to Song–Yue. Each center has influence at
least $k(2\mathbb E ZG/k)^2$ from the pair coefficients alone and
at most $k(k/m)^2$ by the union bound over its leaves. Thus physical
$M$ is of order $1/k$ and $r$ is of order $k$.

## 5. Uniform obstruction to disjoint grouping

Choose any disjoint nonempty blocks of physical coordinates, allowing
some coordinates to be unused. Condition on their signed products.
Let $D$ now denote the actual nonconstant degree after conditioning
and **before** averaging. Apply independent permutations in any
partition of the product variables into groups of size at least $17D^2$.
For a constant conditional mean take captured variance zero.
The resulting variance $W$ satisfies

$$
\boxed{W/V\le3/k.}
$$

The choice may depend on the full function. This includes arbitrary
sign flips and ordinary grouping of the physical bits. It excludes
overlapping generators, additional changes of basis, and ensembles of
different projections.

**Sampling the spectrum.** For fixed positive latent level $j$ of $G$,
the original squared mass is uniform over $j$-sets of edges by symmetry.
Let this mass be $w_j$, so $\sum w_j=V$ and $\sum j w_j=T$.
Take a uniform $j$-set and distinguish a uniform first edge. Its leaf
is always present. Survival through conditioning requires the resulting
physical mask to be a union of whole blocks. Call an edge good if its
leaf and center are both singleton blocks.

If the first leaf belongs to a nonsingleton block, choose one required
companion in that block, preferring a vertex other than its own center.
Only a block consisting of this leaf and its center can force that
particular choice. At most one such leaf per star exists, with total
probability at most $1/k$. Any other chosen companion requires another
specific edge or at least one of the edges of another star. Conditional
on the first edge this costs at most $(j-1)k/(m-1)$ by a union bound.
An unused leaf cannot survive.

**Fewer than $k$ good edges.** The first edge is good with probability
at most $k/m$. The remaining case has a singleton leaf and a center
which is not a singleton block. Another edge in the same star occurs
with probability at most $(j-1)k/(m-1)$. Without that event the center
is present. It must be used, and the center's block forces a companion
other than the first leaf. This again costs at most $(j-1)k/(m-1)$,
using an unconditional union bound given the first edge. The cases
of a nonsingleton leaf and a singleton leaf are mutually exclusive.
In either case the survival fraction is bounded in aggregate by

$$
k/m+1/k+2(j-1)k/(m-1).
$$

Averaging is a contraction, so summing this bound with weights $w_j$
bounds $W$.

**At least $k$ good edges.** Any $k$ good edges give a surviving
top mask containing at least $k$ distinct singleton leaves. Its
coefficient cannot cancel with another mask under conditioning.
Thus $D\ge k$ and every averaging group has size at least $17k^2$.
Split the retained coefficients by whether their product mask contains
any variable representing a singleton block.

For masks with no singleton, the first leaf must be in a nonsingleton
block. Their mass at level $j$ is at most
$w_j(1/k+(j-1)k/(m-1))$ by the first-leaf argument.

For the other masks, fix one permutation orbit of product masks of
size $\ell\le2k$ (here $\ell$ counts selected variables per mask).
Sample a uniform mask in the orbit and reveal all but one specified
slot in a uniformly ordered sample without replacement within each
group. At least $17k^2-2k+1$ choices remain for this slot.
If a singleton completes a supported mask, the fixed other blocks
have odd physical cardinality in exactly one star. This is necessary
because every supported physical mask has even cardinality in every
star. The singleton must lie in that star. At most $k+1$ choices work.
Union over the slots gives an occupied fraction at most

$$
\ell(k+1)/(17k^2-2k+1).
$$

If an orbit has $n$ members and occupied fraction at most $b$ in
this part, the squared norm of the projected part is
$(\sum a_i)^2/n\le b\sum a_i^2$. Both parts may project into the
**same** orbit. Keep the cross term by using
$(a+b)^2\le2a^2+2b^2$ on the two projected components. Here $a,b$
denote the two contributions to a single coefficient. Write $W_0,W_1$
for the squared norms of the two projections separately.

Each surviving product mask of physical edge level $j$ has at most
$2j$ selected blocks since it contains at most $2j$ physical bits.
We can therefore sum the orbit estimate even when an orbit mixes
different edge levels. For $k\ge3$,

$$
\begin{aligned}
W_0 &\le V/k + T k/(17k^2-1) \le V/k + T/(16k),\\
W_1 &\le 2T(k+1)/(17k^2-2k+1) \le T/(4k).
\end{aligned}
$$

Consequently $kW\le 2V+5T/8$. The first case gives at most
$18V/17+T/8$, also within this budget. As $V\ge1/70$ and $T\le1/51$,
this proves $W/V\le3/k$.

## 6. Boundary of the result

Disjoint grouping cannot uniformly preserve a positive variance
fraction here. Allowing private leaves with shared centers repairs
this entire family. The proof gives no universal guarantee that
suitable products or a useful projected orbit exist when the
Song–Yue ratio is small. The two questions are distinct.
