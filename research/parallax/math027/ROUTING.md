# How the number of low blocks changes the optimum

## Statement and variables

Use the [MATH-026 definitions and local laws](../math026/PROOF.md).
Each of the $n=441$ disjoint blocks gives a fair decoded sign $X_i$
and an independent fair majority flag $G_i$. The flag is positive
when at least two trees take their quadratic branch. Write

$$
U_i=X_i(1+G_i)/2,\quad V_i=X_i(1-G_i)/2,\qquad
(U,V,T)=\sum_i (U_i,V_i,G_i),\quad S=U+V.
$$

We require $|H|\le1$ and the exact wave projection $aS$ on
physical degrees 6–9, where $a$ is the [previous slope](../math026/audit.py)
and $b=na=9.26922932647\ldots$. In particular

$$
\mathbb E[HS]=b,\qquad \mathbb E[H(U-V)]=0.
$$

The second equation follows because $U-V$ itself lies in the band
and is orthogonal to $S$. The argument below permits any readout of
all the pairs, including asymmetric interactions between neighbors.

## Reduction to a complete polynomial basis

The orthogonal local basis $1,U_i,V_i,G_i$ has disjoint physical
Walsh supports with maximum degrees $0,7,9,12$. Its tensor products
also have disjoint supports. The exact degree is therefore the
largest sum of these costs on a nonzero tensor. Taking the odd part
under simultaneous sign reversal and averaging over permutations
retain the box, the band and both equations. In tensor coordinates
these operations only remove terms or permute equal costs.

Each orbit of tensors with $i$ low, $j$ high and $k$ pure flag
factors is represented by a polynomial in $U,V,T$ of weighted cost
at most $7i+9j+12k$. Expand $U^i V^j T^k$. The distinct-index terms
are the orbit sum times $i!j!k!$. Every collision reduces the number
of occupied blocks. The local identities

$$
U_i^2=(1+G_i)/2,\quad V_i^2=(1-G_i)/2,\quad U_i V_i=0,
\quad U_iG_i=U_i,\quad V_iG_i=-V_i,\quad G_i^2=1
$$

never raise cost and preserve signed parity. Subtract the collision
orbits by induction on the number of occupied blocks. Conversely
each such monomial has at most its assigned cost. Thus for a cap $D$
it suffices to consider exactly

$$
\mathcal B_D=\{U^i V^j T^k:i+j\text{ odd},\ 7i+9j+12k\le D\}.
$$

This reduction is specific to majority information. The four
states here differ from the eight states of the unrestricted problem.

## Upper certificate

[cubic.txt](cubic.txt) and [routing.txt](routing.txt) list $i,j,k,c$
for the seed $\sum c U^i V^j T^k/(10^8 n^{i+j+k})$. The former
permits $k\le3$, the latter $k\le6$. Repair the two linear terms
by adding $(a-2\mathbb E[pU]/n)U+(a-2\mathbb E[pV]/n)V$.
The repaired numerators have denominator $10^8 n^{21}$.

Every output is odd under simultaneous reversal of $U,V$. In
the tensor expansion only a singleton signed factor can touch
degrees 6–9. An additional block costs at least four more physical
coordinates on top of six. Symmetry and the squared norms
$\|U_i\|^2=\|V_i\|^2=1/2$ turn the two repaired moments into the
entire projection. The conditional joint law of all pairs given
either bank and the controls is the original law, and ABAB negates
all decoded signs while leaving all flags fixed. These facts give
blindness and pointwise reversal. The lower certificate below rules
out any accidental drop below degree 89.

For $m$ low blocks the four populations are
$(m+U,m-U,n-m+V,n-m-V)/2$. They must be nonnegative integers and
$T=2m-n$. This gives $\binom{444}{3}=14,489,644$ aggregate states.
Python folds by $U+V>0$, loops over $U,V$ and visits every allowed
$m$. Lean takes positive odd $S$ first, then
$(S-n)/2\le U\le(S+n)/2$ and $V=S-U$. It checks both peak bounds
by exact integer evaluation. The sign-error calculation uses weights

