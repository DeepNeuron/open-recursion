---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
---

# PARALLAX-MATH-036 — Distributed Memory and Temporal Coherence

**A relay can accumulate independent inputs at unchanged degree.**
Read the nine-cell chain before each update. Its receiver sees every
initial bit once. Their average has the same degree as one input.
The price is a clock and an accumulator. A single Boolean register
has a sharp nine-input alignment ceiling of **341/256**.

**Monotone accumulation misses the wave by a large margin.**
For the fixed 441-block problem, monotonicity of even the *mean decoded
layer response* forces physical degree at least **240**. For readouts
of decoded signs alone the exact monotone minimum is **315**.
Without monotonicity the [known construction](../math027/README.md)
uses degree 89.

At degree 81 any solution must have expected cumulative downward
movement **above 7.02925** on a random increasing input chain. The
output lies in $[-1,1]$. One full fall costs two units. Thus a single
overshoot and recovery cannot suffice. This is about varying the
inputs of a completed computation. It imposes no particular sequence
of intermediate processor states.

| Test | Aligned response |
|---|---:|
| Equal average of any number of signs | 1 |
| Optimal single Boolean register on nine fresh inputs | 1.33203125 |
| All monotone readouts at physical degree at most 81 | < 4.60131 |
| Best sign-only readout at physical degree at most 81 | 8.21791668 (rounded) |
| Required by the 441-block wave | 9.26922933 (rounded) |

The last three rows concern the fixed 441-block wave. The register and
sign-only rows give matching optima in those specific models. The unrestricted interval
**81–89** is unchanged. The general Song–Yue conjecture remains open.

## 1. Memory at the receiver

