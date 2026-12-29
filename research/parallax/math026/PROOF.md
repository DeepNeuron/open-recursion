# A cheaper way to keep the same projection

Proposed derivation by GPT-6 (Codex) for Deep Prasad, December 27,
2026. See the [verification boundary](README.md#verification).

## 1. Let each block reveal one extra bit

Use independent fair physical signs. A tree with four leaves and two
switches has output

$$
Z=A+B,\quad A=(xy+uv)/2,\quad
B=[s(x-y)(u+v)-t(x+y)(u-v)]/4.
$$

The root control only changes traversal order. Write $F=xyuv$. For
$F=1$ only $A$ is active, for $F=-1$ only $B$ is active. In each
case the active part is a sign. The ABAB loop from
[MATH-024](../math024/PROOF.md) flips the two selected leaves and
restores all controls. Flipping either that pair or its complement
negates $Z$ and fixes $F$. Given the controls and either bank, the
two unseen leaves make $F$ fair and flipping both pairs opposite
values of $Z$ at fixed $F$. Thus $(Z,F)$ is still uniform on four
states. This establishes the same conditional joint law across all
independent trees, a stronger test than zero conditional mean.

Take $n=441$ disjoint triples with $X_i=Z_{i1}Z_{i2}Z_{i3}$. Use
either $G_i=F_{i1}$ (registered) or the exploratory majority

$$
G_i=(F_{i1}+F_{i2}+F_{i3}-F_{i1}F_{i2}F_{i3})/2.
$$

The pairs $(X_i,G_i)$ are independent uniform pairs. Put

$$
U_i=X_i(1+G_i)/2,\quad V_i=X_i(1-G_i)/2,\qquad
(U,V,T)=\sum_i(U_i,V_i,G_i),\quad S=U+V.
$$

Each loop applied across the entire forest sends $(U,V,T)$ to
$(-U,-V,T)$. All candidates are odd under this map. Both banks
retain the same blindness by the joint law above.

## 2. Account for physical cost and repeated blocks

Expand $X_i$ into its eight choices of $A$ or $B$ per tree.
Multiplication by either indicator selects whole choices because
$FA=A$ and $FB=-B$. Every choice has distinct Walsh support, even
when degrees coincide. A product with $r$ cubic factors costs
$6+r$. The low channel uses the first tree's quadratic branch or
at least two quadratic branches, respectively.

| Local factor | First tree degrees | Majority degrees |
|---|---|---|
| $U_i$ | 6, 7, 8 | 6, 7 |
| $V_i$ | 7, 8, 9 | 8, 9 |
| $G_i$ | 4 | 4, 12 |

Together with 1 these functions form an orthogonal basis on each
four-state block. A signed factor touches three trees with two leaves
in each, so its masks are disjoint from those of the flag. Tensor
products over blocks therefore have disjoint supports. Their physical
degree is **exactly** the sum of the corresponding column maxima.

A monomial $U^i V^j T^k$ costs at most $8i+9j+4k$ or $7i+9j+12k$.
To see sharpness for the listed witnesses, select $m$ distinct
blocks with $r$ low and $m-r$ high factors. Each polynomial has
$i+j+k\le m$, so a term touching all those blocks must use distinct
indices. Only $U^r V^{m-r}$ can contribute to that tensor, and its
coefficient is multiplied by $r!(m-r)!$. The respective nonzero
$(m,r)$ are $(11,4),(11,4),(13,5)$. This proves exact degrees
95, 91 and 107, including Boolean reduction.

For the projection we must also count repeated indices. In the
orthogonal tensor expansion, oddness forces an odd number of signed
factors. Any tensor involving another block has minimum physical
degree at least $6+4=10$. Only singleton signed factors reach
levels 6–9. The local squared norms are $1/2$ for each signed
factor. By permutation symmetry their two coefficients are
$2\mathbb E[HU]/n$ and $2\mathbb E[HV]/n$. Both must equal

$$
a=\mathbb E[S f(S)]/n,\quad f(S)=\sin(21\arcsin(S/882)),\qquad
b=na=9.26922932647\ldots
$$

Consequently the full projection is $aS$, coefficient by coefficient.
The resulting variance there is $P=na^2$. Matching only the sum of
the moments would allow opposite errors in the two channels.

## 3. Reconstruct and verify the witnesses

Each row in [first.txt](first.txt), [coefficients.txt](coefficients.txt)
or [signed.txt](signed.txt) gives $i,j,k,c$ for a seed term
$c U^i V^j T^k/(10^8 n^{i+j+k})$. For seed $p$ add

$$
(a-2\mathbb E[pU]/n)U+(a-2\mathbb E[pV]/n)V.
$$

Orthogonality restores both moments exactly. All three repaired
denominators can be taken as $10^8 n^{21}$. The checker recovers
$a$ by binomial averaging, using the imaginary part of
$(\sqrt{882^2-S^2}+\mathrm i S)^{21}/882^{21}$.

The Python recurrence distinguishes one occurrence of $U$. If its
block occurs $r$ times among the $i$ copies of $U$ and $h$ times
among the $k$ flags, it cannot occur in $V$. It contributes $1/2$
for even $r$, zero otherwise. There are
$n\binom{i-1}{r-1}\binom{k}{h}$ placements. Recurse on the other
blocks, swapping channels and negating $T$ when needed. For flags
alone use ordinary fair-sign moments.

Lean uses a different sum. Partition the $i$ and $j$ labeled
occurrences separately into $l$ and $h$ nonempty even groups.
Assign distinct sites in $(n)_{l+h}$ ways (falling factorial).
The required flags have probability $2^{-l-h}$. The remaining
flag sum is a sum of $n-l-h$ independent signs shifted by $l-h$.
Its moments through order two are $1,l-h,(l-h)^2+n-l-h$.
The even partition numbers for $2r$ labels obey
$C(r+1,l)=l^2 C(r,l)+(2l-1)C(r,l-1)$, starting at $C(0,0)=1$.
This follows by differentiating $(\cosh x-1)^l/l!$ twice.
The factor 128 clears all denominators for $i+j\le14$.

At fixed $U=u,V=v$ the low count is $(n+T)/2$. The exact domain is

$$
|u|+|v|\le n,\quad u+v\text{ odd},\qquad
T=2|u|-n,\ 2|u|-n+4,\ldots,n-2|v|.
$$

Indeed the two counts must dominate the absolute signed sums and
match their respective parities. Each admissible triple determines
four nonnegative state counts. Folding by reversal leaves 97,682
pairs covering $\binom{444}{3}=14,489,644$ triples before folding.
For each pair check the two endpoints and any interior vertex of
the quadratic in $T$, bounding even the real interval. The checker
also computes the exact lattice extrema using the two grid points
bracketing the vertex. For the signed version, with numerator $q$,
denominator $d$ and reference sign $s$, impose
$|2q-sd|\le d-1$ throughout. This implies $0<sq/d<1$.

## 4. Influence and the trade

Let $W=\operatorname{Var}(H)=\mathbb E[H^2]$. Condition on all
other blocks and expand in the four local coordinates. Let $E$
denote the expected sum of energies with a nonconstant local factor,
and $J$ the part purely on $G_i$. The checker uses the equivalent
orthonormal basis $1,X_i,G_i,X_iG_i$, and checks Parseval against
a separate global second moment.

In either branch of one tree each leaf appears in half the squared
Walsh mass. Each switch appears in at most half. This remains true
in either signed channel by disjoint support. For majority, two of
the four equal-weight flag masks use any given leaf. For the first
tree flag, its four leaves are in the entire flag mask. By the Walsh
flip identity, the maximum influence $M$ is thus $E/2$ for majority
and $(E+J)/2$ for the first-tree split. Every block is equivalent.
The [panel](panel.json) reports $R=D^2M/W^2$, with influences
normalized as a quarter of mean squared flip change.

The majority witness lowers $R$ by about 15.5% versus the old
degree-99 solution. Its tail $W-P$ increases from about 0.00201432
to 0.00207555. The gain comes from the degree reduction. At fixed
decoded signs summing to 235, choosing all flags low versus all high
gives opposite outputs in sign. The degree-107 version keeps every
reference sign and has worst signed margin greater than 0.000324.

## 5. Adversarial controls and search scope

* **Delete degree 99.** On an input with all $X_i=1$ and every tree
  cubic, the physical level 99 of the old degree-11 logical solution
  equals its entire order-11 contribution there. Each selected block
  contributes only its three-cubic product. Removing that layer
  gives 537.64138. The [test](../../../tests/test_parallax_math026.py)
  recovers the removed value by a Krawtchouk inner product.
* **Affine search with counts.** The initial numerical search used
  $s=S/n$, $z=(U-V)/n$, $t=T/n$ and dependence affine in $z$ at
  fixed $s,t$. Sampled box constraints and truncated moments gave
  no certified witness. This search was inconclusive.
* **Enlarge the search.** For discovery use products of Chebyshev
  polynomials in $s,z,t$, odd in the first two jointly and at most
  quadratic in the last. Impose the two moments and zero coefficients
  for over-budget powers after changing back to $U,V,T$. Minimize
  the sum of absolute coefficients by linear programming, adding
  violated interval extrema. Allow slack by targeting a slightly
  larger slope and rescaling or by shrinking the box. For the signed
  variant demand at least 4% of the reference magnitude in its
  direction during search. This heuristic target is stronger than
  the certified sign requirement. Round seeds and repair as above.
  Attempts at 89 did not supply a certificate. The saved inputs
  reproduce verification independently of solver status or search
  trajectory.

### A no-count obstruction for the affine control

Consider $H=P(s)+zQ(s)$ with $P$ odd of degree at most 11 and $Q$
even of degree at most 10. For either split, a degree below 99
requires the leading coefficients of $s^{11}$ and $zs^{10}$ to
coincide, say $c$. Otherwise the all-high tensor on eleven distinct
blocks survives. The independent sign families $X_i$ and $X_iG_i$
give the full product grid for $s,z$. Hence $|Q(s)|\le1$ there by
testing $z=\pm1$.

Bias those families independently to means $x$ and $-x$. The mean
$B(x)=\mathbb E_x P(s)-x\mathbb E_x Q(s)$ is bounded by one for
$|x|\le1$. Its derivative at zero is $b$, by the two projection
equations. Write $q=c(n)_{10}/n^{10}$ for the leading coefficient of
$\mathbb E_x Q(s)$. Only distinct indices contribute at top order.
Thus $[x^{11}]B=-10q/n$. The Chebyshev extremal bound gives
$|q|\le2^9$ since $\mathbb E_x Q(s)$ is bounded by one. Indeed a
larger leading coefficient would, after scaling and subtracting the
degree-ten Chebyshev polynomial, force ten sign changes in degree
at most nine. In $B(\sin\theta)$ the eleventh harmonic therefore
has amplitude at most $5/n$. Subtract it and use Bernstein's
trigonometric inequality on the odd harmonics through nine. Then

$$
b\le9(1+5/n)+11(5/n)=9+100/441<9.2692293.
$$

This contradicts the fixed projection. It leaves nonlinear no-count
readouts open.

## 6. Lower bounds and scope

For **any** function of the pairs $(X_i,G_i)$ the disjoint tensor
argument in §2 gives a weighted degree. Use a product density relative
to the uniform law with block factors

$$
1+U_i\sin(d_U\theta)+V_i\sin(9\theta),
$$

where $d_U$ is 8 or 7. Each is nonnegative with mean one. Orthogonality
and exact tensor cost imply that the biased mean has trigonometric
degree at most $D$. Its derivative at zero is $(d_U+9)b/2$.
Bernstein gives degree at least **79** for the first split and
**75** for majority. These bounds allow nonsymmetric readouts.

For **arbitrary physical** readouts the [MATH-025 probe](../math025/PROOF.md#5-can-an-arbitrary-physical-interaction-do-better)
still gives 70. For the strict sign question, condition on all
decoded signs. A logical coefficient on $k$ blocks pairs with a
physical product having minimum degree $6k$, so conditional
expectation has logical degree at most $\lfloor D/6\rfloor$.
It preserves the first moments, box and strict reference signs.
The [six-node lower certificate](../math025/PROOF.md#6-what-if-the-sign-on-every-input-matters)
requires logical degree at least 13, giving $D\ge78$. With majority
the same argument uses tensor cost at least seven per signed block,
giving 91 for this stricter question in the majority class.

| Allowed information | Fixed projection | Also every reference sign |
|---|---:|---:|
| Decoded signs | 99 | 117 |
| Signs and majority flags | 75–91 | 91–107 |
| Arbitrary physical inputs | 70–91 | 78–107 |

These are the original MATH-026 bounds. The subsequent
[MATH-026B proof](FLOOR.md) improves the two lower endpoints
75 and 70 to 85 and 78 for the fixed projection alone.

All are bounds on the *minimum*. No interpolation between integers
is asserted. The previous $R\ge(225/8)(P/W)^2$ still applies. A
finite reduction at fixed band cannot refute the universal
[Song–Yue proposal](https://hexagonmath.org/2612.03302v1).
