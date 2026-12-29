# Where must the energy live?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed argument.
[Verification scope](README.md#verification).

## 1. Angular localization

Take $|f|\le1$ on uniform signs, degree $d\ge1$, Walsh weights
$w_S=\widehat f(S)^2$, variance $V=\sum_{S\ne\varnothing}w_S>0$,
$I_i=\sum_{S\ni i}w_S$, $M=\max_i I_i$ and $R=d^2 M/V^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) conjecture a
uniform positive lower bound on $R$.

At squared radius $t$ in the box, let $g_i(x)=\partial_i F(\sqrt t\,x)$
for the multilinear extension $F$ of $f$. Write $a_i=\|g_i\|_1$,
$b_i=\|g_i\|_2$ over independent signs. The argument $t$ is implicit.
Here angular localization means that at a fixed radius, a derivative
carries most of its squared norm on a small fraction of the sign inputs.

Take $0<h\le1$ and integrate over $J=[1-h,1]$. Set

$$
D=\frac1V\int_J\sum_i b_i^2\,dt
=1-\frac1V\sum_{S\ne\varnothing}w_S(1-h)^{|S|},\qquad
A=\frac1{DV}\int_J\sum_i a_i b_i\,dt.
$$

Indeed $b_i^2=\sum_{S\ni i}w_S t^{|S|-1}\le M$, and integration
cancels the mask size after summing over its members. In particular
$D>0$ and $A$ is the mean of $a_i/b_i$ with weights $b_i^2\,dt/(DV)$.
Zero rows have zero weight. At $h=1$, $D=1$.

**The shell estimate.** We have

$$
\boxed{D A\le2\sqrt{hR},\qquad R\ge D^2 A^2/(4h).}
$$

