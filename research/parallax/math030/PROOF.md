# A joint bound across populations

## 1. The signal

Let $H$ have physical Fourier degree at most 80 and $|H|\le1$ on
the uniform Boolean cube of the [441-block instance](../math026/PROOF.md).
Write $S=\sum_i X_i$ for the sum of the decoded signs. Each block has
three independent fair flags. Its type is the number of negative flags,
with law $P/8=(1,3,3,1)/8$ independent of its fair sign.

We use the [homogeneous projection argument](../math027/PHASE.md).
Conditional expectation onto the signs and flags preserves the box
and commutes with physical degree truncation. A local orthogonal basis
consists of the eight flag characters and the eight products of the
sign with an exact flag-pattern indicator. The latter products choose
one branch per tree and are homogeneous of degree $6+k$ at type $k$.
Each flag on a site without a signed factor costs four. Averaging the
three tree permutations independently within blocks, averaging block
permutations and taking the odd part under simultaneous sign reversal
preserve the box, degree and correlation with $S$. This reduction
does not require the original readout to be symmetric.

Write $K_r^{(m)}(x)$ for the sum of all order-$r$ sign characters
among $m$ signs with sum $x$, and set
$q_r=2^{1-r}\mathbb E[H K_r^{(441)}(S)]$. We use two earlier
inequalities. Both hold for arbitrary bounded degree-80 readouts.

* The [five-node and split-harmonic argument](../math028/PROOF.md)
  gives $|q_{13}|<16\cdot10^{-9}$ and
  $|\mathbb E[HS]|<8.658582+1.165217|q_{11}|+12|q_{13}|$.
  Only the subsequent lower bound on $|q_{11}|$ uses the target.
* [Four phase biases](../math029/PROOF.md) bound the absolute value
  of the net part of $q_{11}$ with cubic count at most two by 0.0003.
  This calculation retains the conjugate terms from order thirteen.

The prescribed projection on levels 6–9 is $aS$, with
$441a>9.269229$. Since $S$ is supported on those levels and has
second moment 441, the required correlation is $441a$. Thus
$|q_{11}|>0.524$ would be necessary.

## 2. Which coefficients can respond to the environment?

Fix type counts $n=(n_0,\ldots,n_3)$ and let $s_k$ be the sign
sum of type $k$. Write $u=(u_0,\ldots,u_3)$ for a support profile,
$h=\sum u_k$ and $K=\sum k u_k$. Conditional on the types,

$$H_n(s)=\sum_{u\le n} h_u(n)\prod_{k=0}^3 K_{u_k}^{(n_k)}(s_k).$$

Here $h_u(n)$ is the coefficient of **one** sign character of that
profile. Its absolute value is at most one by the box. Only odd
$h$ and $6h+K\le80$ occur. For a fixed selected support and selected
flag patterns, take the sign coefficient by averaging over all signs.
Expand this bounded function of the remaining flags in their ordinary
Walsh basis. Each coefficient has absolute value at most one.
Its support size $j$ satisfies $6h+K+4j\le80$ by the homogeneous
tensor basis. The unselected blocks can be permuted independently
of the selected ones. Therefore the coefficient is constant on each
orbit of subsets of the remaining flags with fixed within-block
multiplicities. In particular the orbit coefficients are the same
at **every** $n$ for which $u\le n$.

For $h=11$ there are 430 unselected blocks and $m=1290$ flags.
The possible budgets are

| $K$ | Largest $j$ | Allowed subset shapes including the empty set |
|---|---:|---|
| 0–2 | 3 | empty, 1, 2, 1+1, 3, 2+1, 1+1+1 |
| 3–6 | 2 | empty, 1, 2, 1+1 |
| 7–10 | 1 | empty, 1 |
| 11–14 | 0 | empty |

Order 13 allows $K\le2$ and only the empty set. No larger odd order
fits. To compute the orbit sums let $t=n-u$ count the remaining
types. The total single, same-block pair and same-block triple sums are
$$R=3\sum t_k-2\sum k t_k,\qquad D=4(t_0+t_3)-\sum t_k,\qquad
E=t_0-t_1+t_2-t_3.$$
The distinct-block pair sum is $(R^2-m)/2-D$. The sum with a pair
and an outside singleton is $RD-2R-3E$, since the singleton can
repeat one member or complete the triple. The three-distinct sum
is $(R^3-(3m-2)R)/6-E-(RD-2R-3E)$. These identities count unordered
subsets exactly once. The Lean replay instead uses the block totals
$z_i=3-2k_i$ and their powers. For instance the two-distinct sum
is $(R^2-\sum z_i^2)/2$.

Let $F_{u,j}(n)$ denote these sums, now indexing by **shape** $j$,
with $F_{u,0}=1$. For orders 11 and 13 we have
$h_u(n)=\sum_j c_{u,j}F_{u,j}(n)$ with $|c_{u,j}|\le1$.
Only the empty subset has nonzero uniform mean over the unused
flags. The net part of $q_{11}$ with $K\ge3$ is consequently

$$T=\sum_{u,j} b_{u,j}c_{u,j},\qquad
 b_{u,0}=\frac{(441)_{11}3^{u_1+u_2}}
 {1024\cdot 8^{11}\prod_k u_k!}
 \quad(h=11,\ 3\le K\le14),$$

with all other entries zero. The falling factorial counts ordered
choices, division by the factorials forgets order within types, and
the probabilities come from the selected sites alone. This gives
269 coordinates across 140 order-eleven and four order-thirteen
profiles. The four lightest profiles have zero target here but
remain in every residual calculation.

## 3. A measurement at one population

