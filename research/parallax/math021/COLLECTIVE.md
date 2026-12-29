# When can a fixed perturbation match a closed loop?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed mathematics.
[Verification scope](README.md#collective-loops-and-fixed-flips). No priority claim.

A closed loop can leave a large signal even when the same four
operations at the root leave almost none. The scale of the loops
matters. For endpoint scores there is also a general limit on what
path dependence buys.

## 1. A fixed flip from any compatible schedule

Use the uniform cube and [the compatible rounds of §2](PROOF.md).
Write $D(f)=\mathbb E(f(X)-f(Y))^2/4$, $w_S=\widehat f(S)^2$ and
$F_k=\max_{|T|\le k} D_T(f)$, where $D_T$ compares a uniform input
with the same input flipped on a **fixed** set $T$. Write $B_j$ for
expected new reads in round $j$, $B=\sum_j B_j$, and put

$$
L=\left(\sum_{j=1}^b\sqrt{B_j}\right)^2\le bB.
$$

**Claim.** For every real observable,
$D(f)\le 4F_{\lceil L\rceil}$. Thus one fixed flip recovers at least
a quarter of the score. It may move different sites, use more reads,
and traverse different intermediate energies. There is no restriction
on its intermediate path. Only the endpoint score is compared.

Discard rounds with zero expected new reads. If none remain, $X=Y$
almost surely. Otherwise set $\lambda_j=\sqrt{B_j}/\sqrt L$ and
$q_{ji}=\Pr(i\in Q_j\setminus Q_{j-1})$. Define a probability vector

$$
p_i=\frac1L\sum_j\frac{q_{ji}}{\lambda_j},\qquad
p(S)=\sum_{i\in S}p_i.
$$

Indeed $\sum_j B_j/\lambda_j=L$. For any $g$, let $H_j(g)$ here
denote the expected mass of masks first hit in round $j$ (not a
Fourier level). For both endpoints the averaging difference
$(P_{Q_{j-1}}-P_{Q_j})g$ has squared norm $H_j(g)$ by conditional
freshness before the batch. The terminal averages agree. Telescoping,
taking half the norm of the endpoint difference and using weighted
Cauchy gives

$$
D(g)\le\left(\sum_j\sqrt{H_j(g)}\right)^2
\le\sum_j H_j(g)/\lambda_j
\le\sum_S Lp(S)\widehat g(S)^2 .
$$

The last step bounds a first hit by a sum of site incidences. This
argument uses the same endpoint coupling for every test function.
The schedule may have been designed for $f$. We hold it fixed when
testing $g$. Uniform marginals separately imply $D(u)\le\operatorname{Var}(u)$.

**Filter.** With $z_S=Lp(S)$, set $\widehat g(S)=\widehat f(S)/(1+z_S)$.
The [MATH-007 filter](../math007/PROOF.md) splits each mode between
the variance and read estimates. The empty mask cancels. Thus

$$
\begin{aligned}
D(f)&\le2D(f-g)+2D(g)\\
&\le2\sum_S w_S \frac{z_S^2+z_S}{(1+z_S)^2}
=2\sum_S w_S\frac{z_S}{1+z_S}=2J_L(p).
\end{aligned}
$$

**Round to a fixed set.** Draw $k=\lceil L\rceil$ sites independently
from $p$, deduplicate, then retain each distinct site with probability
$1/2$ independently. On every mask hit by the draws the final parity
is odd with probability $1/2$. For a fixed flip, precisely odd masks
contribute their weight. Therefore

$$
2F_k\ge\sum_S w_S[1-(1-p(S))^k]\ge J_L(p),
$$

using $(1-x)^k(1+kx)\le1$ on $[0,1]$. The mean guarantees a single
set. This proves the claim, including for randomized schedules.
The two factors of two enter at separate steps. We do not assert
that four is optimal.

### What this says about Song–Yue

For $|f|\le1$ of degree at most $d$ and positive variance $V$, the
following existence statements with universal positive constants
are equivalent.

1. $M=\max_i I_i(f)\ge c V^2/d^2$, the [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1).
2. Some fixed flip of size at most $\lceil d^2/V\rceil$ scores at least $\eta V$.
3. Some compatible schedule scores at least $\eta' V$ with $bB\le C d^2/V$.
4. The same assertion with $L\le C d^2/V$.

For 1 to 2, greedily average out the most influential remaining site.
Boundedness and degree persist. Until half the variance is gone, each
step removes at least $cV^2/(4d^2)$. The removed masks are exactly those
meeting the accumulated set. A fair subflip captures half their weight
in expectation, giving $\eta=\min(1/4,c/8)$. This uses the greedy
argument of [MATH-007 §4](../math007/PROOF.md). A fixed flip takes
one batch and $\lceil d^2/V\rceil\le 2d^2/V$, giving 2 to 3. Cauchy
gives 3 to 4. Finally $D(f)\le LM$ by the first-hit estimate,
giving 4 to 1. The transfer theorem gives a stronger, per-instance
statement even outside this conjecture.

Consequently [§8](PROOF.md#8-what-remains) asks for an equivalent
formulation. We have no proof of universal existence. In a sequence
violating Song–Yue, **every** compatible schedule at bounded $LV/d^2$
would have $D/V\to0$, even with an unbounded number of rounds.

## 2. Collective loops on the sine tree

Recall [§§3 and 7](PROOF.md). Let $h$ be the tree height, $m=h+1$,
$N=2^h$, and $a_l$ the number of votes at leaf $l$, including the
extra root vote. Put

$$
f=\sin\!\left(\frac{\pi}{2m}\sum_l a_l y_l\right).
$$

Here $V\to1/2$, $M\le3\pi^2/(4m^2)$ and $d\ge N/2-1$. The original
two-leaf loop at the root has score at most $\pi^2/m^2$ because both
large rotations nearly cancel modulo $2\pi$. Can many smaller loops
avoid this cancellation?

Take $q$ disjoint complete subtrees of height $t+1$ at the same depth.
In each let A toggle the local root, and B flip the data sign selected
from that root. Apply each letter in parallel. AABB is the identity.
ABAB restores every control and flips precisely the two winners from
the two children in each subtree. The losing child supplies a leaf of
weight exactly $t$. The other supplies a leaf of weight at least $t+1$.
The global root bonus is included when appropriate.

Inspect each local root and its two children in the first batch, then
follow both paths in parallel to their data signs. The controls along
both paths are identical at the endpoints. Unread sites remain fresh,
and the terminal flip is an involution. For $t\ge1$ this implementation
uses

$$
b=t+1,\qquad B=q(2t+3).
$$

For example, with $t=1$ the two children are controls and the second
batch reads their two winners. These are information rounds with
cached values. The four gate applications are a separate count.

### Exact coarse graining

Conditional on controls, write the angle as $U+W$ on moved and
unmoved data respectively. The endpoint angle is $-U+W$. The score
conditional on controls is $\mathbb E[\sin^2 U\cos^2 W]$. Independence
of data and the cosine addition formula give, with $T$ the moved set,

$$
C=\prod_{l\in T}\cos(\pi a_l/m),\quad
R=\prod_{l\notin T}\cos(\pi a_l/m),\qquad
D_{\rm cond}=\frac{(1-C)(1+R)}4,\quad
V_{\rm cond}=\frac{1-CR}2.
$$

Conditional means vanish. The products are exact coarse variables.
On joining independent groups with cosine factors $u,v$ the factor
becomes $uv$. Thus their deficits $x=1-u,y=1-v$ combine as
$x+y-xy$. Repeated doubling gives $x\mapsto2x-x^2$. The formula
applies **before** averaging over controls. Different subtrees may
share ancestors, so unconditional factors need not multiply.

### Matching the round versus read tradeoff

Take $h\ge16$, $2\le t\le\lfloor h/2\rfloor$ and
$q=\lceil m^2/t^2\rceil$. There is space since
$q\le m^2/4+1\le2^{h/2-1}\le2^{h-t-1}$ (check $h=16$ and compare
successive growth factors). Each moved pair contributes a factor
$\cos(\pi t/m)$ from the losing child. All $N/4$ unit-vote leaves
stay untouched. Using $|\cos x|\le 1$ everywhere and
$\cos x\le e^{-x^2/2}$ on $[0,\pi/2]$,

$$
|C|\le e^{-\pi^2qt^2/(2m^2)}<1/4,\qquad
|R|\le e^{-\pi^2 N/(8m^2)}<1/2.
$$

This gives a uniform lower bound even conditional on all controls.
Since $qt^2\le m^2+t^2$ and $(t+1)(2t+3)\le 11t^2/2$,

$$
\boxed{D\ge 3/32,\qquad bB\le 11m^2.}
$$

Conversely **every** compatible schedule scoring at least $3/32$
has $bB\ge 3m^2/256$ from $D\le bBM$ and $m^2 M<8$.
Hence at a cap of $r$ rounds, $3\le r\le 1+\lfloor h/2\rfloor$,
the optimal expected reads have order $m^2/r$ by taking $t=r-1$.
For one or two allowed rounds the fixed comparison gives a constant
score, potentially smaller than $3/32$. To retain that same threshold,
flip every leaf in $m^2$ disjoint sibling quartets in one batch.
Each quartet contains a unit vote, as do the remaining $N/4-m^2$
quartets. The same product argument gives $|C|<1/4, |R|<1/2$.

In particular no replacement of $bB$ by $o(b)B$ works uniformly in
the comparison of §1. Let $t$ grow with $h$. Every fixed flip of
$k=o(m^2)$ sites scores at most $kM=o(1)$. The loops keep a positive
score. The exponential degree cost of the observable persists.

## 3. The crossover scale

This limit is exploratory. Let $t\to\infty$, $t/m\to0$ and
$qt^2/m^2\to\lambda$ finite and nonnegative, with disjoint blocks.
Then

$$
\boxed{\frac{D}{V}\longrightarrow
\frac{1-\exp(-\pi^2\lambda)}2.}
$$

Indeed the other winner in each pair has weight $t+Z$ with $Z$
equal to one plus a run of matched ancestors and a possible root
bonus. The run has tail bounded by $2^{-j}$ at length $j$, uniformly
in height, so $\mathbb E Z^2$ is bounded. Replacing that factor by
$\cos(\pi t/m)$ costs at most
$\pi^2(2tZ+Z^2)/(2m^2)$ by integrating $|\sin x|\le x$.
Telescope the product with absolute factors at most one. Expected
error is $O(q(t+1)/m^2)=o(1)$, without independence between winners.
Now $\cos(\pi t/m)^{2q}\to\exp(-\pi^2\lambda)$ by the expansion of
$\log\cos x$. The untouched product tends uniformly to zero.
For $qt^2/m^2\to\infty$ the losing-child estimate alone gives
$D/V\to1/2$ in the same scale regime.

This is an analytic crossover. No singularity or equilibrium phase
transition follows. Holonomy describes the residual action after
control closure. Its visibility depends on the readout and scale.
The [local path barrier in §5](PROOF.md) concerns a different cost
and a different observable. A fixed endpoint witness need not give
a low-energy local path.

## 4. A second calculation by subtree recursion

The exploratory [bottom-up calculation](coarse.py) integrates over
switch settings as well as data. It works for a left prefix of $q$
blocks. For either target set (moved or untouched), keep a pair at
each subtree. Entry $i$ is the expected target cosine product excluding
the subtree winner, multiplied **inside the expectation** by the
indicator that winner membership is $i$. The winner has yet to
receive its votes from above.

For two children of height $j$ with pairs $a,b$, define
$P_j(a)=a_0+a_1\cos(\pi j/m)$. The losing winner gets exactly $j$
votes. The two subtrees use independent signs and each wins with
probability half. The parent pair has entries

$$
\tfrac12(a_iP_j(b)+b_iP_j(a)).
$$

At height $t$, a selected child contributes only its winner to the
moved set. Its other leaves are untouched. The complete product
excluding the winner obeys $z_0=1$ and
$z_{j+1}=z_j^2\cos(\pi j/m)$ regardless of the switches. At the
global root take entry zero minus entry one for each target, since
the final winner gets $m$ votes. In particular $CR=-z_h$ exactly.
Thus we can average $1-C+R-CR$ without treating $C$ and $R$ as
independent. Only one subtree per level can be partly selected.

Run from the repository root with
`python3 research/parallax/math021/coarse.py`. All three height-16
rows in the README give $D$ within $10^{-8}$ of $0.25$ in this
floating calculation. At $m=16,64,256$ with $t=\sqrt m$ and
$q=m/8$, the fractions are approximately $0.473,0.405,0.378$.
The predicted limit is $(1-\exp(-\pi^2/8))/2\approx0.3544$.
These are numerical checks of a slow approach to the limit.