For completeness, the [MATH-012](../math012/PROOF.md) gradient
estimate is $\sum_i a_i(t)\le d/\sqrt{1-t}$ for $t<1$.
At $z=\sqrt t\,x$ use the trigonometric curve with coordinates
$\sin(\arcsin z_i+s\sigma_i)$, where $\sigma_i$ matches the sign
of $\partial_i F(z)$. The composition with $F$ has degree at most
$d$ and sup norm at most one by multilinear interpolation.
Its derivative at zero equals $\sqrt{1-t}\sum_i|g_i(x)|$.
Apply [Bernstein's inequality](https://arxiv.org/abs/1903.10801) and
average. Multiplying the estimate by $\sqrt M$ and integrating gives
$VDA\le2d\sqrt{hM}$ as claimed.

For example, if at least a fraction $\delta$ of the original variance
lies at degrees at least $m$, set $h=1/m$. This gives
$D\ge(1-e^{-1})\delta$ and hence

$$
R\ge \tfrac14(1-e^{-1})^2\,m\delta^2 A^2 .
$$

Thus even overlap of order $1/\sqrt m$ suffices when a fixed fraction of
the spectrum is that high. The missing premise concerns the actual signs
of the coefficients.

## 2. A rare set in each row

For $z>0$, define $B_{i,t}=\{x:|g_i(x)|>z b_i\}$. Each such set
has probability at most $1/z^2$ by the second moment bound (zero
rows give the empty set). Its complement contains energy at most
$z a_i b_i$ because $g_i^2\le z b_i|g_i|$ there. Thus the fraction
of the shell's squared response **outside** these row-dependent
sets is at most $zA\le2z\sqrt{hR}/D$.

With $z=D/(4\sqrt{hR})$, at least half the shell energy is on sets
of probability at most $16hR/D^2$ per row. More generally
$z=\varepsilon D/(2\sqrt{hR})$ retains at least $1-\varepsilon$
of that energy. The estimates are useful when the probability cap
is below one. They do not supply a common exceptional set across rows.

In particular, along a hypothetical $R\to0$ sequence the
[zero-noise limit argument](https://github.com/DeepNeuron/open-recursion/blob/980924e3ab8c2485d9d4a113650ef8d44bd4b2dd/research/parallax/math015/PROOF.md)
gives $D\to1$ at every fixed width $h>0$. The response must both
move toward the boundary and concentrate on rare sign inputs.
No use of that companion result is needed to prove the shell bound.

## 3. Transfer without a small original influence ratio

Use the [one-deletion coverage objective](https://github.com/DeepNeuron/open-recursion/blob/2a018d1ead264f2c362dc13a6efeafbfcc3d7435/research/parallax/math014/PROOF.md).
Draw a nonempty mask proportionally to $w_S$, delete one uniform
member and score the event that the remainder meets a fixed set
of size at most $K=\lceil d^2/V\rceil$. Let $C_K$ be the best score
and $\eta=W_1/V+2C_K$, with $W_1$ the linear Fourier mass.

Average out a most influential remaining coordinate at each of $K$
steps, stopping if exhausted. The resulting bounded residual $u$
loses variance $eV\le\eta V$. Indeed every original touched mask of
size at least two remains touched with probability at least a half.
The residual peak $M(u)$ obeys $KM(u)\le eV$, since the influences
of retained coordinates only decrease and the drops sum to $eV$.

Write $c_i,b'_i$ for the L1 and L2 norms of the residual derivative
rows and $r_i$ for the L2 norm of their difference from the original
rows. The norm triangle inequality gives

$$
a_i b_i-c_i b'_i\le (b_i+b'_i)r_i .
$$

The rows of the difference carry total integrated squared energy $eV$
over the whole interval by orthogonality. Each original or residual
family has integrated squared energy at most $V$. Integrating on $J$
and using Cauchy twice bounds the error by $2V\sqrt e$. Apply §1
to the residual before normalizing, including the zero case. Then

$$
D A\le 2\sqrt e+\frac{2d\sqrt{hM(u)}}V
\le 2(1+\sqrt h)\sqrt e .
$$

Thus vanishing $\eta$ forces rare-input localization whenever $D$
stays positive uniformly. For a shrinking interval this transfer
loses the $\sqrt h$ improvement in the error term.

## 4. The squared spectrum cannot determine the overlap

On four fresh signs define two blocks

$$
P=(ac+ad+bc+bd)/4,\qquad Q=(ac+ad+bc-bd)/4 .
$$

Take a product of $k\ge1$ independent blocks, each either $P$ or
$Q$, on disjoint coordinates. Both are bounded by one. Every
product is homogeneous of degree $d=2k$. The $4^k$ masks, each
selecting one sign per pair, all have coefficient magnitude $4^{-k}$.
Consequently **all signings have the same** $V=4^{-k}$, $I_i=V/2$,
$R=d^2/(2V)$, normalized noise profile $q^d$ and every fixed
deletion score. These ratios grow. The examples test a proposed
diagnostic and do not refute Song–Yue.

The absolute value of $P=(a+b)(c+d)/4$ is one with probability
$1/4$ and zero otherwise. The absolute value of $Q$ is always $1/2$.
The derivative in any one coordinate of either block has magnitude
$1/2$ with probability $1/2$ and is zero otherwise. Homogeneity
contributes a common radial factor $t^{(d-1)/2}$, which cancels
from the ratio at positive radius.

A row with constant absolute magnitude on a fraction $p$ of inputs
and zero elsewhere has $a_i/b_i=\sqrt p$. If $j$ of the $k$ blocks
are $P$, the support fraction of a derivative in a $P$ block is
$4^{1-j}/2$, and in a $Q$ block it is $4^{-j}/2$ (use only types
present). Since the row energies match, at **every** width

$$
A=\frac{k+j}{k\,2^j\sqrt2}.
$$

In particular $A^2=2^{1-d}$ for all $P$ and $A^2=1/2$ for all $Q$.
Identical Fourier weights permit an exponential gap in this
localization statistic. They already determine the influence ratio,
so the example makes no claim that weights alone cannot determine
influence.

**Open question.** At some width with $D$ bounded below, can one
force $A\gtrsim\sqrt h$, or find a large influence by a separate
argument on the rows where this fails? The all-plus family rules
out demanding the first alternative alone uniformly at such widths:
$D\le dh$ and $A^2=2^{1-d}$.