$$
2\binom{n}{m}\binom{m}{(m+U)/2}\binom{n-m}{(n-m+V)/2}/4^n
$$

on the folded domain. Python uses the [conditional energy identity](../math026/PROOF.md#4-influence-and-the-trade)
for the maximum influence $M$, and reports $D^2M/\operatorname{Var}(H)^2$.
Simply deleting count powers beyond two and repairing both moments
gives endpoint magnitudes above 536 and 3755 respectively.

[Routing.lean](Routing.lean) groups even occurrences as in
[MATH-026](../math026/PROOF.md#3-reconstruct-and-verify-the-witnesses).
Given $l$ low groups and $h$ high groups, the remaining flag
moment is that of $l-h$ plus $n-l-h$ independent signs. The even
moments of $r$ signs through order six are $1,r,3r^2-2r$ and
$15r^3-30r^2+16r$, by the even index multiplicities. Python uses
a different recurrence. Tests also condition on the count directly.

## Lower certificates

The two files [cap88.txt](cap88.txt) and [quadratic.txt](quadratic.txt)
encode the multiplier $\lambda$ on their first line, followed by
rows $u,v,t,c$ for evaluation nodes and weights. Only the multiplier
and weights are divided by $10^{100}$. Let $L(p)=\mathbb E[pS]$
and $J(p)=\mathbb E[p(U-V)]$. For each monomial $B$ in the indicated
basis, integer arithmetic verifies

$$
\left|L(B)-\lambda J(B)-\sum_r c_r B(u_r,v_r,t_r)\right|<10^{-60}.
$$

| Basis | Monomials | Nodes | Sum of absolute weights |
|---|---:|---:|---:|
| $\mathcal B_{88}$ | 115 | 114 | 9.256186804 |
| $\mathcal B_{89}$ with $k\le2$ | 88 | 87 | 9.167347577 |

A residual per monomial needs a coefficient bound. Here every
polynomial has ordinary total degree at most 12. Take the first
three populations as independent coordinates $x$ and let the
fourth fill the remainder. In these variables the Newton expansion
is $\sum_{|\alpha|\le12}\Delta^\alpha p(0)\prod_i\binom{x_i}{\alpha_i}$.
The expansion follows from the triangular binomial basis and
$\Delta\binom{x}{j}=\binom{x}{j-1}$. Every difference uses
feasible counts of total at most 12, hence has magnitude at most
$2^{12}$. Substituting the populations $(n+T\pm2U)/4$ and
$(n-T+2V)/4$, each factor $x_i-j$ for $0\le j<12$ has monomial
coefficient one-norm below 1000. The affine transformation is
invertible. Thus the original coefficient one-norm is below
$13^3 2^{12}1000^{12}<10^{44}$. This deliberately coarse estimate
absorbs all rounding errors.

All nodes are feasible. With $J(p)=0$ the box implies
$L(p)<9.26+10^{-16}<9.261<b$ in either basis. The first excludes
every majority readout through 88. The second excludes a quadratic
or lower dependence on $T$ in this weighted polynomial basis at
degree 89. The cubic witness proves sharpness for both statements.

## Discovery and controls

The numerical search maximized the sum moment subject to zero
contrast and sampled box constraints. We used QR on scaled
monomials for conditioning and added violating lattice points after
scanning the domain. For the witnesses we rescaled the floating
solutions to the desired slope, rounded and repaired them. For the
exclusions we solved the active evaluation equations again over
rationals and rounded the resulting weights to 100 decimal places.
The delivered verification uses no solver. Searches at 85 and 87
failed as predicted by the certificate. Trials with count powers
four and five also passed the numerical discovery threshold. They
are unnecessary for the two claims and carry no exact witness claim.
The older degree-91 solution remains a positive control.
