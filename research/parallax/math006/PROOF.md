# How much can a parity change reveal?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed mathematical
arguments. The [verification map](README.md) separates Lean lemmas,
the finite audit and the written proofs.

## 1. Question and transfer

For a nonconstant function $f$ on $N$ uniform independent signs with
$|f|\le1$, let $d$ be its degree, $V$ its variance, and
$M=\max_i\mathbb E[(f(X)-f(X^{\oplus i}))^2]/4$. Equivalently,
$I_i=\sum_{s:s_i=1}\widehat f(s)^2$ and $M=\max_i I_i$.
Use binary labels with zero denoting a positive sign.

Allow $f(x)=h(Ax)$ over the binary field for any surjective linear
map $A$. This includes compression to independent parities. Take a right
inverse $B$, so each column implements a single latent flip. Let $\ell$
be the maximum column weight and $D=\deg h$ **before averaging**.
The latent input is uniform, the variance is unchanged and

$$
M(h)\le \ell M.
$$

Indeed a combined flip affects a character only when it meets an odd
number of changed bits. A union bound on squared coefficients proves
the claim. For an invertible $B$, $h(y)=f(By)$ transports mask $s$ to
$B^\top s$. More generally all supported masks of $f$ belong to the
row space of $A$, by expanding $h(Ax)$ in characters. If they span
the ambient space, every allowed representation is invertible.

After any fixed latent sign flips, average over permutations within each
group of a partition to obtain $g$. Jensen's inequality bounds each
influence of $g$ by $M(h)$. Each Fourier level separately loses or
preserves squared mass, since the projection averages permutations of
its signed coefficients.

