# How many response derivatives reveal a collective constraint?

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Verification map](README.md). We use the classical approximate-degree
method for OR, including the square nodes of
[Špalek](https://arxiv.org/abs/0803.4516). The additional task here is
realizing the obstruction by bounded functions with matched local states.
No literature priority is claimed.

## 1. The decision problem

Let $f$ be nonconstant on uniform independent signs, $|f|\le1$, with
actual degree $d$ at most a supplied budget $D$. Write $V$ for variance,
$I_i=\sum_{S\ni i}\widehat f(S)^2$, $M=\max I_i$ and $R=d^2M/V^2$.
[Song and Yue](https://hexagonmath.org/pdf/2612.03302v1) ask for a
uniform positive lower bound on $R$.

Draw a nonempty mask $S$ with probability $\widehat f(S)^2/V$.
For a prescribed partition into blocks of width at least two, write
$\beta$ for the probability that $S$ is a union of blocks. As in
[MATH-019 §3](../math019/PROOF.md), condition on the product of signs
in each block. Every partial block cancels, so the resulting bounded
function has variance $\beta V$, degree at most $\lfloor d/r\rfloor$
for minimum width $r$, and maximum influence at most $M$ by using one
representative of each block. For $\beta>0$ its ratio is at most

$$
R\left(\frac{\lfloor d/r\rfloor}{d\beta}\right)^2.
$$

**Promise problem.** Distinguish $\beta\ge3/4$ from $\beta\le1/2$.
The upper promise guarantees strict improvement. The lower one does
not exclude improvements by other means. We study two exact data models.

1. Know the derivatives through order $t$ at the unperturbed endpoint
   of the response in §2 for this partition.
2. Know every reduced state on at most $t$ physical sites of the real
   unit vector with amplitudes $2^{-n/2}(f(x)-\mathbb Ef)/\sqrt V$.
   Equivalently, know every observable supported on at most $t$ sites.
   A marginal is obtained by tracing out the other sites.

**Claim.** In either model the necessary and sufficient worst-case order
is $\Theta(\sqrt D)$ as $D$ grows. We count maximum order, granting all
data of that order and lower exactly. This says nothing about the
number of samples, precision, or efficient search over partitions.
Even the second model cannot tell below that scale whether **any**
partition passes the strict MATH-019 threshold in the examples of §5.
The upper bound concerns a constant gap, not exact comparisons at a
threshold. Exact degeneracy at the threshold is outside this distinction.

## 2. A perturbation for unequal blocks

Connect each block by a path through its sites. Independently toggle
both endpoints of each edge with probability $(1-z)/2$, $0\le z\le1$.
A site toggled twice is unchanged. For the resulting flip set $F$,
let $K$ be the number of path edges with exactly one endpoint in $S$.
Orthogonality on the input and independence of edge choices give

$$
L(z)=\frac{\mathbb E[(f(x)-\mathbb Ef)(f(x^F)-\mathbb Ef)]}{V}
=\mathbb E[z^K],\qquad L(0)=\beta.
$$

An edge crossing contributes mean sign $z$. A connected block has no
crossing exactly when membership is constant. Each selected site touches
at most two edges, so $K\le C=2D$, or $C=D$ for a matching.
For larger blocks $K$ counts crossing edges rather than split blocks.

The derivatives $L^{(j)}(1)$ give falling factorial moments. Equivalently
$\log L(e^u)$ generates the cumulants at $u=0$. These data convert in
both directions through the same order since $L(1)=1$. In the physical
flip probability the derivatives change by factors $(-2)^j$.
This is our nonlinear response observable.

In the Walsh basis, obtained by a local change of basis at each site,
mask membership is measured by the local flip operator. Its eigenvalue
is negative on members. A product of $j$ edge-crossing indicators uses
at most $2j$ sites, so all site marginals through $2j$ determine the
$j$th moment. This holds even for overlapping edges.

**Finite perturbation.** For $0\le z\le1$,
$\beta\le L(z)\le\beta+z(1-\beta)$. A single exact value at $1/8$
therefore separates the promises. This response is a collective query,
not a low derivative at one. Given independent full Fourier outcomes,
the fraction with zero cuts also estimates $\beta$ directly.

## 3. A nonnegative polynomial filter

Let $T_m(\cos\theta)=\cos(m\theta)$, $m\ge1$. For $x=1-2k/C$ put

$$
P_m(k)=\frac{1-T_m(x)}{m^2(1-x)},\qquad P_m(0)=1.
$$

The quotient is a polynomial of degree at most $m-1$. Indeed with
$U_0=0,U_1=1$ the recurrence $U_{j+2}=2+2xU_{j+1}-U_j$ gives
$(1-x)U_j=1-T_j$ and $U_j(1)=j^2$. Thus $P_m=U_m/m^2$ including the
endpoint. For every integer $1\le k\le C$, $|T_m(x)|\le1$ gives
$0\le P_m(k)\le C/(m^2k)$. Hence

$$
\beta\le E_m:=\mathbb E P_m(K)\le\beta+C/m^2.
$$

Take $m=\lceil\sqrt{8C}\rceil$. If $E_m>5/8$, strict ratio descent
is certified since $\beta>1/2$. If $E_m\le5/8$, the upper promise is
impossible. This proves the upper bound. To evaluate $E_m$ use the
falling factorial basis, or explicitly
$\sum_{j=0}^{m-1}\Delta^jP_m(0)L^{(j)}(1)/j!$ by Newton interpolation.
Large cancellations can make numerical estimation delicate.

## 4. Matching the responses

Fix an integer $s\ge2$, put $c=16$, $N=cs^2$, and use the nodes

$$
H=\{0,1,c,4c,\ldots,s^2c\}.
$$

Normalize the signed weights $w_x\propto1/\prod_{y\in H, y\ne x}(x-y)$
by $w_0=1$. Lagrange interpolation, comparing leading coefficients of
degree $s+1$, gives $\sum_x w_x p(x)=0$ for degree at most $s$, and
a nonzero value in degree exactly $s+1$. Signs alternate, and

$$
|w_{ci^2}|=\frac{2}{ci^2-1}\frac{\binom{2s}{s-i}}{\binom{2s}{s}},
\qquad |w_1|=\prod_{i=1}^s\frac{ci^2}{ci^2-1}\ge1.
$$

For the first identity split $|i^2-j^2|$ into $|i-j|(i+j)$ in the
denominator. Since $\sum_{i\ge1}1/i^2\le2$ by integral comparison, the
common positive and negative total $A$ is at most $1+4/(c-1)=19/15$.

Turn each side into a distribution by dividing by $A$. Given $x$ choose
a uniform defect set of size $x$ among $N$ positions. For $j$ distinct
positions with $h$ prescribed hits the probability of a particular
pattern is $(x)_h(N-x)_{j-h}/(N)_j$ conditional on $x$, with falling
factorials. The sides therefore agree on every $j\le s$ positions.
Equal scalar counts alone without uniformization would not suffice.

**Realization by fair bits with linear overhead.** Multiply the signed
weights by the least integer making every $w_x/\binom Nx$ integral.
The common list length $T$ has $O(N)$ bits. To see this, a sufficient
multiplier is

$$
\binom{2s}{s}\prod_{i=1}^s(ci^2-1)\cdot\mathrm{lcm}(1,\ldots,N).
$$

Every binomial $\binom Nx$ divides that lcm by counting prime powers
in the factorials, each floor difference contributing at most one.
The lcm is at most $8^N$ by induction. For $N\ge2$ it divides the
product of the lcm through $\lceil N/2\rceil$ and
$\binom N{\lfloor N/2\rfloor}$ since each larger prime power contributes
one more prime factor to the binomial. Apply $\binom N{\lfloor N/2\rfloor}
\le2^N$ and $3\lceil N/2\rceil+N\le3N$. The other factors cost
$O(s\log(s+1))$ bits.

Take $k=\max(N,\lceil\log_2(32T)\rceil)$. Repeat whole lists and pad
the remaining fraction, at most $1/32$, with the full defect set on
both sides. All moment equalities and the first separation persist.
Side A has empty probability at least $465/608=(31/32)(15/19)>3/4$.
Side B has no empty set and at least that much singleton probability.
With $K=2x$ the first separating derivative is exactly $s+1$.
At $z=1/8$ the responses differ by at least $47/64$.

## 5. From matched laws to balanced Boolean functions

A list index written directly into selector bits can leak through
off-diagonal observables. The following masking step addresses that
problem. All binary vector operations in this section are modulo two.

### Linear maps for the address and labels

Use a uniform selector $a$ of $2k$ bits. Choose linear maps
$U:a\mapsto(u,o)$ of rank $k+1$ and $J:a\mapsto$ a string of $16k$
bits. We require two properties.

* Different selectors have labels $Ja$ at Hamming distance greater than $s$.
* Any selection of at most $s$ bits among $(a,Ja)$ is uniform independent
  of $(u,o)=Ua$, with the selected bits jointly uniform.

Here $u$ indexes the padded list and $o$ is a fair orientation bit.
The maps exist by choosing their rows independently and uniformly.
Put $B=\sum_{j=0}^s\binom{18k}j\le(18k+1)^s\le2^{k/2}$.
Indeed $s\le\sqrt k/4$ and $\log_2(18k+1)\le2\sqrt k$ at $k=64$
and thereafter by comparing derivatives.

For each nonzero selector difference the label difference is uniform,
giving failure probability at most $2^{2k}B2^{-16k}$ by a union bound.
A nonempty dependence among the rows of $U$ together with at most
$s$ rows from the identity and $J$ has probability $2^{-2k}$ for a
fixed combination involving a random row. An identity-only dependence
is impossible. Sum over at most $2^{k+1}B$ combinations. The two
bounds sum to less than one. Full row rank gives the stated joint
uniformity. The same maps serve both functions.

### Sign functions

Use the products of $2k$ disjoint sign pairs as the selector $a$,
with positive product encoded as zero. Build a binary payload mask
$W_a$ on further physical sites as follows.

* At each of $N$ positions put $1100$ ordinarily or $1010$ for a
  defect at address $u$. Complement all these words if $o=1$.
* Append $1100$ or $0011$ for each label bit of $Ja$.

A one selects a physical sign. Output the product of the selected
payload signs. Each output is balanced Boolean since each payload is
nonempty. Within each word pair the first two and last two sites.
Together with selector pairs this is the prescribed matching.

Expand the selector indicators in Walsh characters. Each selector $a$
and subset $T$ of the selector pairs gives a distinct mask consisting
of $W_a$ and the pairs in $T$, with coefficient
$2^{-2k}(-1)^{a\cdot T}$. Indeed distinct labels give payload distance
greater than $s$. Thus the Fourier outcome uses independent uniform
$a,T$, and each physical site has inclusion probability $1/2$.
There are $68k+4N$ sites, degree $d_0=36k+2N=\Theta(s^2)$,
variance one and $M=1/2$. Each defect splits two pairs and nothing
else splits a pair. This realizes §4 exactly.

### Equality of every reduced state through s sites

Trace in the Walsh basis. Distinct payloads cannot agree on the
unobserved sites. Thus only terms with the same $a$ contribute.
A diagonal entry averages an indicator of a pattern on observed payload
bits, times the common selector probability. At most $s$ observed data
positions have the same law by §4. The orientation is fair and the
observed label bits are independent of the index and orientation,
so the whole observed pattern has the same law.

For an off-diagonal entry involving distinct $T,T'$ every pair of their
symmetric difference must be fully observed. The sign is
$(-1)^{a\cdot(T\triangle T')}$. The corresponding nonempty set of
selector bits together with the observed label bits uses at most $s$
bits. The second property of the maps makes this sign mean zero even
given the observed labels, index and orientation. Thus all off-diagonal
entries vanish. A local change of basis preserves equality. In
particular, the result covers arbitrary local measurement bases, not
only the diagonal statistics used for the response.

### Let the partition change

On side B every position is defective with probability at most
$1-(465/608)(1-1/N)<1/4$, by uniformity and $N\ge64$.
For any partition with minimum width two, survival above half forces
every two sites in a block to agree in mask membership more often
than half the time. Data sites cannot share a block with labels or
selectors by independence and fairness. Separate data sites according
to their values in the defect-free, uncomplemented template. Opposite
sides agree only if one site deviates from its oriented template,
with probability less than half by the union bound. Each block must
stay within one side. A singleton defect leaves exactly one minority
site on each side, so such an address cannot survive. This leaves
less than one quarter of the mass, a contradiction.

For minimum width $r\ge3$ condition on the entire payload. The $2k$
selector membership bits are independent and duplicated. Link them
when their sites share a block. A component touching the payload is
fixed or inconsistent. Each free component accounts for at least $r$
selector sites. Survival is at most
$2^{\lfloor4k/r\rfloor-2k}\le2^{-2k/3}<1/(38k)\le1/d_0$
for $k\ge64$. For $r>d_0$ it is zero. Thus no partition passes the
strict threshold of §1 on B, while the displayed pairing passes on A.

Since $s$ is arbitrary and $d_0\le C_0s^2$ for an absolute constant,
choose $s=\lfloor\sqrt{D/C_0}\rfloor$ for sufficiently large budgets.
This proves the lower bound in both data models. The construction
requires no claim of numerical hardness for any individual instance.

## 6. Post-panel attack · can small individual influences remove the obstruction?

We can keep variance bounded below and send $M$ to zero, at a degree
cost. Repeat §§4–5 with $c=64$, $N=64s^2$. The same proof gives
$A\le67/63$ and side A survival at least
$(31/32)(63/67)=1953/2144$. Write $d_0$ for the new base degree.

For odd $m\ge1$ put $h=m^2$ and compose $h$ disjoint copies of each
side with the outer function on independent logical signs

$$
G(y)=\sin\!\left(m\arcsin\!\left(\frac{\sum_{j=1}^h y_j}{2h}\right)\right).
$$

It is bounded and odd. The sine multiple-angle formula gives degree
$m$ for odd $m$, with nonzero leading coefficient. Expanding the
leading power of the sum gives a nonzero coefficient on any $m$
distinct signs. Thus multilinear reduction preserves this degree.

Put $X=\sum y_j/(2h)$ and $Y=m\arcsin X$. On $|X|\le1/2$,
$|X|\le|\arcsin X|\le 2|X|/\sqrt3$. The second and fourth moments
of the sign sum are $h$ and $3h^2-2h$. Hence
$\mathbb E Y^2\ge1/4$, $\mathbb E Y^4\le1/3$.
Taylor's theorem for $\cos(2Y)$ gives $\sin^2 Y\ge Y^2-Y^4/3$,
so $V=\mathbb E G^2\ge5/36$. The derivative in any one real input
has magnitude at most $m/(\sqrt3 h)$ throughout the box. Therefore
$I_j(G)\le1/(3h)$ and total influence is at most $1/3$.

On Fourier sampling, first draw a nonempty outer mask proportional to
squared coefficients, then independently draw one inner mask in each
active copy. The factorization follows by expanding products, since
the inner functions are centered on disjoint blocks. It gives the
following properties.

* Degree $md_0$, variance $V$ and maximum influence
  $M=I_1(G)/2\le1/(6h)$ by symmetry. In particular $M\to0$.
* All reduced states through $s$ sites still agree. Distinct outer
  masks differ on an entire active copy whose minimum mask size
  $32k+2N$ exceeds $s$. Those cross terms vanish in the partial trace.
  For equal outer masks use the tensor product of the inner marginals.
* Use the prescribed matching in every copy. Side B has zero survival.
  For A the union bound on active copies gives variance loss at most
  $(191/2144)\sum_j I_j(G)\le191/6432<V/4$. Thus survival exceeds
  $3/4$. For this matching the response is the probability generating
  function of outer mask size evaluated at the inner response. Equal
  derivatives through $s$ persist by composition.
* Since $h I_1(G)\ge V$, we have
  $R=(md_0)^2M/V^2\ge d_0^2/(2V)\ge d_0^2/2$.
  The example does not approach a refutation of Song–Yue. The order
  lower bound here is in terms of $d_0$, not the enlarged degree
  as $m$ grows. Only the specified matching is needed in this extension.

## 7. The cost of a collective perturbation

For any random flip set $F$ independent of the evaluation input, let
$B=\mathbb E|F|$ and let $L$ denote the normalized centered correlation.
Using an independent Fourier mask,

$$
(1-L)V=2V\Pr[|F\cap S|\text{ odd}]
\le 2\sum_i \Pr[i\in F]I_i\le 2BM.
$$

If $BV\le c d^2$ then $1-L\le2cR$. This is the budget relevant to
Song–Yue. A global perturbation can be expensive, even when its response
is a single number. Randomizing the set cannot beat the best ratio
of response loss to cost of a single flip, since that ratio is at most
$2M/V$, attained by a maximally influential singleton. This argument
does not cover an input-dependent adaptive intervention.

Consequently a refuting sequence can be reduced as in MATH-019 to
resist every strict retention certificate. On every path partition
of width at least two it then has $L(0)\le1/2$, yet every perturbation
of expected cost $O(d^2/V)$ has $L\to1$. By the filter, its exact
order-$O(\sqrt d)$ data would reveal this global response up to constant
error. The unresolved step is to extract an affordable witness from it,
or show why global change can evade all affordable perturbations.

## 8. Physical motivation and limits

* [Haldane-chain string order](https://doi.org/10.1103/PhysRevB.54.4038)
  motivates testing a joint constraint across many sites. We assume no
  Hamiltonian, spatial metric, or topological phase.
* [Nonlinear molecular spectroscopy](https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Nonlinear_and_Two-Dimensional_Spectroscopy_%28Tokmakoff%29/03%3A_Third-Order_Nonlinear_Spectroscopies/3.04%3A_Pump-Probe)
  motivates comparing successive response coefficients with a finite drive.
  Our probe is static and has no pulse timing or dissipation.
* [Higher conserved-charge fluctuations in lattice QCD](https://arxiv.org/abs/1805.04445)
  motivate mixed derivatives and cumulants. The strangeness variable
  in such calculations is distinct from conjectured stable strange
  quark matter. Our log generating function counts cuts and makes no
  prediction about either material system.
