# What does a recursive switch cost?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Verification scope](README.md#verification).

## 1. A hierarchy with a specified measurement rule

Use uniform independent signs and their Walsh characters. Assume
$|f|\le1$, actual degree $d\ge1$, $w_S=\widehat f(S)^2$,
$V=\operatorname{Var}f>0$, $I_i=\sum_{S\ni i}w_S$, $M=\max_i I_i$,
$T=\sum_i I_i$ and $R=d^2M/V^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) ask for a universal
positive lower bound on $R$. For any cube function $u$, use

$$
H_B(u)=\sum_{S\cap B\ne\varnothing}\widehat u(S)^2
=\tfrac12\mathbb E(u(X)-u(X^B))^2,
$$

where $X^B$ independently redraws the coordinates in $B$. Use
$T(u)=\sum_i H_{\{i\}}(u)$ and $H_B=H_B(f)$.
The identity follows by conditional variance and orthogonality.

At a node carrying $u$, take its multilinear extension $U$ and send
a row to each remaining coordinate $i$ at a fresh uniform squared
radius $t\in[0,1]$:

$$
g_{i,t}(x)=\partial_i U(\sqrt t\,x).
$$

This is the signed derivative experiment of [MATH-012](../math012/PROOF.md).
The next node carries $\phi(g_{i,t})$. The scalar map $\phi$ can be
selected using the row, label history and radii, and must be 1-Lipschitz.
We assume measurability and can subtract $\phi(0)$ without affecting
later derivatives. The same map applies at every input of that row.
It cannot read another input coordinate as a side channel. The derivative
does not depend on $x_i$, so no used label reappears along a path.
Re-expand the measured row on its remaining cube at each step.
This specifies a mathematical experiment. Other definitions of a
switching hierarchy can have different costs.

Let $E_k$ be the sum of the incoming squared row norms **before** the
gate at step $k$, integrating over the entire radial history. Each
integral uses independent uniform squared radii. Sum over ordered label
paths without any additional branching weights. Subsequent mass uses
the actual measured rows with no renormalization at individual nodes.

**Path probabilities.** At a node, label and radius edges have mass
density $\|g_{i,t}\|_2^2$ relative to counting measure times $dt$.
Every node sends at most its incoming mass, as shown below. Divide the
outgoing masses by the incoming mass to sample the next edge, stopping
with the leftover probability. Start with mass $V$ and ignore zero-mass
nodes. Thus $E_k/V$ is the probability of reaching step $k$.
These are probabilities on label and radius histories. They differ from
running a decision tree on a single original input.

## 2. How long can the chain survive?

A Walsh term of size $j>0$ contributes $t^{j-1}\widehat u(S)^2$ to
each of its $j$ derivative rows before integration. Distinct masks in a
fixed row remain distinct after deleting $i$. Integration splits the
mass equally into $j$ shares of size $\widehat u(S)^2/j$. Each share
has remaining degree $j-1$. Hence exactly

$$
\sum_i\int\|g_{i,t}\|_2^2dt=\operatorname{Var}u,\qquad
\sum_i\int T(g_{i,t})dt=T(u)-\operatorname{Var}u.
$$

By paired resampling, every $H_B$, including variance and each individual
influence, contracts under the gate. In particular
$\operatorname{Var}(\phi(g))\le\operatorname{Var}(g)\le\|g\|_2^2$.
Write $T_k$ for total influence summed over measured nodes after step
$k$, so $T_0=T$. Then $E_1=V$, $E_{k+1}\le E_k$ and
$T_{k+1}+E_{k+1}\le T_k$. The tree stops by depth $n$ in dimension $n$.
Summing and using monotonicity gives

$$
\boxed{\sum_{k\ge1}E_k\le T\le dV,\qquad
             kE_{k+1}\le T-V\le(d-1)V\quad(k\ge1).}
$$

In particular, retaining a fraction $\alpha$ at depth $k+1$ requires
$d\ge1+k\alpha$. Equality in $kE_{k+1}=T-V$ requires a plateau
$E_2=\dots=E_{k+1}$ and zero mass at later depths.