Read each line in the nine JSONL files as
$[w,n,f,\mathcal G,\mathcal X,\mathcal P]$. The outer multiplier is
$\lambda=w/10^{48}$. The ordered groups $G$ in $\mathcal G$ partition
the four types. Assign the $n_k$ blocks to their types. In each group
of size $m_G=\sum_{k\in G} n_k$, sample uniformly among sign
configurations with sum $x_G$, independently across groups. **After**
conditioning, reverse the signs in each type whose bit is set in
$f$, with type zero the least significant bit. Average $H$ on this
experiment. Every such value lies in the box.

For any prescribed set of $d$ distinct signs in a group, exchangeability
makes its conditional mean product equal to $K_d^{(m_G)}(x_G)/\binom{m_G}{d}$.
This is sampling without replacement. For example two sites in the
sum-zero layer of four signs have correlation $-1/3$, even though
both means vanish. Thus the multiplier of $h_u(n)$ at this sample is

$$
(-1)^{\sum_{k:f_k=1}u_k}\,
\prod_k\binom{n_k}{u_k}
\prod_G\frac{K_{d_G}^{(m_G)}(x_G)}{\binom{m_G}{d_G}},
\qquad d_G=\sum_{k\in G}u_k.
$$

Take it as zero if $u$ does not fit. The empty group of sites has
only sum zero and order zero with multiplier one.

For each initial group the corresponding list $X$ in $\mathcal X$
specifies distinct feasible sign sums. Assign weight
$1/\prod_{y\in X,y\ne x}(x-y)$ to $x$. Normalize by the sum of
absolute weights. If $\mathcal P$ is nonempty, the last two groups
instead use the joint samples $(x,y,v)$ there, with weights
$v/\sum |v|$. Take the product of these normalized rules. They
have total absolute weight at most one, so the result $L_r(H)$
of row $r$ has magnitude at most one. Denote its multiplier from
the displayed formula by $A_{ru}$. The sign patterns, nodes and
weights are data. We need no assumption about their optimality
or exact annihilation of lower powers.

The largest outer weight in magnitude is about 0.11784. At counts
$(91,198,122,30)$ it groups the first two and last two types, then
jointly probes the sums on 289 and 152 signs. It measures the effect
of many profiles simultaneously. The certificate also needs grids
that keep all four types separate.

## 4. Across populations

Put $L=\sum_r\lambda_r L_r(H)$. With $\mathcal H$ the profiles
of orders 11 and 13, compute

$$
C=\sum_r|\lambda_r|,\qquad
E_{\rm low}=\sum_r |\lambda_r|\sum_{u\notin\mathcal H}|A_{ru}|,
\qquad E_{\rm high}=\sum_{u\in\mathcal H,j}
\left|\sum_r\lambda_r A_{ru}F_{u,j}(n_r)-b_{u,j}\right|.
$$

The low sum ranges over all 419 allowed profiles at orders 1 through
9. We permit their coefficients to vary arbitrarily with the counts,
subject to the box bound on each coefficient. At orders 11 and 13
the *same* orbit coefficients apply across rows, so the signed sum
over populations is taken before the absolute value. Therefore
$|T-L|\le E_{\rm low}+E_{\rm high}$ and $|L|\le C$.

| Quantity | Exact rational replay, displayed rounded |
|---|---:|
| $C$ | 0.508943317705 |
| $E_{\rm low}$ | $1.465\cdot10^{-21}$ |
| $E_{\rm high}$ | $2.769\cdot10^{-22}$ |

The checker uses $C<0.509$ and total residual below $10^{-18}$.
Adding the four light profiles gives $|q_{11}|<0.510$, contradicting
the necessary $|q_{11}|>0.524$. This excludes degree 80 and below.

For the robustness statement, Section 1 gives the unconditional
correlation bound $8.658582+1.165217(0.510)+12(16\cdot10^{-9})<9.253$.
Since $\|S\|_2=21$, Cauchy–Schwarz then gives the RMS projection
error bound $(9.269229-9.253)/21>0.000770$. This is a
lower bound on the error. No sign constraint or loop condition was
needed.

## 5. Independent arithmetic and discovery

Python computes each character sum by counting the selected negative
signs and uses rational numbers throughout. Lean evaluates
$M_d=d!K_d$ by $M_0=1$, $M_1=x$ and
$M_{d+1}=xM_d-d(m-d+1)M_{d-1}$. This recurrence follows by
multiplying the order-$d$ character sum by the sum of the signs and
counting repeated indices. Lean divides by falling factorials and
rounds each signed $10^{48}\lambda_r A_{ru}$ down to an integer.
Each rounding changes the scaled result by less than one. The
targets are integral at this scale because the ordered-support
multiplicity after dividing by the factorials is integral and
$1024\cdot8^{11}$ divides $10^{48}$. Each orbit sum has magnitude
at most $1290^3$ on valid supports. The total additional scaled
error is bounded by $269(419+144\cdot7\cdot1290^3)<10^{16}$.
Thus even a replay residual just under $10^{30}$ scaled units would
suffice. The kernel checks this allowance and the final implication
after clearing a common denominator. The full replay is executable
Lean, separate from the kernel checks.

We searched finite restrictions on the orbit coefficients, repeatedly
adding violated sign-sum constraints. Early separate grids, two-axis
cuts and a common sign sum left numerical upper bounds above the
threshold. A two-group search near populations with high predicted
response crossed it. We reconstructed signed sample rules with
rational linear algebra, rounded the joint weights, solved the
resulting coefficient system again and checked the delivered
integers from scratch. An early trial with a misordered coefficient
vector was discarded. An alternative fit targeting the full signal
on the same selected rows cost about 0.5534 and did not suffice.
Separating the four light profiles using the previous phase argument
avoids that loss. Solver output and failed trials play no role in
verification. No result at cap 81 follows from the certificate.
