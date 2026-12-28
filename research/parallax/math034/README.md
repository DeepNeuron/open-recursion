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

# PARALLAX-MATH-034 — Quasiperiodic Resonance and Multiscale Transport

**Matching each site only to its own rotated copies cannot suffice.**
Every degree-81 realization of the fixed 441-block wave must have at
least **3,600 distinct interaction edges** between sites with different
four-digit substitution prefixes, more than 4.43 length units apart,
on the sample below. The sum of the magnitudes of the negative decoded
coefficients containing such pairs exceeds **6.813**.

Here an edge means that some nonzero odd Walsh term on the decoded
signs contains both sites. A single term can witness many edges.
A coefficient counts once per test even if it contains many eligible
pairs. Cost below means this absolute coefficient mass or edge count.
Neither measures implementation time, physical degree or squared energy.

| Matching rule | Active sites per sector | Free signs after identification | Pair separation | Required edges | Negative mass above |
|---|---:|---:|---:|---:|---:|
| Arbitrary across rotations | 44 | 89 | unrestricted | 22,968 | 50.063 |
| Different parents, shuffled within groups | 40 | 121 | > 4.43 | 3,600 | 6.813 |
| Different parents, cyclic shift | 20 | 281 | > 6.31 | 100 | 0.385920 |
| Exact copies, outer positions | 12 | 345 | > 7.59 | 6 | 0.030750 |

The bounds hold simultaneously. Their witnesses can overlap, so **do
not add the rows**. With 11 exact positions the scalar obstruction
stops. We have no construction satisfying all the physical conditions.
The unrestricted fixed-wave interval stays 81–89. The general Song–Yue
question remains open.

## 1. A restriction that measures signed cancellation

Use [the fixed wave](../math026/PROOF.md) and the
[homogeneous block basis](../math027/PHASE.md). Let $H$ have the
prescribed levels 6–9, physical degree at most 81 and $|H|\le1$.
Take the odd part under simultaneous sign reversal of the conditional
expectation on the 441 decoded signs. Write it as
$P(X)=\sum_I c_I X_I$. No spatial averaging has taken place.
The minimum physical degree per signed block is six, so $|I|\le13$.
The total linear coefficient is
$b=\sum_i c_{\{i\}}=441a>9.269229$ by the prescribed projection.

Assign a common sign to every site with the same label. Denote the
resulting polynomial on $n$ signs by $P_f$. Identifying signs only
restricts the original box. Let $O_f(I)$ be the set of labels occurring
an odd number of times in $I$. As $X_i^2=1$, the new linear sum is

$$
 b_f=b+\sum_{|I|\ge3,\ |O_f(I)|=1} c_I.
$$

For example $X_i X_j X_k$ becomes $X_k$ if only the first two signs
are identified. Even a different resulting singleton can contribute
to this total. Positive coefficients in this sum increase the demand
on negative ones. Arbitrary other corrections remain allowed.

### The order-thirteen bound survives collisions

The full order-thirteen sum can change under identification. Applying
the old bound to an arbitrary subset of coefficients would be unjustified.
Instead condition first on signs **and** flags as in
[MATH-031](../math031/PROOF.md), take the odd part, then identify
signs while keeping all original flags independent. Sign identification
commutes with averaging the flags because signs and flags were independent.

Bias each flag to negative probability $t/(1+t)$, $t\ge0$. Give each
label an independent sign of mean $\cos\theta$. Only order-13 terms
with 13 distinct labels can contribute to frequency 13. In those terms
$78+K+4j\le81$, hence at most three negative flags among the 39 on
the signed sites and no outside flag factors. The cosine amplitude is

$$
 A(t)=\left(\frac{2}{1+t}\right)^{39}D(t),\qquad
 \deg D\le3,\qquad D(1)=2^{-12}\sum_{|J|=13}\widehat{P_f}(J).
$$

Indeed the flag probability ratio against fair flags is
$(2/(1+t))^{39}t^K$, and the leading cosine amplitude of
$\cos^{13}\theta$ is $2^{-12}$. The expectation is in the unit box.
Its alternating average at $\theta=k\pi/13$, $0\le k<26$, extracts
$A(t)$ and gives $|A(t)|\le1$. Extrapolate $D$ to 1 from
$0,1/24,2/24,3/24$ with weights $(-1771,5544,-5796,2024)$.
The weighted sum of the four absolute bounds is below
$6.6\cdot10^{-7}$. This argument works even for a labeling with collisions.