With identity gates, induction on a mask's size gives
$E_k=\sum_{|S|\ge k} w_S$. Equivalently sample a nonempty mask with
probability $w_S/V$ and order its elements uniformly without replacement,
after integrating all radii. This representation concerns label paths.
It does not describe the nonlinear hierarchy, which can generate new masks.
Even in the raw case the graph of all pairwise interactions can have long
paths at degree two. A walk on that graph can change its originating mask.

## 3. A quadratic attaining the tail bound

Take two disjoint blocks of $m$ signs each, $m\ge3$ odd, and

$$
f(x,y)=m^{-2}\Big(\sum_i x_i\Big)\Big(\sum_j y_j\Big).
$$

This is bounded with degree 2, $V=1/m^2$, $M=1/m^3$, $T=2V$ and
$R=4m$. It tests the depth argument and is far from a small-ratio
family. All $2m$ first rows have the same form $r\sum_j y_j/m^2$
up to interchanging blocks, where $r=\sqrt t$.

**A sharp gate.** Put $b=r/m^2$. At input $b(m-2h)$ assign the value
$b(-1)^h$ for $h=0,\ldots,m$. Interpolate linearly, keeping the end
values constant beyond the grid. Use the zero map when $r=0$.
Consecutive grid gaps have length $2b$ and consecutive output values
differ by $2b$. The map fixes zero by oddness and is 1-Lipschitz.
The measured row is exactly $b$ times the opposite block's parity.
Use identity gates thereafter. Each such parity survives all $m$
remaining steps, giving

$$
E_2=\cdots=E_{m+1}=2m\int_0^1 t/m^4\,dt=V/m .
$$

Thus the tail bound is sharp already at degree two, on this sequence of
depths. The gate uses the observed radius. Even a nondecreasing gate
can retain $V/(4m)$ at this depth by averaging the gate with identity.
That mixture has slopes in $[0,1]$, and its linear term makes no
contribution at depth $m+1$.

**A fixed gate.** The ordinary signed soft threshold
$\operatorname{sgn}(z)(|z|-\lambda)_+$ with
$\lambda=V/(8d)=1/(16m^2)$ also violates a hard depth cutoff.
For $r\ge1/16$ all inputs have magnitude at least $\lambda$.
The measured row there equals the original linear row minus
$\lambda\,\operatorname{sgn}(\sum y_j)$. The magnitude of the latter
sign function's full parity coefficient is

$$
2^{1-m}\left|\sum_{h=0}^{(m-1)/2}(-1)^h\binom mh\right|
=2^{1-m}\binom{m-1}{(m-1)/2}>0,
$$

by pairing opposite inputs and telescoping Pascal's identity.
Consequently $E_{m+1}>0$ with only the first measurement nonlinear.
This argument makes no sharpness claim for the fixed threshold.

## 4. A fixed list cannot collect the same interaction repeatedly

For a fixed set $B$ define a hit as the **first** entry of a path into
$B$. Let $F(B)$ be the probability of ever hitting, and $P(B)$ the
probability of starting outside $B$ and later hitting. We claim

$$
VF(B)\le H_B,\qquad VP(B)\le D_g(B)
=\sum_{S\cap B\ne\varnothing}\frac{|S\setminus B|}{|S|}w_S
\le (1-1/d)H_B .
$$

Both first inequalities are equalities with identity gates. To see
the accounting, at any node with no previous hit the exact split is

$$
H_B(u)=\sum_{i\in B}\int\|g_{i,t}\|_2^2dt+
        \sum_{i\notin B}\int H_B(g_{i,t})dt .
$$

Indeed a hit mask of size $j$ contributes one share for every member
inside the list and one for each member outside. An untouched mask
contributes nothing. Replacing each continuing row by its measured
version only decreases the second sum. Telescope on surviving paths.
Omitting the root's immediate hits gives $D_g(B)$ as in MATH-012.
Every hit mask loses at least one of its at most $d$ members, proving
the last estimate. In particular, $H_B\le |B|M$. For a singleton,
the total incoming energy reaching that label over **all depths**
is at most its original influence, since labels never repeat.
These arguments allow constants and zero rows at internal nodes.

## 5. Compressing an adaptive controller