**Question from the partial-symmetry notebook.** Do absolute constants
$C,\delta>0$ exist so every such $f$ admits a representation and
projection with $\ell D^2\le C d^2$ and $\mathcal W\ge\delta V$, for
the weight in §2? A yes would imply the proposed
[Song–Yue bound](https://hexagonmath.org/pdf/2612.03302v1).
Sections 3–4 give a negative answer even with no cost limit.

## 2. The sufficient inequality

Write $n_i$ for group sizes. An orbit of mask multiplicities $\alpha_i$
has level $j=\sum_i\alpha_i>0$, size $L=\prod_i\binom{n_i}{\alpha_i}$
and common projected coefficient $c_\alpha/L$ where $c_\alpha$ is the
sum before averaging. With falling factorials and $\alpha!=\prod_i\alpha_i!$, put

$$
K=\prod_i(n_i)_{\alpha_i},\quad w_\alpha=c_\alpha^2/L,\quad
G_\alpha=\max_{b:\alpha_b>0}\alpha_b\sqrt{K/n_b}.
$$

The score used in the question satisfies

$$
\mathcal W=\sum_{\alpha\ne0}w_\alpha
\frac{G_\alpha\sqrt{(j-1)!}}{(12D)^{j-1}}
\le 2D\sqrt{M(h)}.
$$

**Proof.** Give each sign in group $b$ independent mean $t_b$.
The expectation $P(t)=\sum_\alpha c_\alpha t^\alpha$ (including the
constant) has sup norm at most one on the box. For its homogeneous
part $P_j$ take the symmetric multilinear polarization $T$, whose
entries are $c_\alpha\alpha!/j!$. Write $R_b$ for the Euclidean norm
of the row with first index $b$. An orbit contributes
$m_{b\alpha}=\alpha_b w_\alpha/n_b$ to one bit's influence and
$r_{b\alpha}=c_\alpha^2\alpha!\alpha_b/(j\,j!)$ to $R_b^2$,
since $(j-1)!\alpha_b/\alpha!$ ordered tuples remain.
Assign each orbit to one maximizing $b$. Then
$(w_\alpha G_\alpha)^2=m_{b\alpha}(j\,j!)r_{b\alpha}$.
Cauchy–Schwarz on each assigned row and summation give

$$
\sum_{|\alpha|=j}w_\alpha G_\alpha
\le \sqrt{M(h)j\,j!}\sum_b R_b.
$$

The real [mixed Littlewood inequality](https://doi.org/10.1016/j.jnt.2015.08.007)
bounds the row sum by $(\sqrt2)^{j-1}\|T\|$, with independent sup-norm
unit balls in the multilinear norm. For $j=1$ use duality.
Polarization gives $\|T\|\le(j^j/j!)\|P_j\|_\infty$ by extracting
the product of all $j$ independent signs in the expansion of
$P_j(\sum_i\epsilon_i t_i)$.

For completeness take $p(u)=P(ut)$ at any point of the box. Trigonometric
Bernstein applied once and twice to $p(\sin\theta)$ bounds $|p'(0)|$
by $D$ and $\|Lp\|_\infty$ by $D^2$ for $Lp=(1-u^2)p''-up'$.
In particular $|p''(0)|\le D^2$. Since
$p^{(r+2)}(0)=(Lp)^{(r)}(0)+r^2 p^{(r)}(0)$, induction for all
unit-bounded polynomials of degree at most $D$ with $r+2\le D$
gives $\|P_j\|_\infty\le2^{(j-1)/2}D^j/j!$.
Using $j^j/j!\le e^{j-1}$ by integrating the logarithm, the weighted
level is at most $D\sqrt{M(h)}(e/6)^{j-1}$. Sum the geometric series.

Rounding down the entire numerator $G_\alpha\sqrt{(j-1)!}$ gives
$\mathcal W_0\le\mathcal W$. Thus $\mathcal W_0^2/(4\ell D^2)\le M$.
This is the exact rational quantity optimized in the experiment.
The obstruction below applies to the larger unrounded weight too.

## 3. Obstruction from spread in every basis

Suppose the support spans the ambient space. Set $0<p<1$ with
$N/D\le36p^2$. At level $j$ the product $K/n_b$ has $j-1$ factors
bounded by $N$ after canceling one occupied slot. Also
$(j-1)!\le D^{j-1}$. The weight multiplier is at most

$$
j\left(\frac{\sqrt{N/D}}{12}\right)^{j-1}
\le j(p/2)^{j-1}\le p^{j-1}.
$$

Thus $p\mathcal W$ is at most
$\sum_{s\ne0}\widehat h(s)^2p^{|s|}$ by level contraction.
Suppose the squared spectral measure off zero, normalized by $V$,
is a mixture of uniform measures on affine binary subspaces of
dimension at least $m$. This property survives every invertible basis
change. In a component of dimension $a$, choose $a$ coordinate
positions whose projection is bijective onto the full $a$-cube, using
independent rows of a parametrization. The projected weight is no
larger than the full weight. On the projection the mean of $p^{|s|}$
is $((1+p)/2)^a$ by independent fair bits. Consequently

$$
\frac{\mathcal W}{V}\le\frac1p\left(\frac{1+p}{2}\right)^m. \tag{1}
$$

The dimension condition on $D$ can itself follow from one supported
affine subspace. Project it onto its pivot positions and lift the
all-ones vector. This forces a supported mask of weight at least
its dimension in **every** invertible basis.

**Flat example.** For even $N$ take a product on disjoint pairs of
$b(u,v)=(1+u+v-uv)/2$. Each factor is sign-valued with four
coefficient magnitudes $1/2$. All $2^N$ coefficients of the product
have magnitude $2^{-N/2}$, so every representation is invertible and
$D=N$, $V=1-2^{-N}$, $M=1/2$. Here the uniform spectrum includes
zero, so remove it explicitly. Taking $p=1/6$ gives

$$
\mathcal W/V\le6\frac{(7/6)^N-1}{2^N-1}\le6(7/12)^N.
$$

The audit checks the sharper finite envelope using $j/12^{j-1}$ directly.

Even replacing $D$ in the weight by the **projected** degree cannot
rescue this flat example. Discard a constant projection. For any surviving
level $j$, the new multiplier is at most
$j(\sqrt{N/j}/12)^{j-1}$. Above $N/4$ this is at most
$6N\,6^{-N/4}$. Below or at $N/4$ it is at most $N e^{N/12}$
since $(N/(12j))^{j-1}\le (N/12)^{j-1}/(j-1)!$.
The original mass at these lower levels is at most
$2^{-N}2^{N/4}(3/2)^N$ by summing the binomial expansion with
variable $1/2$. The product still vanishes since
$e^{1/12}2^{1/4}(3/4)<1$. We use the original degree convention
throughout the next construction.

## 4. Vanishing maximum influence inside the 85% class

For every integer $t\ge1$, form a depth-$t$ ternary majority tree.
Replace each of its $3^t$ leaves by a fresh balanced sign

$$
Y=z\prod_{i=1}^t b(u_i,v_i).
$$

All inputs are disjoint. Call the resulting sign $g_t$. Each internal
node is balanced. Flipping one bit can affect the root only if the two
sibling subtrees disagree at every ancestor. These are independent
events of probability $1/2$ and flipping a leaf's $z$ always changes
that leaf. Hence $M(g_t)=2^{-t}$.

Take ten independent copies and put
$F_t=(g_t(X_1)+\cdots+g_t(X_5)-g_t(X_6)-\cdots-g_t(X_{10}))/10$.
This is bounded, centered, invariant within the two halves and
negated on exchanging them. Its variance is $1/10$, its additive
fraction is exactly one and $M(F_t)=2^{-t}/100$. It satisfies
[all three restrictions of MATH-005](../math005/REDUCTION.md).
Its dimension is $N=10(2t+1)3^t$ and its degree is $d=(2t+1)3^t$.

To check the spectrum, expand majority as $(a+b+c-abc)/2$ at each
node. Disjoint subtrees with no constant coefficients give disjoint
supports for the four terms. Every singleton leaf and the set of all
leaves occur in the tree expansion. For any supported set of $s$
leaves, the corresponding raw masks contain exactly their $s$ marker
bits $z$, with all $2ts$ associated pair positions free and every
other position zero. All those coefficients have equal magnitude.
Different leaf sets have distinct marker patterns and different copies
use disjoint coordinates. This proves the degree assertion as well.

Singletons supply every marker vector and its sums with individual
pair positions, so the support spans all $N$ bits. Each component is
uniform on an affine space of dimension at least $2t$. The all-leaves
component in just one copy forces $D\ge2t\,3^t$, hence $N/D\le15$.
Apply (1) with $p=2/3$ to obtain, uniformly over all allowed choices,

$$
\boxed{\mathcal W(F_t)/V(F_t)\le \tfrac32(5/6)^{2t}\longrightarrow0.}
$$

The statement also bounds any convex average of these scores in mass
units. It leaves open transformations beyond independent parities,
adaptive restrictions and different observables.

## 5. What the obstruction suggests

The tree example is easy for Song–Yue. Indeed
$d^2M(F_t)/V(F_t)^2=(2t+1)^2(9/2)^t$. Small absolute influence
alone does not imply that a family is close to extremal.

One complementary certificate uses approximate Fourier dimension.
If a set of nonempty masks with squared mass $U$ spans rank $r>0$,
project its span to $r$ raw pivot positions. Each such mask hits at
least one pivot, so $U\le rM$. Thus $U\ge\delta V$ and
$r\le C d^2/V$ already imply $M\ge(\delta/C)V^2/d^2$.
This requires no search for a preferred basis. For a uniform affine
component of positive dimension with mass $U$, each of its own pivot
bits appears in exactly half of its masks, giving $M\ge U/2$.
The same argument adds over components sharing a pivot.

This suggests first testing for mass on a small span, then looking for
symmetry on the unresolved inputs. The outstanding case needs large
approximate rank compared with $d^2/V$ and low capture in every
affordable representation. We have no general bound for that case.
