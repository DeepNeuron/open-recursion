# What does it cost to transport a perturbation?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed results.
[Verification map](README.md). No claim of priority.

## 1. Question and model

Work on independent uniform signs. Let $|f|\le1$ have variance $V>0$,
degree $d$, Walsh coefficients $c_S$, influences
$I_i=\sum_{S\ni i} c_S^2$, maximum $M$ and $R=d^2M/V^2$.
[Song and Yue](https://hexagonmath.org/pdf/2612.03302v1) ask whether
$R$ has a universal positive lower bound. For uniform endpoints $X,Y$ put

$$
D(f)=\tfrac14\mathbb E[(f(X)-f(Y))^2].
$$

Thus $0\le D(f)\le V$. For an independent flip set $F$,
$D=\sum_S c_S^2\Pr(|S\cap F|\text{ odd})\le M\mathbb E|F|$.
This costs half the normalized decorrelation times $V$ in the
notation of [MATH-020 §7](https://github.com/DeepNeuron/open-recursion/blob/9126ed1d27535ec010974ae9a965f326f19e9277/research/parallax/math020/PROOF.md).
Independent flips commute. Permuting them cannot improve an endpoint.

Now allow a random set $Q$ of **read sites**, charging every distinct
control or data site accessed. Let $B=\mathbb E|Q|$. Require

1. $X,Y$ are each uniform and agree outside $Q$.
2. For each $Z=X,Y$, conditional on $Q,Z_Q$, the unread signs
   $Z_{Q^c}$ are uniform independent signs.

An adaptive read tree qualifies if the terminal action only changes read
signs using the transcript and independent coins, and the output is
uniform. Given a transcript the untouched signs are fresh, and mixing
transcripts with the same $Q,Z_Q$ preserves that law. A sufficient
example is a bijection of transcripts with identical read sets.
Uniform endpoints alone do not imply condition 2. The charge concerns
distinct inputs, not elapsed gate count. Counting repeated reads only
increases it.

### Main statements

* If there are $r$ occupied positive Fourier levels then $D\le rBM$.
  With a compatible $b$-round schedule (§2) also $D\le bBM$.
  For fixed nonadaptive read sets one recovers the constant one.
* A reversible degree-$d$ family achieves $D/(BM)\ge d/3$ with
  $b=d$. It gives a nontrivial closed control loop and an advantage
  over all grouped words in two specified involutions. Its response
  as a fraction of variance vanishes as $d$ increases.
* A nonlinear variant in §7 gives perfect reversal with $BM/V$
  tending to zero and variance tending to $1/2$. Its high-degree
  mass prevents a Song–Yue counterexample.
* A different smooth family has variance bounded below, $R=\Theta(1)$
  and a barrier for every sufficiently local path between two regions
  of positive probability. Moving between opposite magnetizations can
  cost $\Theta(\sqrt n)$ changes while producing the same constant-size
  response in our read model costs $\Theta(n)$ reads. This comparison
  distinguishes access to the configuration from actuation.

## 2. Averaging out the visited sites

Let $P_Q$ average over the signs in $Q$, holding the complement fixed.
For a realized set this discards precisely masks intersecting it. Define
the replay cost on level $j$ by

$$
H_j=\sum_{|S|=j}c_S^2\Pr(S\cap Q\ne\varnothing),\qquad H=\sum_j H_j.
$$

This counts mass hit by a fresh draw with the same set distribution.
The union bound gives $H\le\sum_i I_i\Pr(i\in Q)\le BM$.

**Level identity.** Write $f_j$ for the homogeneous level. For either
endpoint $Z$, put $g_j=P_Q f_j(Z)$, common to both endpoints.
Conditional on $Q,Z_Q$, the surviving polynomial $g_j$ is homogeneous
of degree $j$ in unread bits. The discarded terms of $f_j(Z)$ have
strictly lower degree in those bits. Conditional orthogonality gives

$$
\mathbb E(f_j(Z)-g_j)^2
=\mathbb E f_j(Z)^2-\mathbb E g_j^2=H_j.
$$

Indeed the first term uses the uniform endpoint and the second the
unread uniformity. It would be incorrect to average the hit terms as
though the observed values themselves were fresh. This argument is
related to the homogeneous revealment method of
[Schramm and Steif](https://arxiv.org/abs/math/0504586). We compare two
partially modified endpoints and make no assumption that the reads
compute $f$.

Subtract the same $g_j$ on both sides. By the triangle inequality in
$L^2$, $D(f_j)\le H_j$. Summing norms and applying Cauchy gives

$$
\boxed{D(f)\le(\sum_{j>0}\sqrt{H_j})^2\le rH\le dBM.}
$$

If $H=0$ the response vanishes. Otherwise the intermediate bound
measures the effective number of contributing levels. Cross terms
between levels prevent simply summing the $H_j$.

**Rounds.** Suppose $Q_0=\varnothing\subseteq\cdots\subseteq Q_b=Q$.
Just before inspecting batch $t$, require for each endpoint that
conditional on the sets through $Q_t$ and its previously read values
on $Q_{t-1}$, the signs outside $Q_{t-1}$ are fresh. This holds when
both endpoints follow the same sequence of batches under the same
read tree. It is extra structure beyond terminal uniformity.

The difference $(P_{Q_{t-1}}-P_{Q_t})f(Z)$ consists of masks avoiding
the earlier set and first meeting the new batch. They involve only
fresh signs, so the squared norm equals the expected mass of those
masks. The masses sum to $H$. Compare the two endpoints batchwise as
above and telescope to the same final coarse average. Cauchy gives
$D\le bH$. This is a sequence of conditional averages, an analogue of
eliminating degrees of freedom across scales. It asserts no physical
renormalization flow or phase transition.

**Implication for Song–Yue.** When $BV\le c d^2$, we get
$D/V\le crR$ and, under the round assumption, $D/V\le cbR$.
A robust version works for any selected $k$ levels with omitted
variance $W$. The omitted part has score at most $W$, so

$$
\sqrt{D/V}\le\sqrt{ckR}+\sqrt{W/V}.
$$

Thus response at least $\eta V$ with $W\le\eta V/4$ forces
$R\ge\eta/(4ck)$. A hypothetical small-$R$ sequence with macroscopic
transport at this budget would require many levels and, when applicable,
many rounds. There is no proof here that such transport always exists.

## 3. An adaptive tree with linear amplification

Take a full binary tree of height $h\ge1$ with $N=2^h$ leaves. Each
internal spin selects one child. Each leaf carries a data sign $y_l$.
For each leaf count consecutive ancestors choosing toward it, starting
at its parent and stopping at the first mismatch. Let $a_l$ be this
count plus one if the whole path matches. Our function is

$$
f=N^{-1}\sum_l a_l y_l.
$$

Each internal node nominates one leaf by following its switches. Count
one vote from every internal node and an extra vote from the root.
This gives exactly the $a_l$, so $\sum a_l=N$ and the peak is one.

For one leaf write $z_i=\pm1$ for agreement at its ancestor of height
$i$ measured from the bottom. With $P_i=\prod_{j=1}^i(1+z_j)/2$ and
$P_0=1$, its amplitude is
$\sum_{i=1}^{h-1}P_i+2P_h=1+\sum_{i=1}^h z_iP_{i-1}$ by telescoping.
The summand with largest index $i$ has $2^{i-1}$ Walsh terms of
magnitude $2^{1-i}$. Leaf tags keep different leaves orthogonal.
In particular $d=h+1$.

Work temporarily in units before division of squared quantities by
$N^2$. Each leaf has influence $1+\sum_{i=1}^h 2^{1-i}=3-2/N$.
A control of height $i$ appears for $2^i$ leaves. Per leaf it occurs
in the entire height-$i$ group and half of each higher group. Its
influence is $2^i(2^{1-i}+\sum_{j>i}2^{-j})=3-2^i/N$.
Restoring normalization,

$$
V=(3N-2)/N^2,\qquad M=(3-2/N)/N^2.
$$

Let gate $B_*$ flip the leaf selected from the root. The read set is
its path, including the leaf, and is unchanged by the flip. This is a
uniform involution with $B=h+1$ and one new read per round. The selected
amplitude is always $h+1$. Consequently

$$
D(B_*)=(h+1)^2/N^2,\quad
\frac{D(B_*)}{BM}=\frac{h+1}{3-2/N},\quad
\frac{D(B_*)}{V}=\frac{(h+1)^2}{3N-2}.
$$

The bound in §2 therefore has sharp order in $d$ and $b$. The exact
replay mass is $(1+2h)/N^2$. For each leaf the singleton is hit with
probability $1/N$. A height-$i$ term is hit exactly when the replay
path reaches its highest control, with probability $2^i/N$. No other
term in this group can be hit before that control. The best fixed flip
of size at most $h+1$ scores exactly $(h+1)M$ since one can flip that
many distinct leaves and every mask has just one data label.

**Why this is not a conjecture counterexample.** The adaptive advantage
grows while its variance fraction tends to zero. Here
$R=(h+1)^2/(3-2/N)$. For generation of a macroscopic response the
degree penalty in §2 may be pessimistic.

## 4. Order of operations and a closed control loop

Let $A$ flip the root and let $B_*$ be as above. Write words in time
order. Both gates are involutions. The grouped word $AAB_*B_*$ restores
everything. The alternating word $AB_*AB_*$ restores all controls but
flips both selected data leaves, one per root branch. The endpoints
follow the same two paths. With cached observations there are $2h+1$
distinct reads, including both leaves. The read budget of the grouped
word can differ, so compare the words at equal gate count, separately
from the read bound in §3.

Those two leaf amplitudes are $h+1,h-1$ in the initial configuration.
Averaging over independent data signs gives the alternating score
$(2h^2+2)/N^2$. In units of $1/N^2$ the possible grouped scores at any
length are $0,2,(h+1)^2,h^2+1$. Indeed reduce both powers modulo two.
A root flip exchanges these two amplitudes, giving differences $2,-2$.
With one leaf flip as well the absolute differences become $2,2h$.
No other amplitudes change. Alternation beats the best grouped score
by $(h-1)^2/N^2$, strictly for $h>1$.

This is a discrete analogue of [Epistemic Holonomy](https://github.com/DeepNeuron/epistemic-holonomy):
a closed sequence in the control variables leaves a residual action on
the data. The noncommutation comes from conditional routing, not from
bare sign flips. This example is classical. No quantum advantage or
general optimality of alternating schedules is claimed.

## 5. Post-panel attack · a smooth barrier at the influence scale

The tree result leaves open whether path obstruction requires a singular
landscape. Here is a smooth alternative inspired by magnetization in
[mean-field spin models](https://arxiv.org/abs/0712.0790). We do not
assume a Gibbs law or a particular dynamics. Only the path constraints
below are imposed. Take odd $m\ge3$, $n=m^2$, $S=\sum x_i$ and use the
outer wave from [MATH-020 §6](https://github.com/DeepNeuron/open-recursion/blob/9126ed1d27535ec010974ae9a965f326f19e9277/research/parallax/math020/PROOF.md).
Write

$$
u(S)=\sin(m\arcsin(S/(2n))),\qquad
f(x)=1-(8u(S)-1)^2/81.
$$

Here $f$ is the energy assigned to a configuration. Its values lie in
$[0,1]$. For odd $m$ the multiple-angle formula makes $u$ a degree-$m$
polynomial with nonzero leading term. Thus the multilinear degree of
$f$ is $2m$, since $2m\le n$ and the leading power of the sum contributes
a nonzero coefficient on every set of $2m$ distinct labels.

### Two regions with appreciable mass

For $W=m\arcsin(S/(2n))$, $|S|/(2n)\le1/2$ gives
$|S|/(2m)\le |W|\le |S|/(\sqrt3 m)$. Since $\mathbb E S^2=n$ and
$\mathbb E S^4=3n^2-2n$, $\mathbb E W^2\ge1/4$ and
$\mathbb E W^4\le1/3$. Taylor's bound $\sin^2 W\ge W^2-W^4/3$ gives
$\mathbb E u^2\ge5/36$. By odd symmetry the events $u\ge1/4$ and
$u\le-1/4$ have the same probability $p$. Thus
$5/36\le1/16+(15/16)2p$, giving $p\ge11/270$ on each side.

The odd part of $f$ is $16u/81$, so
$V\ge v_0=(16/81)^2(5/36)>0$. On the whole real interval
$|u'(S)|\le1/(\sqrt3 m)$ and $|df/dS|\le L=16/(9\sqrt3 m)$.
Consequently $M\le L^2$. By symmetry and the nonconstant Fourier mass,
$nM\ge V$. In particular $M=\Theta(1/n)$ and
$4/V\le R\le 4m^2 L^2/v_0^2$. The barrier persists with bounded
Song–Yue ratio, albeit with no small constant claimed.

### A path cannot stay low

Both regions have energy at most $80/81$. Consider any path of cube
vertices between them with at most $m/8$ signs changed at each step.
An adjacent pair of wave values must straddle $1/8$, even on a
nonmonotone path. The difference has magnitude at most
$2(m/8)/(\sqrt3 m)=1/(4\sqrt3)$. One of the two values lies within
$1/(8\sqrt3)$ of $1/8$. Thus some vertex has energy at least
$242/243$, a rise of at least $2/243$ above the higher endpoint bound.
For $m\ge9$ single-spin paths exist. The result concerns paths between
the two specified sets. A general large response need not visit both.
The obstacle here is an energy ceiling together with a step-size bound.
Smoothness alone cannot remove it.

### Cost of motion versus cost of information

Under the endpoint model of §1, for $Z=X,Y$ the sum over unread signs
$\sum_{i\notin Q}Z_i$ has conditional mean zero and conditional second
moment $n-|Q|$ given $Q,Z_Q$. The full second moment is $n$, hence
$\mathbb E(\sum_{i\in Q}Z_i)^2=B$. The outside sum is shared, so

$$
D(f)\le\frac{L^2}{4}\mathbb E(S_X-S_Y)^2\le L^2 B.
$$

A response bounded below by a positive constant requires $\Omega(n)$
reads. Reading everything and reflecting every sign gives
$D=(16/81)^2\mathbb E u^2\ge v_0$, so the order is attainable.

If the entire input is supplied for free, choose $|S|$ majority signs
uniformly without replacement and flip them. This reverses $S$ with
the minimum possible number of changes for that reversal. The output
is uniform because the operation is permutation equivariant and maps
each weight layer to the opposite layer of equal size. It gives exactly
the same score as reflecting every bit. Its expected movement is
$\mathbb E|S|\le\sqrt n$ and is at least $\sqrt{n/3}$ by Hölder,
$(\mathbb E S^2)^3\le(\mathbb E|S|)^2\mathbb E S^4$.
Even for arbitrary endpoint choices, if $J$ signs move then
$|f(X)-f(Y)|^2\le |f(X)-f(Y)|\le 2LJ$, so constant response requires
$\Omega(\sqrt n)$ expected movement. Charging just the changed sites
as reads here would violate the conditional freshness assumption.
In particular the endpoint comparison is not a path that avoids
the barrier by local moves.

### The averaged response can remain analytic

Independently flip signs with probability $p$ and put $r=1-2p$.
The paired sums divided by $m$ converge by the bivariate central limit
theorem to standard Gaussians $G,H$ with correlation $r$. Degenerate
endpoints follow directly. The Taylor remainder in $m\arcsin(S/(2n))$
is $o_P(1)$ in additive error since $S/m$ is tight. Boundedness allows convergence
of the moments. The limiting output is
$(48+32\cos G+16\sin(G/2))/81$. The Gaussian characteristic function
therefore gives the limiting covariance

$$
\frac{1024e^{-1}(\cosh r-1)+256e^{-1/4}\sinh(r/4)}{81^2}.
$$

The two mixed terms vanish by joint reversal. This is analytic in $r$,
even though every locally constrained crossing faces the barrier.
No equilibrium phase transition follows from this example.

## 6. Post-panel attack · bound the remaining routes after a prefix

The loss of a factor of $d$ in §2 is necessary for small responses.
Can one amplify a constant fraction of variance with the same tree by
changing the polynomial? The following bound constrains that strategy.

Stop after $k$ compatible read batches, with read set $Q_k$. Let $P$
be a prefix record including these sets, and require that given $P$
both endpoints have uniform signs outside $Q_k$ (each separately).
This holds for the routing tree with the prefix of control answers.
Let $U_P$ be any set outside $Q_k$, fixed by the record, containing
all possible later changes to previously unread sites. Define
$H(A)=\sum_{S:S\cap A\ne\varnothing}c_S^2$ for a fixed set $A$.
Then

$$
\boxed{\sqrt{D(f)}\le
\sqrt{k\,\mathbb E H(Q_k)}+\sqrt{\mathbb E H(U_P)}.}
$$

Indeed the first $k$ averaging differences telescope from $f$ to
$P_{Q_k} f$ at both endpoints. The first-hit argument in §2 bounds
the half-norm of their difference by the first term. At fixed prefix
average the remaining polynomial over $U_P$ as well. That average is
common to both endpoints. The squared norm removed at each endpoint
conditional on $P$ equals the mass of masks missing $Q_k$ and hitting
$U_P$ by uniformity. Dropping the first restriction only increases the
bound. Apply the triangle inequality conditionally and then average
the squared bound before combining the two terms. In particular the
argument does not condition on the final, realized change set.

For the single routed flip $B_*$ and **any** polynomial on these sites,
choose $0\le k\le h$ and take all descendant leaves of the prefix
as $U_P$. Each leaf is reachable with probability $2^{-k}$. Each mask
that involves at most $t$ data sites therefore meets this set with
probability at most $t2^{-k}$, regardless of the number of controls in
the mask. If that cap holds on all supported masks, then

$$
\sqrt{D(f)}\le k\sqrt M+\sqrt{t2^{-k} V}.
$$

For $0<\eta\le1$ and $t\ge1$ put
$k_*=\lceil\log_2(4t/\eta)\rceil$.
If $D(f)\ge\eta V$ and $k_*\le h$ then
$M\ge\eta V/(4k_*^2)$. For a shorter tree, $D(f)\le(h+1)^2M$
by the round bound, giving the same conclusion since $h+1\le k_*$.
In particular **no choice of amplitudes linear in the data can turn
this routing mechanism into a macroscopic response with $M/V$ tending
to zero**. Even for unrestricted data degree we can use $t=d$.
This is a property of the routing policy. It does not establish an
affordable witness for arbitrary functions.

For the more general prefix bound, if $D(f)\ge\eta V$ and
$k\mathbb E H(Q_k)\le\eta V/4$, then necessarily
$\mathbb E H(U_P)\ge\eta V/4$. Thus a cheap initial segment must keep
a substantial amount of mass reachable. Reachability alone does not
ensure that a single completion collects it.

## 7. Post-panel counterexample · a half-turn on the same tree

**Does $D\ge\eta V$ force $BM\ge c_\eta V$ for some positive
$c_\eta$?** This was left open in the first version of this note.
It is false even at $\eta=1$, with variance tending to $1/2$.
In fact the round bound in §2 has sharp order even for perfect reversal.

Let $h\ge2$, $N=2^h$, $B=h+1$, $W=\sum_l a_l y_l$ be the
**unnormalized** votes in §3 and set

$$
\theta=\pi/(2B),\qquad F=\sin(\theta W).
$$

Use the unique multilinear expansion of this bounded function on
the cube. In this section $V,M,d$ refer to $F$. Its mean vanishes
by reversing all data signs. Gate $B_*$ reads the same path as before.
The selected leaf has exactly $B$ votes, so the argument of the sine
changes by $\pm\pi$. Hence $F(Y)=-F(X)$ pointwise and $D=V$.

**Variance and influence.** Conditional on the controls, independence
of the data gives

$$
\mathbb E[F^2\mid\text{controls}]
=\tfrac12(1-\prod_l\cos(\pi a_l/B)).
$$

Every group of four leaves has two winning leaves,
one from each pair. The grandparent chooses one of them. The other
gets exactly one vote. Thus there are $N/4$ factors with $a_l=1$.
Since $\cos z\le\exp(-z^2/2)$ on $[0,\pi/2)$ by integrating
$\tan z\ge z$, the absolute product is at most
$\exp(-\pi^2 N/(8B^2))$. This proves $V\to1/2$.

For every site, the sine is 1-Lipschitz and the unnormalized
influence of $W$ is at most 3 by §3. Consequently
$I_i(F)\le\theta^2 I_i(W)\le3\pi^2/(4B^2)$.
The routing policy still takes $b=B$ compatible rounds. Combining
the upper bound on influence with §2 gives

$$
\boxed{D=V,\qquad V\le B^2 M\le3\pi^2/4,\qquad BM/V\to0.}
$$

Every fixed flip set of size at most $B$ therefore has vanishing
response, while the routed flip reverses the output everywhere.
For a numerical scale, at height 16 the 17 reads give $BM\le
3\pi^2/68<0.436$ while $V>0.499$. This comparison uses the bound on
$M$, without enumerating that cube.

**A loop can also become nearly invisible.** The word $AB_*AB_*$
still flips exactly two leaves. Their amplitudes are $B$ and $B-2$,
so the phase shift modulo $2\pi$ is $\pm2\pi/B$. The loop score
is at most $\pi^2/B^2$. Thus the same residual action that beat every
grouped word for the linear readout now gives a vanishing response.
An observable can suppress the effect of a nontrivial loop.

**Where the degree went.** Freeze the controls. Exactly $N/2$ leaves
receive votes, one in each sibling pair. All their angles
$\theta a_l$ lie in $(0,\pi/2]$. In
$\operatorname{Im}\prod_l(\cos(\theta a_l)+i y_l\sin(\theta a_l))$
take the mask of all active leaves except one with a single vote.
Its cardinality $N/2-1$ is odd, so its coefficient is, up to sign,
$\cos\theta$ times the product of the sines on the mask. This is
nonzero. Restricting variables cannot increase degree, hence
$d\ge N/2-1$ and $d^2 M/V^2\ge (N/2-1)^2/(B^2 V)\to\infty$.
An exponentially small coefficient suffices for this exact degree
argument. The prefix bound also obstructs approximation by low
data degree, as follows.

If $G$ is the Walsh projection onto masks with at most $t$ data
labels and $W_{\rm tail}=\|F-G\|_2^2$, then
$\sqrt{D(G)}\ge\sqrt V-\sqrt{W_{\rm tail}}$ by the triangle
inequality. Its maximum influence is at most $M$.
Using §6 for $G$ gives, for $k\le h$,

$$
1\le\sqrt{W_{\rm tail}/V}
 + k\sqrt{M/V} + \sqrt{t2^{-k}}.
$$

For instance take $k=\lfloor B/16\rfloor$ and
$t=\lfloor2^{k/2}\rfloor$. Eventually $V\ge1/4$, the middle term is
at most $\sqrt3\pi/16<1/2$ and the final term tends to zero. Thus
$\liminf W_{\rm tail}/V\ge1/4$: a constant fraction of the mass
itself needs exponentially many data labels per mask.
This is why the linear obstruction and the nonlinear example coexist.

## 8. What remains

[Renormalization](https://www.nobelprize.org/uploads/2018/06/wilson-lecture-2.pdf)
suggests tracking what survives successive changes of scale. Here
the operations are the averages $P_{Q_k}$ and grouping the Fourier
spectrum by level. The failed implication in §7 shows that even
complete decorrelation or reversal at low read cost is insufficient
by itself to force $BM$ comparable with $V$.

A narrower question for Song–Yue is whether **every** bounded
degree-$d$ polynomial of positive variance admits a compatible
schedule with $D\ge\eta V$ and $bB\le C d^2/V$ for universal
$\eta,C>0$. By §2 that would imply $M\ge(\eta/C)V^2/d^2$.
The budget now charges the number of sequential rounds as well as
the sites read. We have no existence proof for such schedules.

[Follow-up](COLLECTIVE.md) proves equivalence with Song–Yue, gives a
fixed flip for each compatible schedule and studies parallel loops.