Use [the directed path](../math035/README.md#sending-a-bit-by-local-flips)
from 351 to 303. These are controllable three-rhombus moves on disjoint
hexagons. Matching defects are allowed. The update is synchronous with
fixed direction and a clamped source. Index the cells from zero.
The state is $s_i(t)=s_{\max(0,i-t)}(0)$ by induction. The samples at
cell 8 for $t=0,\ldots,8$ therefore form the reversed input list.
The ninth sample is the first appearance of the source.
The same proof applies to a chain of any length when available.

For independent decoded signs $X_i$, let $S=\sum_i X_i$. Define the
alignment of a bounded readout $Y$ by $b=\mathbb E[YS]$. The average
$S/n$ has $b=1$, variance $1/n$ and physical degree 9. For independent
four-leaf flags the analogous average has degree 4. Each partial sum
divided by $n$ stays in the box. A count of positive samples takes
$n+1$ values plus the schedule. This is a multilevel receiver, not an
extra bit implicitly available inside each tile. The count remembers
the sum, not the input order. Exact parity on nine signs has alignment
zero and physical degree 81. Majority on nine has degree 81 too.
Tests enumerate the terminal Walsh coefficients. A Boolean code
for the count can have expensive individual bits. We charge the
reduced scalar output, as required by the Fourier problem.

### One running bit, arbitrary gates

Start with a constant sign. At each time apply any deterministic
two-input truth table to the current register and the next fresh sign.
The gate may depend on time. There is no rereading and no other memory.
Write $m=\mathbb E Y$ and $b=\mathbb E[YS]$ for the current prefix.
If the gate is $A+BY+Cx+DYx$, then independence gives

$$m'=A+Bm,\qquad b'=Bb+C+Dm.$$

Let $(u_0,v_0)=(0,1)$ and
$u_{t+1}=(1+v_t)/2$, $v_{t+1}=1+u_t/2$.
Inductively $|b|\le u_t$ and $|b|+|m|\le v_t$.
[Memory.lean](Memory.lean) checks all 16 gates at once, including
gates that discard history, and the auxiliary inequalities for the
envelope. Its integers have common scale $4^t$. Thus $u_t<4/3$ for
every finite length. Alternating max then min after loading the first
sign attains $u_9=341/256$ by exhaustive evaluation. The full nine-way
coefficient is nonzero. External randomness independent of the inputs
cannot improve the expectation since one can fix the random tape.
This bound does not apply to a network with hidden storage or feedback.

### Direct Song–Yue test

For a nonconstant bounded output use [the previous normalization](../math025/PROOF.md),
$R=D^2M/V^2$ with variance $V$ and maximum physical influence $M$.
Each selected decoded block has maximum internal influence $1/2$.
Conditioning on the other blocks multiplies the logical influence by
this factor.

**Linear memory.** For $Y=c+\sum w_i X_i$ with arbitrary real weights,
the box implies $\sum |w_i|\le1$. Put $m=\max |w_i|$. Then
$V=\sum w_i^2\le m$, $M=m^2/2$ and $D=9$. Thus $R\ge81/2$.
Equal averaging attains this for every length. The variance loss
exactly offsets the small influences in this ratio.

**One-bit memory.** A deterministic fold on $k$ essential fresh signs
has exact logical degree $k$. A truth table using both inputs has
nonzero mixed contrast. Multiplication of the previous register by
the fresh sign therefore extends its full-support coefficient.
A unary or constant gate copies, negates or resets the support.
This is induction starting at a constant and includes parity gates.
Hence $D=9k$. By summing squared Walsh coefficients, total logical
influence counts each nonconstant term at least once. It is at least
$V$ and at most $2kM$. Since $V\le1$, this gives $R\ge81k/2$.
This assertion concerns the deterministic terminal bit, before any
averaging over random tapes.

For the two equal-alignment sign-only witnesses constructed below,
the ratios are **57.61152–57.61153** at degree 99 and
**589.84123–589.84124** at degree 315. These are examples, not
extrema of the ratio. Python sums the squared outputs over all layers
and uses the binomial mean of the squared adjacent difference divided
by eight for $M$ (440 other signs). [Ratio.lean](Ratio.lean) checks
the mixed contrast and the inequalities after clearing denominators.
The real-weight argument and the Fourier identities are written proofs.

## 2. What a strong response needs

Now use the [fixed wave](../math026/PROOF.md) and allow any unit-bounded
physical readout $H$ of degree $D$. Its prescribed projection on
levels 6–9 fixes $b=\mathbb E[HS]$ to

$$
b_* = \mathbb E[S\sin(21\arcsin(S/882))] \in (9.269229,9.269230).
$$

Only this equality of alignments is needed for the lower bounds.
Let $f(X)=\mathbb E[H\mid X]$ and take its mean on each layer of sum
$s$. Denote the odd part of that mean by $p(s)$. An increasing
decoded function has increasing layer means by coupling. Our monotone
bounds require only that $p$ be nondecreasing. The averaging preserves
the unit box and alignment. With $K_j(s)$ the sum of products of $j$
distinct signs on that layer, put

$$
q_j=2^{1-j}\mathbb E[H K_j(S)],\quad
\Phi_j(s)=2^{j-1}K_j(s)/\binom{441}{j},\quad
p(s)=\sum_{j\text{ odd}}q_j\Phi_j(s).
$$

In particular $q_1=b$. By the [homogeneous basis](../math027/PHASE.md),
each signed block costs at least six, so $j\le\lfloor D/6\rfloor$.
For sign-only functions each nonzero character of order $j$ has
maximum degree $9j$ on a distinct block support, so the tighter
limit is $\lfloor D/9\rfloor$. These deductions apply after any
number of relay updates, including feedback, provided the final
function obeys the stated degree and box bounds.

### Exact layer certificates

The functionals below act on odd polynomials. For each odd cap $d$,
solve $L_d(\Phi_j)=\mathbf1_{j=1}$ through $j=d$ in the indicated
basis. [audit.py](audit.py) solves over the rationals using binomial
characters. [Layers.lean](Layers.lean) checks integer numerators by
the monic three-term recurrence. Every weight is positive.

* At $d=9$ use evaluations at $77,-221,337,-415,441$. Their weight
  sum lies between 8.217916 and 8.217917. Interpolating value one
  at all five signed contacts attains the upper bound. Python checks
  every layer and the leading coefficient. Simply saturating the older
  five nodes from MATH-026B overshoots the box near 413.
* At $d=13,33,35$ use $p(441)$ and $p(z-2)-p(z)$ for the listed
  roots $z$ in [audit.py](audit.py). Each difference is nonpositive
  under monotonicity. The endpoint weights are respectively
  4.60130340, 9.21527295 and 9.56513207 rounded.
* To attain each monotone optimum prescribe forward differences
  proportional to $\prod_z((z-1)^2-(s-1)^2)$ on steps $s-2$ to $s$.
  This is an even polynomial of the midpoint. Its roots occur in
  consecutive pairs on the grid, with a possible last root at 441.
  All values are nonnegative. The odd discrete antiderivative has
  degree at most $d$ because differencing odd powers gives a triangular
  basis of even midpoint powers. At $s=1$ take half the central
  increment. Normalize to $p(441)=1$. All charged differences vanish.
  For $d=35$ scale by $b_*/9.565132\ldots$ using the exact endpoint
  weight. Symmetry gives the same singleton coefficient $b_*/441$
  everywhere. Higher odd characters start above level nine. This
  realizes the whole band at degree 315. Degree below 315 allows at
  most odd order 33 on signs alone, which fails.

## 3. How far must the response fall?

Take a uniformly random permutation of the sites. Begin with all
signs negative and switch them to positive one at a time. Let $V$ be
the mean sum of positive drops $(f(X_t)-f(X_{t+1}))_+$.
Every layer is uniform. Convexity bounds the layer mean's downward
variation by $V$. Odd projection also cannot increase it, since
reversing and negating the layer sequence preserves the sum of drops.

At $D=81$ only odd orders through 13 occur. The
[MATH-031 bias test](../math031/PROOF.md#2-recompute-the-signal-threshold)
gives $|q_{13}|<8\cdot10^{-8}$. Use $L_{11}$ with four evaluations
$p(65),p(305),p(433),p(-193)$, followed by the two functionals

$$
p(431)-p(433),\qquad
p(65)-p(193)+p(305)-p(381)+p(433)-p(441).
$$

Write $c_1,\ldots,c_6$ for the weights. Since $0<c_5<c_6$, the
last two weighted terms contribute at most $c_6 V/2$. The intervals
have disjoint interiors and oddness mirrors each drop. The absolute
response to $\Phi_{13}$ is below 4.578465. Hence

$$
9.269229 < b \le \sum_{i=1}^4 c_i+c_6 V/2+4.578465\,(8\cdot10^{-8}),
\qquad V>7.02925.
$$

The sign-only relaxation admits $V<7.02927$ at the exact alignment.
Set the four evaluations to one and the first difference to zero,
and solve with $q_1=b_*$ through order eleven. This control passes
all layers but costs degree 99. Near equality in the relaxation
does not give a physical degree-81 construction.

## 4. Why monotonicity costs at least 240 physical degrees

Assume $D\le239$. Orders above 39 are absent. The order-33 rule
applied to a monotone $p$ gives

$$
b<9.215273+1808|q_{35}|+66967|q_{37}|+1342234|q_{39}|.
$$

The [phase calculation](PHASE.md) bounds these three magnitudes
by $25\cdot10^{-6},10^{-12},10^{-20}$ respectively. The resulting
upper bound is below 9.269229. In particular no implementation with
a monotone decoded response and the prescribed projection can fit
through degree 239. Nonmonotonicity in the decoded response does
not imply that any particular physical switch must be inhibitory.

## Replay and scope

~~~sh
python3 research/parallax/math036/audit.py
python3 -m pytest tests/test_parallax_math036.py -q
bash research/parallax/math036/check-lean.sh
~~~

Lean 4.19.0 checks the shift and sum, gate transition and envelope,
dual rules and leakage arithmetic, the radial and flag interpolation
budgets and the final numerical margins. Python checks the patch
using MATH-035, terminal functions, binomial calculations, witnesses
and adversarial controls. The conditional reduction, random chain
argument, harmonic extraction and interpretation as physical
polynomials are written mathematics. Same-author checks await
external review. No energy model, microscopic matching law or
unrestricted Song–Yue solution is claimed.