An observer may choose a list $B$ from a finite menu of sets of size
at most $K=\lceil d^2/V\rceil$ after seeing the first label, or even
after seeing more of a history. Score success when the first label
is outside the chosen list and a later label belongs to it. The same
path distribution must be used to evaluate **every** candidate list.
List-dependent changes to the measurement hierarchy are excluded.

Form the nonnegative square replay matrix

$$
A_{bc}=\Pr(\text{observer chose list }b,\ \text{list }c
                  \text{ would succeed on the same path}).
$$

Row masses are unconditional. The trace $p$ is adaptive success, while
the column sums are exactly the fixed-list probabilities $P(c)$.
Independent replay success is a weighted average of these column sums.

**Extraction.** If $A$ has rank $s>0$, some fixed column has sum at
least $p/s$. Choose $s$ independent columns and $s$ rows with a
nonzero minor. Hold these rows fixed and maximize the absolute
determinant over choices of $s$ columns. Every column is a linear
combination of the chosen columns, with each coefficient of absolute
value at most one by column replacement and multilinearity. Thus each
diagonal entry is bounded by the sum of its row on the chosen columns,
by nonnegativity. Summing proves the claim. Rank zero implies $p=0$.

[compress.py](compress.py) performs the replacements locally. Starting
with independent columns spanning the column space, solve for every
column. If any coefficient has magnitude above one, exchange that
basis column with the offending column. The absolute determinant on
any fixed initially nonsingular row minor strictly increases. Finitely
many bases imply termination. Global maximization is unnecessary.
The routine uses rational arithmetic. Building an entire menu may be
expensive and there is no sample-complexity claim.

**Robust certificate.** More generally, supply $s$ columns $J$ such
that $A_{bb}\le e_b+\sum_{c\in J}A_{bc}$ with nonnegative errors of
total $\varepsilon$. This only requires domination on the diagonal.
For example, signed reconstruction with coefficients at most one
and those one-sided errors suffices. Combining extraction and §4 gives

$$
p\le\varepsilon+s(1-1/d)KM/V\le\varepsilon+2sR.
$$

Here $KV\le2d^2$. Thus a hypothetical $R\to0$ family with adaptive
success bounded below and vanishing error must have diverging
certificate size, including diverging exact replay rank. This is
conditional on success. A useless observer can always have rank zero
or one.

**Sharp test.** For $m$ disjoint pairs take $f=m^{-1}\sum_i x_i y_i$.
The first label of a raw path has a unique mate. Choose that mate as
the singleton list. Adaptive success is one. The replay matrix is
$I_{2m}/(2m)$ and each fixed singleton succeeds with probability
$1/(2m)$. Rank extraction is exact. With $s$ columns one must allow
error at least $1-s/(2m)$. This refutes list-size-independent
compression at the observer's **singleton** budget. Here $V=1/m$,
$M=1/m^2$, $R=4$, and the Song–Yue budget is $4m$. One fixed list
containing the first member of each pair already succeeds half the
time. A large replay rank for one observer does not rule out a
better observer or a larger affordable list.

## 6. What remains for Song–Yue

With $W_1$ the linear Fourier mass, consider this uniform statement.

> There are constants $\delta>0$ and $s<\infty$ such that for each
> polynomial in the stated class there is a hierarchy and an observer
> with at most $K$ coordinates per list, an $s$-column certificate and
> $W_1/V+p-\varepsilon\ge\delta$.

It is equivalent to the conjecture. Indeed $W_1/V\le\sqrt R$
by [MATH-012 §3](../math012/PROOF.md#3-adaptive-localization-and-real-magnitude-changes),
so the statement implies $\delta\le\sqrt R+2sR$. Conversely, a uniform
positive ratio gives a constant hit fraction with $K$ coordinates
by [MATH-007 §4](../math007/PROOF.md#4-hard-rounding-and-the-cost-of-a-small-support).
The [quarter bound](../math012/PROOF.md#2-which-interactions-are-detectable)
then gives the displayed statement using the raw hierarchy and just
one fixed list, with zero error. This direction explains the difficulty
of proving the proposed statement. It does not establish it.

The degree bound limits the duration of a signal of specified size.
It does not bound the number of distinguishable controller lists.
A useful next question is whether many failing fixed lists can be
combined by sharing the same coordinates across their successful rows,
without assuming low rank of a particular observer.
