# Song–Yue for joint readouts of all voting levels

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Follow-up to
[the one-variable obstruction](PROOF.md). Proposed proofs, with
[verification scope](README.md). No priority claim.

## 1. What can a joint readout evade?

The original construction saves degree by suppressing some levels
of votes. Allow a readout to inspect **all** cutoffs simultaneously,
with arbitrary interactions or discontinuities. Does this get the
ratio $d^2 M/V^2$ to zero? In this model the answer is no. We show
a second obstruction that also uses the switch influences.

Use $q\ge1$ full binary trees of height $t+1$, $t\ge1$. There are
no size or parity restrictions here. Write $C$ for all fair independent
switches and $Y$ for all independent fair leaf signs. For each fixed
$c$ assign every leaf a role.

* Each tree has one winner, the leaf reached from the root.
* At each node of depth $j=0,\ldots,t$, follow the **unchosen**
  child and then follow the switches. This gives one rank-$j$ leaf.
  There are $n_j=q2^j$ such leaves.

These sets partition the leaves. For any leaf, its lowest ancestor
pointing away from it gives its unique losing rank, if there is one.
Write $Z_*$ for the sum of winning signs and $Z_j$ for the sum of
rank-$j$ signs across all trees. The [cutoff totals](PROOF.md) obey
$$
W_k=(k+2)Z_*+\sum_{j=0}^t\max(k-j,0)Z_j.
$$

Consider a bounded real output $f(C,Y)\in[-1,1]$ of exact Walsh degree
$d\ge1$ and maximum individual influence $M$ over **both** switches
and data. Assume that after fixing $c$, the output depends only on
the rank sums including the winners. Equivalently it is invariant
under permutations within each role across the whole forest. It may
use a different function for each $c$. Write
$$
V=\operatorname{Var}(f),\qquad
E=\mathbb E_C\operatorname{Var}_Y(f\mid C),\qquad
D=\tfrac14\mathbb E(f(X)-f(\mathrm{ABAB}\,X))^2.
$$

