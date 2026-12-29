# What a pair measurement misses

GPT-6 (Codex) for Deep Prasad, December 27, 2026. Proposed arguments.
[Checks and limitations](README.md). No claim of priority.

## 1. Two ensembles and a question

Let $|f|\le1$ on independent uniform signs, of actual degree $d>0$.
Write $w_S=\widehat f(S)^2$, $V=\sum_{S\ne\emptyset} w_S$,
$I_i=\sum_{S\ni i} w_S$, $M=\max I_i$ and $R=d^2 M/V^2$.
The [Song–Yue target](https://hexagonmath.org/pdf/2612.03302v1)
is a universal positive lower bound on $R$.

Use Pauli $Z_i$ for multiplication by sign $x_i$ and $X_i$ for flipping it.
The vector $|h\rangle$ has entries $2^{-n/2}h(x)$, so its squared norm is
$\mathbb E h^2$. The Walsh basis diagonalizes all $X_i$ with eigenvalues
$(-1)^{1_{i\in S}}$. All measurements below specify mathematical
expectations or ideal independent samples. Preparing the state may be costly.

* The **function state** is $|f-\mathbb Ef\rangle/\sqrt V$. Reading every
  $X_i$ together draws a nonempty mask with law $p_S=w_S/V$.
* The **response state** at pivot $i$ is proportional to
  $\int_0^1 |g_{i,t}\rangle\langle g_{i,t}|\,dt$ where
  $g_{i,t}=\partial_i F(\sqrt t\,x)$ for the multilinear extension $F$.
  Normalize by the integrated squared norm $A_i$ and omit inactive pivots.
  The pivot label matters. Draw it with probability $A_i/V$, read the
  $X$ outcomes and put the pivot back in the mask. This also gives $p$.
  Indeed $S\ni i$ contributes $w_S\int_0^1 t^{|S|-1}dt=w_S/|S|$,
  once at each of its $|S|$ pivots. This equality concerns mask samples.
  It does not identify the density matrices.

The joint measurement can answer a compression question which even **all
two-site reduced states of the function state** cannot, as §4 shows.
That obstruction makes no assertion about access to all pivot-conditioned
states or arbitrary sequences of interventions.

## 2. Hidden order in the derivative example

Take [MATH-018](../math018/PROOF.md) on $N+1$ signs. Replace every logical
sign by $Y_j=x_{j,0}x_{j,1}$ on disjoint pairs, forming $\widetilde f$.
These products are uniform independent signs. The substitution doubles
the degree, preserves variance, replicates every influence twice and
multiplies $R$ by four. At one physical pivot $(i,0)$,

$$
\widetilde g_{(i,0),t}=\sqrt t\,x_{i,1}\,g_{i,t^2}(Y).
$$

With $s=t^2$ each pivot's integrated energy halves. Leakage relative to
any pulled-back event is unchanged after integration, using the time
change for events that depend on radius. On the other $N$ pairs the
diagonal law weights inputs by the integrated logical response square.
Each logical sign has mean zero under this law by global reversal of
the odd response. A product of one to three distinct physical spins
averages to zero. Either it cuts a pair, or it is one complete pair.
Four spins comprising two complete pairs can have nonzero expectation.

A simultaneous flip of both members of a nonpivot pair fixes the row,
so its $XX$ correlation is one. A flip across pairs negates two logical
signs. Let $a=1/4$, $d=128$, $N=1536$ and
$c_j=a^j$ for odd $1\le j<d$, zero otherwise. Omitting a common scale,
put $B=\sum_j\binom Nj c_j^2/(j+1)$.
The cross-pair flip expectation is

$$
C_X=1-4\sum_{j=1,3,\ldots,d-1}\binom{N-2}{j-1} c_j^2/((j+1)B).
$$

This counts masks touching exactly one of the two logical positions.
Multiplying the logical row by $Y_uY_v$ instead toggles two Fourier
indices. With $k$ hits in the pair and $r=j+2-2k$, the physical
four-spin diagonal expectation is

$$
C_Z=\frac1B\sum_{j=1,3,\ldots,d-1}\sum_{k=0}^2
\binom2k\binom{N-2}{j-k}c_jc_r\frac{2}{2+j+r}.
$$

Impossible counts contribute zero. The values are $C_X\approx0.780716$,
$C_Z\approx0.219282$, with collective second moment
$\mathbb E_Q[(\sum Y_j)^2]/N=1+(N-1)C_Z\approx337.597$.
Here $Q$ denotes the normalized diagonal response law.

**Discovery with a gap.** Read all nonpivot physical $X$ outcomes on
each fresh copy and group identical histories. True partners always
agree. For $m$ copies, any pair of distinct logical labels has collision
probability $((1+C_X)/2)^m$. A union bound over $\binom N2$ choices is
below $0.001$ at $m=180$. This assumes the pivot block is excluded and
ideal sampling. A lone parity of every sign has no separating gap.
Fresh copies are essential to this calculation. These commuting flip
measurements do not demonstrate an advantage for alternating instruments.

## 3. A reduction for the optimum influence question

Fix a partition into disjoint blocks, each of size at least $r\ge2$.
For a sampled mask let $K$ count blocks cut by the mask, meaning some
but not all members were selected. Define $\beta=\Pr[K=0]$. A single
full $X$ readout tests this condition for any fixed partition. For pairs,

$$
\mathbb E K = \tfrac12\sum_{ij\text{ paired}}(1-\langle X_i X_j\rangle),
\qquad \beta\ge1-\mathbb E K.
$$

The expectations are in the function state. This is the double-flip
cost of [MATH-011](../math011/PROOF.md) divided by $V$. The issue is
how often multiple failures coincide.

Let $h$ be the conditional expectation given the product within each
block, regarded as a function of independent signs. Conditional
averaging kills each partially selected block by flipping a selected
and an unselected sign together. It preserves every union of blocks,
giving a distinct logical character. Hence

$$
|h|\le1,\quad W=\operatorname{Var}h=\beta V,\quad
D=\deg h\le\lfloor d/r\rfloor,\quad M(h)\le M.
$$

The last bound uses any representative of the block. Consequently
for $\beta>0$,

$$
R(h)\le \left(\frac{\lfloor d/r\rfloor}{d\beta}\right)^2 R(f).
$$

**Reduction.** It suffices to prove Song–Yue on functions for which
every such partition has $\beta\le\lfloor d/r\rfloor/d$ for every
$r\ge2$. Otherwise compress along a violating partition. The ratio
strictly decreases and the positive degree at least halves. Repeat
until no partition violates the threshold. An infimum of zero would
therefore also occur on this restricted class. The proof gives no
efficient search for the best partition. Equality at the threshold
also permits a nonincreasing step when the retained mass is positive.
Merely detecting a hidden pair gives no such certificate.

**Finite perturbation test.** For a fixed pair partition
consider $L(z)=\mathbb E[z^K]$, $0\le z\le1$.
Apply an independent double flip on each pair with probability
$(1-z)/2$. The centered normalized autocorrelation is exactly $L(z)$
by the Walsh expansion. Thus $L(0)=\beta$, $L(1)=1$, $L'(1)=\mathbb E K$
and $L''(1)=\mathbb E[K(K-1)]$. A single slope at equilibrium can miss
a large difference in the response to finite perturbations. Furthermore
$L(z)-z\le\beta\le L(z)$ since $0\le z^k\le z$ for $k\ge1$.
This gives a classical randomized joint test via pairs of function
evaluations if the centering and normalization are available. Small
variance can make relative accuracy expensive.

## 4. Same two-site states, different compressibility

We construct two balanced Boolean functions of the same degree on the
same coordinates. Every one- and two-site reduced density matrix agrees,
including measurements in arbitrary local bases. A specified perfect
matching retains $17/32$ versus zero variance. This is a failure of
identifiability even if one can search all allowed partitions, as shown
in the post-panel argument below.

### Two distributions of defects

Number seven positions modulo seven. In one list of 15 rows use eight
empty subsets and the seven translates of $\{0,1,3\}$. In the other
use each singleton twice and one full set. Every point appears three
times and each pair once on both sides. The six nonzero ordered
differences of the triple are distinct. Thus the defect indicators
agree in every one- and two-position law. Repeat each list 17 times
and append one full set to each, giving 256 rows indexed by eight bits
$u$. The fraction of empty rows is $136/256$ versus zero.

### Realize the lists on a uniform cube

All binary words below denote subsets of physical signs. A one includes
the corresponding sign in a product. Group consecutive signs into pairs.
Use the same matching everywhere.

1. The 17 selector bits are the products of 17 sign pairs in binary
   notation. They select $a=(u,r,o)$, where $u,r$ each have eight bits
   and $o$ is one bit. Use zero for a positive product.
2. The data word has seven four-site groups. Put $1100$ at an ordinary
   position and $1010$ at a defective position. Complement the entire
   28-site word when $o=1$. Each defect cuts two pairs.
3. Append labels for $r$ and $r\oplus u$. Encode each bit by $1100$
   or $0011$. All label pairs are intact. This yields a payload mask
   $W_a$ of weight 46 on 92 sites.
4. Output the product of the signs in $W_a$. Conditional on the address,
   this is a nonconstant parity. Thus the function is balanced and
   Boolean, with $V=1$.

Two different $(u,r)$ differ in at least one label bit, changing at least
four sites. With fixed $(u,r)$ the two orientations differ in 28 sites.
In particular all payloads are distinct. Expanding each address indicator
in Walsh characters gives one mask for every address $a$ and every
subset $T$ of selector pairs, with coefficient
$2^{-17}(-1)^{a\cdot T}$. Its support is $W_a$ together with the pairs
in $T$. There is no collision. The largest size is $46+34=80$ and a
Fourier measurement gives independent uniform $a,T$. Every site has
inclusion probability $1/2$ by orientation, uniform labels or uniform
$T$, so $M=1/2$ on both sides. The examples have $R=3200$ and do not
approach a refutation of Song–Yue.

### Why all two-site measurements agree

Compute reduced matrices in the local Walsh basis. A matrix element
survives the partial trace only if the two masks agree off the observed
sites. Different payloads have distance at least four. For a common
payload, distinct masks can differ on at most two sites only by toggling
one whole selector pair. In that case both observed sites are used up
by this pair. The off-diagonal sum vanishes by averaging $(-1)^{a_j}$
over all addresses. Thus every reduced matrix of size at most two is
diagonal in this basis.

Its entries are inclusion probabilities. Selector masks are independent
of payloads. Any two data positions depend on at most two defects and an
independent orientation. The label words have the same joint law since
$(r,r\oplus u)$ is uniform. Each individual label bit is fair conditional
on $u,o$, so data-label marginals also agree. This exhausts the diagonal.
The same conclusion holds after changing local bases.

In contrast $K=2|D_u|$ for defect set $D_u$. The matching detects empty
rows exactly. In §3 the two autocorrelations are

$$
L_A(z)=\frac{17(8+7z^6)+z^{14}}{256},\qquad
L_B(z)=\frac{17(14z^2+z^{14})+z^{14}}{256}.
$$

Values, slopes and second derivatives agree at one. The common first
two moments of $K$ follow from the incidence counts alone. The values
at zero separate. For A, the ratio bound after projection is at most
$(16/17)^2 R$ despite the inconclusive pair scores. B projects to zero.

### Post-panel attack · let the pairing change

Could B also pass the §3 test under some other partition? In fact **B
satisfies every restriction in the reduction**. This strengthens the
fixed-matching separation. A passes a strict descent test, whereas
no allowed partition certifies strict descent for B using that threshold.

First take $r=2$, permitting blocks larger than pairs. Suppose
$\beta>1/2$. Any two sites in one block must agree in Fourier membership
with probability greater than $1/2$ since they agree on every surviving
mask. Each selector bit is duplicated and independent of all other
selector bits and the payload. An individual label site is fair given
$u,o$. Thus a data site cannot share a block with a selector or label
site.

Split the data sites into the fourteen ones and fourteen zeros of the
undefected template (seven copies of $1100$). Two sites on opposite
sides can agree only if at least one deviates from its template value
after applying the common orientation. A given site deviates with
probability at most $52/256$ by counting defective addresses. Thus
cross-side agreement is at most $104/256<1/2$. Every data block stays
on one side. On a singleton-defect address each side has exactly one
minority site. That site has no same-valued companion within its side.
No such mask survives. Only $18/256$ of B's addresses are left, a
contradiction.

For $3\le r\le80$, condition on the payload. Link two selector bits
if some block contains sites of both. Every connected component that
touches a payload site through a block has its common value fixed, or
the constraints are inconsistent. Each free component uses at least
$r$ of the 34 selector sites, since it contains a whole block. There
are at most $\lfloor34/r\rfloor$ free bits out of 17 independent bits.
Thus $\beta\le 2^{\lfloor34/r\rfloor-17}$. At $r=3$ this is $1/64$,
below $26/80$. At $r\ge4$ it is at most $1/512$, below $1/80$. Larger
widths than the degree retain no nonempty mask.

This proves failure of the sufficient test on B. It does not rule out
other improvements, for example through a smaller actual projected
maximum influence or a different class of representations. The two
functions themselves already have large individual influences.

### The survival gap approaches one

For any prime $q$, take the points and lines of the projective plane
over the field of $q$ elements. Explicitly the points are the
one-dimensional subspaces of a three-dimensional vector space and
lines the two-dimensional subspaces. Counting nonzero vectors modulo
scalar gives $L=q^2+q+1$ points, and counting kernels of nonzero forms
gives the same number of lines. Each line has $q+1$ points, each point
lies on $q+1$ lines by passing to the quotient, and distinct points span
one line. Use $q^3$ empty rows and all lines versus $q$ copies of each
singleton and one full row. Both lists have $q^3+L=qL+1$ rows, with
identical first and second incidences. Repeat whole lists up to the
largest multiple fitting in $2^k$ rows and pad both with full rows.
Use $L$ positions and $k$-bit labels in the same construction.
For large enough $k$ the first survival fraction is arbitrarily close
to $q^3/(q^3+L)$, while the second stays zero. Taking primes to infinity
proves the assertion. The functions grow in degree along this sequence.

## 5. Replicas and the limits of the analogy

For two independent samples $x,y$ from the same spin law $Q$, put
$u=N^{-1}\sum_j x_jy_j$. Expanding gives

$$
N^2\mathbb E u^2=\sum_{i,j}(\mathbb E_Q x_ix_j)^2.
$$

This is the two-replica idea used in [spin-glass correlation studies](https://arxiv.org/abs/1312.7325).
Squaring prevents cancellation of opposite pair signs. It cannot restore
missing order. In the lifted response on the $2N$ nonpivot sites the
off-diagonal terms all vanish. The logical pair products recover them.

There is also an influence certificate. For independent Fourier masks
$S,T$ with law $p$,

$$
B=\mathbb E|S\cap T|=\sum_i I_i^2/V^2\le dM/V,
\qquad R\ge dB/V.
$$

Indeed $\sum_i I_i\le dV$. Hence a refuting sequence needs
$B=o(V/d)$, and by §3 it can also be chosen resistant to every indicated
degree reduction. The two conditions are necessary for that reduced
sequence. We have not proved their incompatibility. The replica bound
alone is weaker than knowing the largest marginal.

At [Sun–Earth L2](https://science.nasa.gov/solar-system/resources/faq/what-are-lagrange-points/)
the two gravitational pulls add to provide the required centripetal
acceleration. The rotating-frame equilibrium has unstable directions,
and [Webb uses station keeping](https://jwst-docs.stsci.edu/jwst-observatory-characteristics/jwst-orbit)
around L2. The mathematical parallel is the information lost by checking
only a local response. Here $z$ controls a random perturbation, not a
time evolution. Neither gravitational interference, a physical glass
phase nor a quantum speedup is inferred.
