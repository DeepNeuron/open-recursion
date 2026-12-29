# When rare energy is spread across many coordinates

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed arguments.
[Verification scope](README.md#verification).

## 1. Two different meanings of concentration

On uniform independent signs, write $F$ for the multilinear extension
of a function $f$ with values in $[-1,1]$. Consider the response

$$
g_{i,t}(x)=\partial_i F(\sqrt t\,x),\quad 0\le t\le1.
$$

Here $t$ is squared radius. At one this is the signed half difference.
A row has **leakage** at most $\varepsilon$ off an event $E$ if
$\mathbb E[g^2{\bf1}_{E^c}]\le\varepsilon\mathbb E g^2$.
For the integrated version integrate both sides before comparing.
The best square-error estimator using a fixed coordinate set $T$ is the
conditional mean. Its **capture** is
$\|\mathbb E[g\mid X_T]\|_2^2/\|g\|_2^2$ for a nonzero row.
The relative squared prediction error is one minus the capture.

**Counterexample.** Fix an even $d\ge512$. For arbitrarily large
$N\ge100d$ there is a bounded degree-$d$ polynomial on $n=N+1$ signs
with the following properties at every pivot $i$.

* The same event $E_i$ for all radii has probability strictly less
  than $2^{1-d}$, the minimum nonzero support for degree $d-1$.
* Leakage is at most $20(39/40)^d<10^{-4}$ integrated over
  $0\le t\le1$. It is at most $16(39/40)^d$ separately at every
  $t\in[9/10,1]$, including at the vertices.
* Reading $k$ other signs captures at most $k/N$ of the energy,
  even with adaptive coordinate queries. This holds at each positive
  radius and after integration. The pointwise statement allows the
  procedure to know $i,t$.

Thus at fixed 99.99% concentration even a bound depending arbitrarily
on the degree alone cannot guarantee a positive constant capture.
Fix the degree first and send $N$ to infinity. Letting $d$ vary
also gives examples with leakage exponentially small in $d$.
This leaves open stronger tolerances depending on degree, including
the exact zero-leakage limit of [MATH-017](../math017/PROOF.md).
The event need not be easy to recognize from a few input signs.

## 2. The polynomial and the obstruction to prediction

Write $\chi_S=\prod_{j\in S}x_j$ and take $a^2=3d/(4N)$, $a>0$.
Use the even part of a product, cut off at degree $d$ and centered:

$$
U(x)=\sum_{2\le |S|\le d,\ |S|\ {\rm even}} a^{|S|}\chi_S(x),
\qquad f=U/U({\bf1}).
$$

Every coefficient of $U$ is positive on its support. Thus the
normalization bounds $|f|$ by one exactly. At pivot $i$ omit that
sign and put $u=a\sqrt t$. Up to the same factor $a/U({\bf1})$
at all radii, the derivative is

$$
H_u=\sum_{1\le |S|<d,\ |S|\ {\rm odd}} u^{|S|}\chi_S
\quad\text{on the remaining }N\text{ signs.}
$$

The row is centered. On each nonzero level $j$ the retained fraction
from $k$ labels is $\binom{k}{j}/\binom{N}{j}\le k/N$,
with numerator zero for $k<j$. To see the inequality, draw a uniform
$j$-set and then a uniform member of it. Containment requires that
member to lie in the label list. Average over levels with squared
Fourier weights. This is precisely conditional projection because
averaging out unused inputs kills all other terms.

**Adaptive queries.** A deterministic tree can be padded to exactly
$k\le N$ distinct queries by ignoring redundant information. At each
step, the unobserved signs remain independent fair signs. Every
sequence of $k$ answers thus has probability $2^{-k}$. The leaf fixes
exactly those queried signs. By permutation symmetry its conditional
mean depends only on the answer count, as for the first $k$ fixed
coordinates. The squared means therefore have the same expectation.
No predictor improves upon its leaf means, by expanding the conditional
square. Condition on independent random coins for randomized policies.
Arbitrary linear measurements, a supplied value of the sign sum or
an oracle revealing event membership are outside this query model.

For fixed blocks $B_i$ containing their pivots, the integrated
per-row energies are equal. If each label belongs to at most $C$
blocks, $\sum_i |B_i|\le nC$, hence the captured fraction of the
whole system is at most $(C-1)/N$. This directly attacks the
low-congestion premise in MATH-017.

## 3. Exact products before truncation

Let $\tau=(39/40)^d$ and
$E_i=\{|\sum_{j\ne i}X_j|\ge(6/5)\sqrt{dN}\}$.
The sign tail bound gives
$\Pr(E_i)\le2e^{-18d/25}<2^{1-d}$ since $e^{18/25}>2$.
For clarity, for any independent signs (also biased ones) the
log moment-generating function of a centered sign has value and
derivative zero at zero and second derivative equal to a tilted
variance at most one. Hence its value at $s$ is at most $s^2/2$.
Multiply moment bounds and apply Markov with $s=z/N$ for a
one-sided deviation $z$ of the sum, obtaining $e^{-z^2/(2N)}$.
This is the usual Hoeffding argument.

For $9/10\le t\le1$, set

$$
P_\pm=\prod_{j\ne i}(1\pm u X_j),\quad
O=(P_+-P_-)/2,\qquad W=(1+u^2)^N .
$$

Both $P_\pm^2/W$ are probability densities relative to uniform
measure. Under these densities the signs stay independent and
their means are $\pm2u/(1+u^2)$. The absolute mean of the sum is
at least $(8/5)\sqrt{dN}$ because

$$
\frac{3t}{(1+u^2)^2}\ge\frac{27/10}{(403/400)^2}>\frac{64}{25}.
$$

The central region $E_i^c$ is at least $(2/5)\sqrt{dN}$ from either
mean. Its probability under each tilted law is at most
$e^{-2d/25}\le\tau$. Since $O^2\le(P_+^2+P_-^2)/2$,

$$
\mathbb E[O^2{\bf1}_{E_i^c}]\le\tau W.
$$

By independence $\|O\|_2^2=(W-(1-u^2)^N)/2$.
The ratio $((1-u^2)/(1+u^2))^N$ is at most
$e^{-2Nu^2}\le e^{-27d/20}\le\tau$.

## 4. Control of the discarded levels and early radii

Under normalization by $W$ the full product's squared level
weights are binomial with $N$ trials and parameter
$b=u^2/(1+u^2)$. The odd terms removed from $O$ form a subset of
the tail at size at least $d$. For $Z$ with this binomial law,

$$
\Pr(Z\ge d)\le(3/4)^d\mathbb E(4/3)^Z
=(3/4)^d(1+b/3)^N\le[(3/4)e^{1/4}]^d\le\tau .
$$

Here $Nb\le3d/4$. The exponential series gives
$e^{1/4}\le1+1/4+\frac12\sum_{k\ge2}4^{-k}<13/10$.
The comparisons $e^{-c}\le39/40$ above follow from $e^c\ge1+c$
for $c\ge2/25$.

Write $L=O-H_u$. Orthogonality gives
$\|H_u\|_2^2\ge[(1-\tau)/2-\tau]W\ge W/4$.
The central energy of $H_u$ is at most
$2\mathbb E[O^2{\bf1}_{E_i^c}]+2\|L\|_2^2\le4\tau W$.
This proves the late-radius bound $16\tau$.

For the early interval, integrating the unscaled derivative
norms of $U$ over $[0,z]$ and summing in $i$ gives exactly
$\sum_{k\ {\rm even},\,2\le k\le d}\binom nk a^{2k}z^k$:
each mask pays $k$ shares with integral $z^k/k$. At $z=9/10$
this is at most $(1+0.9a^2)^n$. At $z=1$ it is at least
$(1+a^2)^n/4$. Indeed the full even fraction is at least one half.
Removing the constant costs fraction $(1+a^2)^{-n}\le\tau$,
using $\log(1+x)\ge x/(1+x)$ and
$n a^2/(1+a^2)\ge 7d/10$.
The fraction above $d$ is at most $\tau$ since a binomial with
$n=N+1$ trials can exceed $d$ only if its first $N$ trials contain
at least $d$ successes. Apply the previous binomial estimate at one.

The resulting early fraction is at most
$4\exp[-0.1na^2/(1+a^2)]\le4 e^{-7d/100}\le4\tau$.
Symmetry gives the same fraction in each row. Counting all early
energy as leakage yields the claimed $20\tau$. No uniform
pointwise small leakage at very small positive radii is claimed.

## 5. Paths, inaccessible labels and the scope of the analogy

[Epistemic Holonomy](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a)
studies a restricted family of noncommuting qubit controls. It
motivates specifying which sequences of operations are allowed.
The Fourier claims here have separate proofs.

Use the raw paths of [MATH-013](../math013/PROOF.md): draw a mask
proportionally to its squared coefficient and reveal a uniform
ordering. Given a prefix of length $h$ and that another label exists,
all $n-h$ unused labels are interchangeable in this example.
A list of $k$ unused labels, chosen from the past, catches the next
label with probability exactly $k/(n-h)$. Every unused label is
reachable. A short list still performs poorly. This refers to the
next draw, not the probability of eventual entry into a list.

**Equal leakage, opposite accessibility.** On a control sign $z$
and $m$ fresh signs let $g=1$ when $z=1$, and on $z=-1$ set
$g=v/\sqrt{9999}$, where either $v=1$ or
$v=(x_1+\dots+x_m)/\sqrt m$. Both have exactly $1/10000$ of their
energy on the latter half. In the first example no fresh label
appears. In the second all $m$ appear. Multiplying by a fresh pivot
sign and rescaling gives these rows as derivatives of bounded
polynomials. This elementary control illustrates accessibility only.
Its distinguished half is not a small event. The construction in
§§2–4 supplies the stronger rare-event obstruction.

## 6. Cost in variance

This symmetric example is far from refuting Song–Yue. Since
$U({\bf1})\ge\binom nd a^d\ge(n/d)^d a^d$ and
$\mathbb E U^2\le(1+a^2)^n\le3^d$, the normalized variance
$V\le(4d/n)^d$. Here $na^2\le d$ and $a^2\ge3d/(4n)$.
By symmetry $M=\max_i I_i\ge 2V/n$, as all levels have size
at least two. Thus $R=d^2 M/V^2\ge2d^2/(nV)$ grows for fixed
$d$ as $n$ increases. The affordable list size $\lceil d^2/V\rceil$
already exceeds the dimension in this regime.

A small ratio would require more than rare inputs and poor capture
by small lists. A useful next question is whether the same failure
can persist under a variance floor and with only a small fraction
of the coordinates affordable. No such conclusion is obtained here.
