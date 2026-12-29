# What can the controller spectrum certify?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Verification scope](README.md#verification).

## 1. Charge a path once

Fix one law on paths of coordinate labels. Every candidate is scored on
the same paths. A fixed set $B$ succeeds if a path starts outside $B$
and subsequently visits $B$. Write $P(B)$ for that probability and
$P^*_K$ for its maximum over $|B|\le K$, with $K\ge1$ an integer.

An observer chooses a row $b$ with list $B_b$ of size at most $K$.
Allow any finite menu, randomization and observation of the first
label or even more of the path. Let $p$ be the probability its chosen
list succeeds. The [MATH-013 replay matrix](../math013/PROOF.md#5-compressing-an-adaptive-controller)
has entries $A_{bc}=\Pr(b\text{ chosen and }B_c\text{ succeeds})$.
Its trace is $p$ and its column sums are $P(B_c)$. A path can count
in many columns. Section 5 shows the danger of taking its stable rank.

On **each success** assign one actual later witness $j\in B_b$, for
example the first visit to the list. Define a rectangular matrix and
column masses by

$$
F_{bj}=\sqrt{\Pr(b\text{ chosen, success assigned to }j)},\qquad
\pi_j=\sum_b F_{bj}^2,\qquad H_m=\sum_{\ell\le m}\pi_\ell^\downarrow .
$$

The arrow sorts in decreasing order. Pad by zeros if needed. Here $H_m$
denotes a sorted witness sum, distinct from the Fourier hit mass of a
particular set in MATH-013. The row supports have size at most $K$,
$\sum_j\pi_j=p$, and $\pi_j\le P(\{j\})$ since the first label differs
from the witness. All conclusions on mass are trivial at $p=0$.
Otherwise set

$$
\rho=FF^\top/p,\qquad
\lambda_1\ge\lambda_2\ge\cdots\ge0,\qquad
r_{\rm eff}=\frac1{\operatorname{tr}(\rho^2)}.
$$

These are the eigenvalues of a positive semidefinite matrix of trace
one and their participation ratio. The construction uses ordinary
joint probabilities. It makes no assumption about physical amplitudes.

## 2. A sparse matrix inequality

**Claim.** For any real matrix $F$ with at most $K$ nonzeros per row
and any orthonormal family $u_1,\dots,u_r$ in the space indexed by
its rows, with $r\ge1$,

$$
\boxed{\sum_j\sum_{a=1}^r \langle u_a,F_{:j}\rangle^2\le H_{rK}.}
$$

Here $\pi_j$ is the squared column norm as before. Put
$S_j=\{b:F_{bj}\ne0\}$ and $z_j=\sum_a\sum_{b\in S_j}u_a(b)^2$.
Interchanging the sums gives $\sum_j z_j\le rK$.
Call the inner sum on the left $y_j$. Bessel gives $y_j\le\pi_j$,
and Cauchy–Schwarz restricted to $S_j$ gives $y_j\le\pi_j z_j$.
Thus for any $t\ge0$,

$$
y_j\le(\pi_j-t)_++t z_j.
$$

Use the first bound if $z_j\ge1$ and the second otherwise.
Choose $t$ equal to the $rK$-th largest column mass. The sum of
the right sides is at most $\sum_j(\pi_j-t)_++rKt=H_{rK}$,
including ties. Taking the leading eigenvectors of $\rho$ now gives

$$
p\sum_{a=1}^r\lambda_a\le H_{rK}\le rH_K.
$$

Equality in the first inequality is possible for every $r$ up to
the number of rows. Take equally weighted disjoint pairs of signs,
with the number of pairs a multiple of $K$. Sample a pair uniformly
and order it fairly. Partition the labels into blocks of size $K$
and choose the block containing the first label's mate, keeping
opposite endpoints in separate blocks. Every path succeeds. The
rows have disjoint supports and equal norms, and $\pi$ is uniform.

**A refinement using the actual lists.** For $r=1$, sum
$y_j\le\pi_j z_j$ directly. The result is bounded by a weighted
average of the list masses with weights $u_1(b)^2$. Consequently

$$
p/r_{\rm eff}\le p\lambda_1\le
\max_b\sum_{j\in B_b}\pi_j\le H_K .
$$

The first inequality uses $\sum_a\lambda_a^2\le\lambda_1$.
There is also a direct proof without eigenvectors. For each $b$,
restrict the inner product with row $c$ to $B_b$ and apply Cauchy.
Summing gives

$$
\operatorname{tr}((FF^\top)^2)
=\sum_{b,c}\langle F_{b:},F_{c:}\rangle^2
\le\sum_b\|F_{b:}\|^2\sum_{j\in B_b}\pi_j
\le p H_K .
$$

This proves the participation bound even when using only row overlaps.
A list containing many witnesses can also contain their starting labels.

## 3. Synthesize a fixed set

Choose the top $K$ witness coordinates $T$ (or all if fewer).
For each success let $i$ be its first label and $j$ its assigned
witness. Keep each label of $T$ independently with probability $1/2$
to form $C$. When $j\in T$, the probability of $i\notin C,j\in C$
is $1/4$ if $i\in T$ and $1/2$ otherwise, because $i\ne j$.
Either event certifies a real fixed-list success. Each path was
charged at most once, so averaging proves

$$
\boxed{P^*_K\ge H_K/4\ge p\lambda_1/4\ge p/(4r_{\rm eff}).}
$$

The same argument can thin a single original list maximizing its
witness mass in §2. The resulting subset may be absent from the menu.

[collective.py](collective.py) aggregates directed weights $w_{ij}$
of charged paths. With membership probabilities $q_i$ equal to
zero, one or one half according to the current decisions, the expected
certified mass is $\sum_{i,j}w_{ij}(1-q_i)q_j$. In turn choose the
better of zero and one for each undecided bit. The previous value is
the average of the two, so it never decreases. This uses the supplied
atom masses directly. No square roots or spectral computation are needed.
Obtaining those masses from an unknown law is a separate problem.

**What optimization buys.** For a fixed law and budget, optimize over
all legal observers and witness assignments, taking the score to be
zero when $p=0$. Then

$$
P^*_K\le\sup p/r_{\rm eff}\le\sup p\lambda_1\le\sup H_K\le4P^*_K.
$$

For the first inequality use one optimal fixed list, which gives one
row. Thus all three optimized scores agree up to a sharp constant.
A high rank for one observer gives no obstruction to a different one.

## 4. Where collective geometry helps

For $n\ge3$ take the bounded quadratic
$f=\binom n2^{-1}\sum_{i<j}x_ix_j$. Its raw paths are uniform ordered
pairs of distinct labels, by §6 below. On first label $i$ choose
$B_i=[n]\setminus\{i\}$ with $K=n-1$. Then $p=1$ and

$$
A=I/n,\qquad F=(J-I)/\sqrt{n(n-1)},\qquad \pi_j=1/n,
$$

where $J$ is all ones. Indeed the only menu list excluding the first
label is the observer's own list. Each old column succeeds with
probability $1/n$. On the constant vector and its orthogonal complement,
$J-I$ acts by $n-1$ and $-1$, respectively. Thus $\lambda_1=(n-1)/n$
and each remaining eigenvalue is $1/[n(n-1)]$. In particular
$r_{\rm eff}=n(n-1)/(n^2-3n+3)\to1$.

A new fixed set of size $c$ succeeds on exactly $c(n-c)$ ordered
pairs, so $P^*_K=\lfloor n^2/4\rfloor/[n(n-1)]\to1/4$.
This proves sharpness in §3 even with a first-label policy and
bounded degree two. At $n=6$ the old menu scores $1/6$ per column
and a balanced split scores $3/10$. The example tests compression.
Its Song–Yue ratio is $4(n-1)$.

## 5. Where ordinary replay rank misleads

Use disjoint pairs with coefficient $k$ on pair $(0,1)$ and $1$ on
each of $k^3$ others, dividing the sum of pair characters by $k+k^3$
to keep it bounded. Take integers $k\ge2$. There are $L=2k^3$ light
labels. The raw first-label probabilities are $u=1/[2(k+1)]$ per
heavy label and $v=u/k^2$ per light label. Choose the singleton mate
for a heavy first label. For a light one choose its mate and label
zero. The observer always succeeds at width two.

The square replay is diagonal with entries $u,u,v,\ldots,v$, plus
an extra $u$ in row 1 of every light column. Those columns each
accept the path $1\to0$. The best column scores $u+v$.
Even a new list of size at most two scores at most $2u$, by a union
bound on the later label. Yet the squared operator norm dominates
the squared norm of row 1, so the stable rank obeys

$$
1\le\frac{\|A\|_F^2}{\|A\|_{\rm op}^2}
\le\frac{(L+2)u^2+Lv^2}{(L+1)u^2}
=1+\frac{1+L/k^4}{L+1}\longrightarrow1.
$$

Even the entropy of the normalized singular values goes to zero.
Writing $A$ as row 1 plus the remaining diagonal part bounds the
nuclear norm by $u\sqrt{L+1}+1$. The largest singular value is at
least $u\sqrt{L+1}$. Hence the remaining normalized mass
$\eta\le1/(u\sqrt{L+1})=O(k^{-1/2})$ has total entropy contribution,
including the first term, at most $h_2(\eta)+\eta\log(L+1)\to0$,
where $h_2$ is binary entropy in the same base. In contrast, $F$ is
a permuted diagonal of square roots and
$r_{\rm eff}=1/(2u^2+Lv^2)=2k(k+1)$.

This rules out replacing exact rank in the MATH-013 general replay
bound by either of these effective ranks with a universal constant.
The small **width-two** budget matters. The Song–Yue budget for these
polynomials is much larger, and $R=4(k^2+1)^2/(k+1)^2$ grows.

## 6. The remaining Song–Yue question

For $|f|\le1$ on uniform signs, use actual degree $d\ge1$, Walsh
weights $w_S=\widehat f(S)^2$, variance $V=\sum_{S\ne\varnothing}w_S>0$,
influences $I_j=\sum_{S\ni j}w_S$, $M=\max_j I_j$ and $R=d^2 M/V^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) ask for a
universal positive lower bound on $R$. Take $K=\lceil d^2/V\rceil$.

