# How much can a perturbation localize on moving data?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed proofs.
[Verification scope](README.md). No priority claim.

## 1. The failure that motivates the question

In [MATH-022 §5](../math022/RANKS.md) a control-dependent choice
between two otherwise interchangeable leaves gave derivative energy
zero or one at a group average of one half. Consequently an argument
that replaces one adaptively selected leaf by the group average can
lose the whole signal. We change the comparison. Reroute a complete
level of the forest and measure how well the current winners alone
predict the observable. This works without permutation symmetry.

Use the [MATH-022 forest](../math022/PROOF.md) with $q\ge1$ full
binary trees of height $t+1$. The switches $C$ and data leaves $Y$
are all independent fair signs. A switch specifies the next child.
For $|f(C,Y)|\le1$, use exact degree $d\ge1$, variance $V>0$,
maximum single-site influence $M$ across both types of signs and
$R=d^2M/V^2$. Influence is a quarter of the mean squared change
under flipping that sign. [Song and Yue](https://hexagonmath.org/2612.03302v1)
conjecture $R$ has a universal positive lower bound.

Subtract the mean on each control setting:
$$
h=f-\mathbb E[f\mid C],\qquad E=\mathbb E h^2.
$$
Here $E$ is the variance in data after fixing switches. It can be
zero even when $V>0$. Wherever boundedness is needed we use $f$
itself. At depth $j$ there are $n=q2^j$ nodes. Let $A(c)$ contain
the data winner reached from each such node, so $|A(c)|=n$. Define
$$
G=\mathbb E\left(\mathbb E[h\mid C,Y_{A(C)}]\right)^2 .
$$
Thus $G$ is the variance captured by the best possible use of **all**
current winners and switches after subtracting the control mean.
In conditional data Walsh coordinates it uses nonempty masks
**contained** in the winning set. A mask merely intersecting it
need not be predictable. In particular $G$ differs from the ABAB
endpoint score in MATH-022.

## 2. Disjoint reroutings without exchangeable leaves

Choose $1\le r\le t+1-j$ and $L=2^r$. Toggle the entire level
$j+i$ if bit $i$ of a word in $\{0,1\}^r$ is set. The resulting
switch settings in each orbit are uniform. Their $L$ winning sets
are pairwise disjoint: at the first differing bit, the routes from
the same starting node pass into different child subtrees. Different
starting nodes already have disjoint descendants.

Let $\bar h$ average $h$ over its orbit, holding the physical data
fixed, and $W=\mathbb E(h-\bar h)^2$. For **every** observable,
$$
\boxed{\sqrt{LG}\le\sqrt{E-W}+\sqrt{(L-1)W},
\qquad W\le n(L-1)M.}
$$

For the first inequality, fix one orbit and expand in data Walsh
characters. A row is a nonempty data mask. Its coefficients across
the orbit have the form $a+v_\ell$ with $\sum_\ell v_\ell=0$.
A given row contributes to $G$ in at most one column, say $b$,
because the winning sets are disjoint. If it contributes nowhere,
choose any column to bound zero. Cauchy on the remaining columns gives
$$
L v_b^2\le(L-1)\sum_\ell v_\ell^2.
$$
Take the norm of the selected coefficients over rows and orbits,
using the same uniform normalization as in $G$. The mean component
has squared norm $(E-W)/L$. The selected deviations have squared
norm at most $(1-1/L)W$. Apply the triangle inequality.
This proof needs only finite second moments and the disjointness
condition.

For the second inequality, expand in switches as well. Centering
removes the masks containing no data. Orbit averaging kills precisely
those remaining masks with an odd number of switches on at least
one toggled level. Their total mass is at most the sum of the
influences of the $n(1+2+\cdots+2^{r-1})$ switches there. This
last step is a union bound and may be loose.

**Sharpness.** For a single starting node use a tree of height $r$.
Give the selected leaf weight one and each of the other $L-1$ leaves
weight $b\in[0,1]$. Divide the signed sum by $1+(L-1)b$ to bound it.
In units before that division,
$$
G=1,\quad E=1+(L-1)b^2,\quad
E-W=(1+(L-1)b)^2/L,\quad W=(L-1)(1-b)^2/L .
$$
The first inequality is an equality all along this arc. The endpoint
$b=0$ gives $G=E$ and $W/E=1-1/L$. The endpoint $b=1$ has
$W=0$ and $G/E=1/L$. Equivalently the least possible $W$ for
$G\ge E/L$ is $(\sqrt{(L-1)G}-\sqrt{E-G})^2/L$. To see necessity,
write $\sqrt{W/E}=\sin\theta$ and $\cos\phi=1/\sqrt L$, with
angles in $[0,\pi/2]$. The displayed bound gives
$\sqrt{G/E}\le\cos(\theta-\phi)$, hence
$\theta\ge\phi-\arccos\sqrt{G/E}$. The examples cover this range.
We claim sharpness for the projection inequality, independently of
the cost of implementing the toggles.

## 3. Approximate readouts after a cut

The rest of the note develops the implications of §2. From now on
a reported prediction error is a **mean squared** error. A procedure
may see all switches and the $n$ winning signs at the cut for free.
It may then partition the remaining data into disjoint cells of
sizes $m_i$, apply fixed sign changes within each, and see one sum
of signed data per cell. The choices of cells and signs may depend
jointly on the switches and the observed winners. They must be
made before seeing the remaining signs. The prediction can use any
function of these observations. Count the fragmentation of the
remaining data by
$$
n\,\mathbb E\sum_i\frac1{m_i}\le K^2.
$$
Unused data may simply be neglected. In particular a cell of size
one is expensive when $n$ is large. The parameter controls the sum
of reciprocal sizes, not the number of cells alone.

Let $e$ be the prediction error for $f$. The optimal prediction
is conditional expectation. If $H$ is the additional variance
captured by the cell sums after the winners, orthogonality gives
$$
E-e\le G+H,\qquad H\le 256^2 d^2 K^2/n.
$$

For the second inequality, freeze the switches and winners.
In the remaining data coordinates apply the chosen sign changes and
average the restricted function over independent permutations in
each cell, averaging over unused signs as well. This is exactly
the conditional mean given the sums. It is bounded by one and still
has data degree at most $d$. Indeed each permutation preserves degree
and the partition and signs are fixed on this slice. Its variance
on the slice is bounded by its total data influence, by counting
every nonconstant Walsh mask at least once. By the symmetric
[grid estimate in MATH-022 §2A](../math022/RANKS.md), each member of
a cell of size $m_i$ contributes at most $(256d/m_i)^2$. Summing
and unfreezing proves the claim. No degree bound on the original
predictor, or on how it uses the switches, was needed.

Combining with §2 and $(a+b)^2\le2a^2+2b^2$ gives
$$
\boxed{E-e\le2E/L+2nLM+256^2 d^2K^2/n.}
$$
For a full-data histogram with no winners granted, the same projection
argument gives just the final term, taking $n=q$ to measure its
fragmentation. The inequality limits improvement over the switch-only
conditional mean, even for a discontinuous decoder.

## 4. A bound uniform over forest size

Fix $K>0$ and dyadic $L\ge2$. Set
$$
X=\frac{256 Kd}{\sqrt{LM}},\qquad U=XLM=256 Kd\sqrt{LM}.
$$
The choice of what can be observed is as follows.

1. If $q>X$, use the no-winner histogram, with $q\,\mathbb E\sum_i 1/m_i\le K^2$.
2. Otherwise use the first width $n=q2^j\ge X$, if the forest has
   at least $Ln$ leaves. Grant all its winners, then the adaptive
   histogram of §3. Here $X\le n<2X$ unless $q=X$, when $n=X$.
3. If there are too few levels for that cut and the $L$ routes,
   allow even the full data.

For **every** such prediction rule,
$$
\boxed{E-e\le 2E/L+1280 Kd\sqrt{LM}.}
$$
In case 1 the histogram term is at most $U$. In case 2 it is at most
$U$ and $2nLM\le4U$. In case 3 the number of leaves is less than
$2XL$ since the hypothetical first width is less than $2X$.
The sum of all data influences bounds $E$ by conditional Parseval,
so $E\le2U$. This proves the inequality in all cases. The cut
depends on the parameters, not on a lucky input. Granting a free
winner list at every possible cut would be a different model.

### Consequences for Song–Yue

For $L=4$, whenever $E-2e\ge\eta V$ for a constant $\eta>0$,
$$
M\ge \frac{\eta^2 V^2}{5120^2 K^2 d^2}.
$$
The input polynomial can be completely asymmetric. The hypothesis is
on how well the observations predict it. The factor $K$ matters.

Here is an example independent of the chosen cut. In each rank and
in the winner group of [MATH-022](../math022/RANKS.md), split signs
into at most $b$ classes of sizes at least the group size divided by
$b$. The classes and orientations may depend on **all controls**.
Use an arbitrary function of the signed sums and the controls.
At depth $j$ the free winners are precisely all the earlier ranks
and the global winners. The remaining ranks have sizes $n2^i$, so
$n\sum_i 1/m_i$ over all cells is at most $2b^2$. With no free
winners add at most $b^2$. Thus $K=2b$ suffices. An exact readout
has $e=0$. If the signed cell sizes are fixed and the decoder is
common across controls, the joint law of sums is fixed, giving $E=V$.
More generally it suffices that $E$ is a positive fraction of $V$.
The same argument allows approximation. It does not require
the predictor itself to have small degree.

For a proposed violating sequence, suppose $E\ge\eta V$ and
$\rho=1280 Kd\sqrt M/E\to0$. Take the smallest dyadic
$L\ge\rho^{-2/3}$ for $\rho<1$. The best relative improvement over
predicting from the switches alone satisfies
$$
\frac{E-e}{E}\le(2+\sqrt2)\rho^{2/3}.
$$
Indeed $L<2\rho^{-2/3}$ and both terms of the bound in §4 have
the claimed order. In particular, for $K\sqrt R\to0$ this choice
forces $e/E\to1$ for the **optimal** predictor, which can ignore
the data and attain $e=E$. Matching just the variance, without
predicting the output, provides no such certificate.

### What stays open

If the reversal score of ABAB is at least $\eta V$ then $E\ge\eta V$
because the controls do not change and conditional endpoints remain
uniform. Yet that score alone does not supply a useful histogram.
A parity involving one winner and many unobserved signs may flip
perfectly even if conditioning on the winner reveals no output.
The bound leaves open whether all low-degree observables with
macroscopic response admit a useful prediction of this kind.
It gives no unconditional resolution of Song–Yue.

## 5. Adversarial checks

[PRE-3523](../../../prereg/PRE-3523.yaml) fixes three comparisons on
one height-two tree. Label the four data roles by winner, other child
winner, losing leaf on the winning side, and losing leaf on the
other side. Across all sign tables on these four arguments, two are
constant. The other 65,534 give the following counts.

| Depth | Routes | Failures of $G\le E/L$ | Asymmetric failures | Equality in §2 | Charged failures |
|---:|---:|---:|---:|---:|---:|
| 0 | 2 | 274 | 192 | 2 | 0 |
| 0 | 4 | 3,466 | 2,960 | 2 | 0 |
| 1 | 2 | 2,494 | 1,888 | 14 | 0 |

Asymmetry means that interchanging the bottom two losing roles
changes the table somewhere. No asymmetric table attained equality
in the first bound of §2. Counts across rows overlap. The panel
exhausts functions of ordered roles, a strict subset of all functions
of four data and three control signs. Its purpose is to attack the
orbit calculation. It does not test the asymptotic existence of
approximating histograms. The tests also compare direct switch
coordinates, separate control offsets, fractional equality examples,
all disjointness checks through height three, and a signed difference
invisible to an unsigned pair sum.