### Scalar test

Average $P_f$ over permutations of the labels, padding with unused
labels if necessary. This preserves order totals and the box.
At sign sum $s$, the symmetrized function $p(s)$ is an odd polynomial
of degree at most 13. Write $K_j(s)$ for the sum of all order-$j$
characters. With $S$ the sum of $n$ fair signs, $b_f=\mathbb E[S p(S)]$.
For the six positive nodes $x$ per row in [audit.py](audit.py), take

$$
 L_x(s)=\frac{s}{x}\prod_{y\ne x}\frac{s^2-y^2}{x^2-y^2},
 \qquad w_x=\mathbb E[S L_x(S)].
$$

The rule is exact through odd degree 11. The omitted $K_{13}$ is
orthogonal to $S$ and has coefficient $4096 D(1)/\binom n{13}$. Hence

$$
 b_f\le\sum_x |w_x|+
 |D(1)|\frac{4096|\sum_x w_x K_{13}(x)|}{\binom n{13}}.
$$

The factor multiplying $|D(1)|$ is below 3 in every row. Rational
arithmetic gives $b-b_f$ strictly above 3.413420, 2.555070,
0.385920 and 0.030750 respectively. At 350 labels the upper bound
is below 9.269229. Thus a proper coloring of the interaction graph
by at most 350 colors is impossible, since no term could collapse
and $b_f=b$. This rederives the [MATH-033](https://github.com/DeepNeuron/open-recursion/pull/313)
cutoff without importing its code.

At $n=353$, $\sum_x \mathrm{sign}(w_x)L_x(s)$ stays in the box on all
354 layers and achieves $9.2772756833$ rounded. Scaling down attains
$b$ with zero thirteenth order. This tests the scalar criterion alone.

## 2. The finite Penrose experiment

We use a fresh sample to retain the entire substitution ancestry.
These are triangle centroids plus the origin, so distances cannot
be compared directly with the vertex graph steps of MATH-033.
Use the [Robinson subdivision rules](https://lipn.univ-paris13.fr/~monteil/hebergement/sage/mathexp2018/prepatp/tilings/drawing_penrose_tiling/drawing_penrose_tiling_solution.pdf)
with $\varphi=(1+\sqrt5)/2$, $z=e^{i\pi/5}$. Start with the acute
triangle $(0,\varphi^5,\varphi^5z)$. Each deflation scales by
$1/\varphi$ and inflation groups children back into their parent.

For an acute $(A,B,C)$ cut $AB$ at $P=A+(B-A)/\varphi$.
The ordered children are acute $(C,P,B)$ and obtuse $(P,C,A)$.
For an obtuse triangle take $Q=B+(A-B)/\varphi$ and
$R=B+(C-B)/\varphi$. The children in order are obtuse $(R,C,A)$,
obtuse $(Q,R,B)$ and acute $(R,Q,A)$. Use zero-based child digits.
Five steps yield 2, 5, 13, 34, 89 triangles. Unit length is the final
acute equal side. Keep the 44 centroids nearest the origin, breaking
ties by address. Use five rotations by $72r$ degrees, $r=0,\ldots,4$,
and their reflections in the real axis. These two sets of five sectors
are matched separately. Add the origin to get 441 sites.

Select $m$ active sites per sector. Each of the two families contributes
$m$ labels, used once per sector. Inactive sites and the origin each
get their own labels. This leaves $n=441-8m$ signs.

* For 44, assign the labels by independent uniform permutations per sector.
* For 40, use five octets $G_i$ of radial ranks 4–43 from
  [sun.py](sun.py). Label bundle $i$ is used in $G_{i+r\bmod5}$
  in sector $r$. Independently permute its eight labels in each octet.
* For 20, sort ranks 24–43 by address. In sector $r$, label $j$
  occupies sorted slot $(j+4r)\bmod20$.
* For 12 or 11, identify each of the outermost 12 or 11 ranks with
  the same rank in every rotated copy of its family.

Eligible pairs are pairs that can share a label under that rule.
Every eligible pair in the 40 and 20 tests differs in the first four
digits as a prefix, so the sites have distinct parents even after
undoing the sector rotations. The exact check uses tripled centroids
$x+zy$ with $x,y\in\mathbb Z[\varphi]$. Squared length is
$x^2+\varphi xy+y^2$. Rotation by $z^2$ sends $(x,y)$ to
$(-x-\varphi y,\varphi(x+y))$. Rotations and reflection reduce all
distances to shifts by one or two sectors. The table reports strict
Euclidean lower bounds, with no spatial wraparound.

## 3. From one restriction to a cost for the whole family

**Edge count.** Let $t$ be the chromatic number minus one inside a
five-site label class. It needs at least $t(t+1)/2$ internal edges,
by taking a minimal induced subgraph of that chromatic number. Each
remaining vertex has degree at least $t$ or its coloring could be
extended. Using disjoint palettes for all classes takes $n+\sum t$
colors, hence $\sum t\ge351-n$. Sum the lower bounds $t,2t-1,3t-3$
on the edge count across $2m$ classes. The four rows force at least
522, 450, 100 and 6 same-label edges respectively. A given eligible
edge has probability $1/44,1/8,1,1$ respectively of sharing a label.
Taking expectations gives the table. The origin never merges.

**Negative mass.** Let $M$ sum $-c_I$ over negative terms containing
at least one eligible pair. Every nonlinear term reducing to a singleton
contains such a pair. For deterministic tests this gives $M\ge b-b_f$.
For random bundle width $w=44$ or 8, a term of odd size 3 through 13
reduces to a singleton with probability at most $3/w$.

To see this, group sites by the bundle and sector from which they draw.
If at least two sites lie in one draw group, expose everything else.
The remaining $k\ge2$ labels are a uniform $k$-subset. If the exposed
odd set lies inside the bundle and has size $t$, success requires
distance one in symmetric difference. There are $t$ choices for
$k=t-1$, $w-t$ for $k=t+1$, and none otherwise. Dividing by
$\binom wk$ gives at most $3/w$ for $k+t\le13$, checked exhaustively.
One odd label outside requires an exact match inside, of probability
$1/\binom wk$. Here $2k+1\le13$, so $2\le k\le6<w$ and this is at
most $1/w$. Two outside are impossible.

Otherwise all draws are independent. With one private site, success
requires even parity in every bundle. Expose all but one random draw,
whose required value is then unique if it exists. With no private site,
some bundle has at least two draws or success is impossible. Expose
all but two draws there. With one odd label outside there are at most
$w$ successful ordered pairs. With none outside the residual set has
odd size. Sizes 1 and 3 give $3w-2$ and 6 successful pairs respectively,
and larger sizes give zero. More than one private site always fails.
This proves the probability bound. Averaging the linear cancellation
identity now gives $(3/w)M$ at least the required gap, independently
of signs or reuse of the same support across tests.

## 4. Controls, search and verification limits

Width seven fails this argument. Seven sites in one draw group and
six in another sharing the same bundle always leave a singleton.
The quadrature nodes came from numerical optimization. The octets
were selected by screening partitions for separation. Tightening 4.43
to 4.44 fails for the retained octets. No optimality is asserted.
An unrestricted permutation of physical blocks preserves the fixed
wave problem, so the geometric conclusions attach to the specified
distances and address families. They do not show that aperiodicity
itself raises the minimum degree. An internal algorithm with shared
parameters can produce many edges.

~~~sh
python3 research/parallax/math034/audit.py
python3 -m pytest tests/test_parallax_math034.py -q
bash research/parallax/math034/check-lean.sh
~~~

Lean 4.19.0 checks the integer leakage identity, bias extrapolation,
quadrature via the recurrence for $j!K_j$, the scalar control, finite
subset counts, distance and prefix inequalities on supplied coordinates,
and numerical edge implications. Python constructs the patch, computes
binomial expectations and checks the edge totals by dynamic programming.
Tests also use complex coordinates and all 1,024 labeled graphs on five
vertices. The Boolean reduction, extension by linearity to real coefficients,
substitution interpretation and probabilistic argument are written proofs.
Same-author checks, awaiting external review.