In the raw experiment draw a nonempty mask $S$ with probability
$w_S/V$ and order it uniformly. Thus
$VP(\{j\})=\sum_{S\ni j}(1-1/|S|)w_S\le(1-1/d)I_j$.
For the common recursive derivative law of [MATH-013 §4](../math013/PROOF.md#4-a-fixed-list-cannot-collect-the-same-interaction-repeatedly)
the same upper bound follows by its first-hit argument, with fresh
uniform squared radii and scalar 1-Lipschitz measurements fixed
across all replay candidates. Therefore

$$
\frac{p}{r_{\rm eff}}\le p\lambda_1\le H_K
\le (1-1/d)KM/V\le2R,
\qquad
p\sum_{a=1}^r\lambda_a\le2rR .
$$

We used $KV\le d^2+V\le2d^2$. Any hypothetical sequence with
$R\to0$ and $p$ bounded below must lose **every fixed number** of
leading modes, for every such observer, regardless of the menu size.

Let $W_1$ be the linear Fourier mass. The statement that every $f$
admits an observer and hierarchy with
$W_1/V+p/r_{\rm eff}\ge\delta$ for some universal $\delta>0$ is
equivalent to Song–Yue. Indeed $W_1/V\le\sqrt R$ by MATH-012, so
$\delta\le\sqrt R+2R$. Conversely, the rounding and quarter argument
in [MATH-013 §6](../math013/PROOF.md#6-what-remains-for-songyue)
gives the required alternative with one fixed list and the raw law.
The one-row score is exactly its fixed success probability.

## 7. Eliminate the observer for the top-mass objective

This extension was developed after PRE-3114. It concerns $H_K$,
not the exact optimum of $p/r_{\rm eff}$. Write $L(T)$ for the
probability of seeing a label of $T$ **after** the first step, even
on paths starting in $T$. Define the raw score

$$
C(T)=\frac1V\sum_{S\ne\varnothing}\frac{w_S}{|S|}
\sum_{i\in S}{\bf1}\{(S\setminus\{i\})\cap T\ne\varnothing\}.
$$

A mask contributes a fraction $0,1-1/|S|,1$ of its weight according
as it meets $T$ in zero, one or at least two labels. A singleton
mask always contributes zero.

**Claim.** Over all allowed MATH-013 hierarchies, observers, and
witness assignments with list width at most $K$,

$$
\boxed{\max H_K=\max_{|T|\le K} C(T).}
$$

* For any policy the witness mass in $T$ is at most $L(T)$. For a
  fixed law with no repeated labels, the first-label policy
  $B_i=T\setminus\{i\}$ succeeds exactly on the later hits of $T$.
  All assigned witnesses then lie in $T$. This proves equality for
  the best $T$ at that law, including when no path continues.
* For the raw law, $L(T)=C(T)$ by conditioning on the first member
  of the mask. For a measured law, write $D_T(u)$ for the Fourier
  weight of $u$ touching $T$. Apply the MATH-013 first-hit bound
  **below** the first row, without excluding starts in $T$. With
  first derivative rows $g_{i,t}$ and scalar gates $\phi_{i,t}$,
  the incoming mass convention gives
  $$
  VL(T)\le \sum_i\int_0^1 D_T(\phi_{i,t}(g_{i,t}))\,dt
  \le\sum_i\int_0^1 D_T(g_{i,t})\,dt=VC(T).
  $$
  The second inequality uses paired resampling and the Lipschitz
  condition. In the last sum a mask sends $w_S/|S|$ through label $i$
  precisely when $i\in S$ and its remaining labels touch $T$.
  The used coordinate is absent from that row. This also handles
  $i\in T$, which the outside-start bound alone would miss.

Thus even allowing full histories and nonlinear gates cannot improve
this optimized score. The raw law and a first-label policy attain it.

**Constructive approximation.** View each $(S,i)$ as an atom of
weight $w_S/(V|S|)$ covered when $T$ meets $S\setminus\{i\}$.
Starting empty, add the label covering the largest remaining weight
for $K$ steps, stopping if no gain remains. With optimum $O$,
each atom covered by $O$ but missed by the current $T$ contributes
to at least one singleton gain from $O$. Hence

$$
C(O)-C(T)\le \sum_{j\in O}(C(T\cup\{j\})-C(T))
\le K\max_j(C(T\cup\{j\})-C(T)).
$$

The remaining gap contracts by at least the fraction $1/K$ per
step. Thus the greedy score is at least
$[1-(1-1/K)^K]C(O)\ge(1-1/e)C(O)$, by the usual maximum coverage
argument. Apply §3 to the erased lists to get **one fixed set**
with success at least $(1-1/e)C(O)/4$. The algorithm needs the
weighted masks. There is no efficiency claim for learning them.

[coverage.py](coverage.py) omits the common denominator $V$.
For each covered atom it charges the smallest surviving target label.
This assignment is for accounting only. The controller itself needs
only the first label. The separate permutation test in
[test_parallax_math014.py](../../../tests/test_parallax_math014.py)
checks three weight profiles on five signs for budgets 1 through 6.

**Open step.** The remaining question is whether
$W_1/V+\max_{|T|\le K} C(T)$ has a uniform positive lower bound.
By §6 and §2 it suffices, and the fixed-list converse in §6 makes
it necessary. A greedy search loses only a constant factor. What is
missing is a reason why boundedness forces enough of the original
weighted masks to meet an affordable target after deletion.