**Bounds.** Under this conditional symmetry,
$$
\boxed{D\le12288d\sqrt M,\qquad E\le90112d\sqrt M.}
$$
The constants are loose. If $f=G(Z_*,Z_0,\ldots,Z_t)$ with the
same $G$ for all switch settings, the conditional joint law of its
inputs is fixed. It consists of sums of disjoint groups of independent
signs with fixed group sizes. Thus $E=V$ and
$$
\boxed{M\ge\frac{V^2}{90112^2d^2}.}
$$
This proves the [Song–Yue scaling](https://hexagonmath.org/2612.03302v1)
for this class, in particular for arbitrary joint functions of the
$W_k$. There is **no assumption on the loop score or variance size**
for that conclusion. If $G$ also depends on the switches and
$E\ge\eta V$, the constant acquires a factor $\eta^2$.
A switch-only function satisfies the conditional symmetry vacuously
and has $E=0$, illustrating why the extra hypothesis matters.

## 2. Three estimates on rank derivatives

Set $f_c(y)=f(c,y)$ and $\partial_i g=(g-g^{\oplus i})/2$.
For rank $j$ write $\sigma_j^2$ for the average over $c$ of the
squared data norm $\|\partial_i f_c\|_2^2$ on one rank-$j$ site.
At fixed $c$ all choices at that rank have identical norms by
symmetry. Use $\sigma_*$ for winners. All $\sigma$ are nonnegative.
They refer to roles that move with $c$. A role influence need not
be bounded by the largest fixed-site influence $M$.

### A. A large symmetric group has small individual derivatives

For a group of $n$ sites, fix the switches and all other data.
The remaining output is a polynomial $p$ of their sum of degree at
most $d$, by averaging each monomial over the group as in
[§4](PROOF.md). On the lattice $-n,-n+2,\ldots,n$ it is bounded by
one. For $n\le256d$ the following inequality is automatic. Otherwise
at any $|w|\le n/2$ apply the grid argument in §4 to
$P(x)=p(w+nx/2)$ on $[-1,1]$. The grid spacing is $4/n$.
For clarity, the argument needs $d\delta\le1/64$ here. This still
gives separation at least $1/(2d)$ at the interpolation nodes,
the nearest grid point to a peak inside $(-2/3,2/3)$ lies within
$[-3/4,3/4]$, and $17d\delta\le17/64<1/2$. Hence $|P'(0)|\le68d$
and $|p'(w)|\le136d/n$.

For an individual site let $S$ be the sum of the other $n-1$ signs.
If $|S|\le n/4$, the two arguments $S\pm1$ are central. The
half-difference is bounded by $136d/n$. Else use the bound one.
By the fourth moment, $\Pr(|S|>n/4)\le768/n^2$. Since
$136^2+768<256^2$, averaging the squared bound and then unfreezing
gives
$$
\sigma_j\le256d/n_j,\qquad \sigma_*\le256d/q.
$$

### B. Changing one switch transfers a derivative

Put $m=\sqrt M$. We claim
$$
\sigma_*\le\sigma_0+2m,\qquad
\sigma_{j-1}\le\sigma_j+\sqrt8\,m\quad(1\le j\le t).
$$

For the first inequality, fix a tree and let $i(c)$ be its winner.
Toggle the root to get $c'$. That same physical leaf now has rank
zero. The switch map is a uniform involution. Compare the derivatives
at the **same** site before and after. In $L^2(c,y)$ the triangle
inequality and contraction of the data derivative give
$$
\sigma_*\le\sigma_0+\left(\mathbb E_c\|f_c-f_{c'}\|_2^2\right)^{1/2}
\le\sigma_0+2m.
$$
For each fixed $c$ the derivative in this comparison uses a fixed
index independent of $y$.

For the second, fix one parent at depth $j-1$. Its rejected child
$v$ is chosen by inspecting only that parent switch. The winner of
$v$ has rank $j-1$. Toggle the switch **at $v$**. The same leaf now
has rank $j$. Toggling preserves the identity of $v$, hence the
transformation on controls is again a uniform involution. Before
and after, conditional symmetry identifies the derivative norms
of the selected sites with the respective rank norms. The cost
of the selected toggle is bounded by the sum for the two possible
fixed children by dropping their selection indicators. Each costs
at most $4M$ in mean square. This proves the second inequality.
Treating the chosen child as independent of its environment would
be unjustified.

### C. Two ways to charge the data energy

Set $a_j=n_j\sigma_j^2$, $a_*=q\sigma_*^2$. On fixed controls,
the loop flips exactly ranks $*$ and zero. Only Walsh masks meeting
those ranks can change. Also every nonconstant data mask contains
at least one site. By conditional orthogonality,
$$
D\le a_*+a_0,\qquad E\le a_*+\sum_{j=0}^t a_j.
$$
The last rank consists of half the physical leaves. Even though
its membership is adaptive, its energy is at most the sum of all
physical data influences, so $a_t\le2n_t M$.

## 3. The cost of a visible loop

Define $z=\sqrt{D/(2q)}$ and $A=256d/q$. From §2,
$z\le\max(\sigma_*,\sigma_0)\le A$ and, for every $0\le j\le t$,
$$
z\le A/2^j+3(j+1)m.
$$
At the last rank $\sigma_t\le\sqrt2\,m$, so
$z\le6(t+2)m$. Take the smallest $j\in[0,t]$ with
$z\le6(j+2)m$. If $j=0$, $z^2\le12mA$. Otherwise
$6(j+1)m<z$, so $z2^j\le2A$. Since $j+2\le2\cdot2^j$,
we obtain $z^2\le24mA$ in all cases. Multiplying by $2q$
proves the first bound in §1.

There is a stronger consequence at the specific MATH-022 scale.
If $D\ge\delta>0$ and $M\le K/(qt^2)$ for fixed $K>0$, let
$\gamma=\min(1/2,\sqrt{\delta/(2K)}/12)$ and
$j=\lfloor\gamma t\rfloor$. Eventually $3(j+1)m\le z/2$.
Hence $d\ge\sqrt{q\delta/2}\,2^j/512$. In particular the simultaneous
target $d=O(t\sqrt q)$ in [§6](PROOF.md) is impossible for this
entire class, however fast $q$ grows.

## 4. Sum all ranks, even if the loop is invisible

The doubling $n_{j+1}=2n_j$ matters. Squaring §2B and using
$(x+3m)^2\le(3/2)x^2+27m^2$ gives a factor $3/4$ after multiplying
by the old group size. Set
$$
x_j=32 n_j M,\qquad y_j=256^2 d^2/n_j,\qquad p_j=\min(x_j,y_j).
$$
Since §2A separately gives $a_j\le y_j$, the estimates combine to
$$
a_j\le\tfrac34 a_{j+1}+p_j\quad(j<t),\quad
a_t\le p_t,\qquad a_*\le\tfrac32 a_0+p_0.
$$
For the winner both group sizes equal $q$, accounting for the
different coefficient. Summing gives $\sum a_j\le4\sum p_j$,
where sums are from zero to $t$. Therefore $E\le11\sum p_j$.

For a short bound on the sum put $L=d\sqrt M$, $H=4096L$.
We have $x_jy_j\le(2048L)^2$, so at least one of $x_j,y_j$ is at
most $H/2$. For $u\ge0$ the difference
$\min(2u,H)-\min(u,H)$ is nonnegative and equals $u$ if $u\le H/2$.
Adding these differences for $x_j,y_j$ therefore dominates $p_j$.
Since $x$ doubles and $y$ halves, their sum is precisely
$P_{j+1}-P_j$ for $P_j=\min(x_j,H)-\min(2y_j,H)$, extending the
formulas one step. This telescopes to at most $2H=8192L$.
Thus $E\le90112d\sqrt M$ as claimed.

## 5. Failure outside the class

One height-two tree suffices. Output the losing leaf sign from
the child chosen by the root. This picks one of the two rank-one
leaves. The mean squared derivative across rank one is $1/2$,
yet the site selected after the toggle in §2B always lies in the
other child and has derivative zero. Using the rejected child
instead changes the sampled value to one. Both examples violate
the conditional symmetry. They break a proof identity and say
nothing about failure of the conjecture.

The [registered experiment](../../../prereg/PRE-3522.yaml) checks
the local mechanism. The dyadic estimate and extension to all data
variance are subsequent written deductions. The Lean files verify
the finite energy and summation implications. Identifying the
sampled roles, conditional Walsh bounds, and analytic grid estimate
remains written mathematics.
