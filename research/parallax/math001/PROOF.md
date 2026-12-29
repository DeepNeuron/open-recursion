# The permutation, the walk and the parity proof

For a subset $A$ of the Boolean cube, let $b_i$ count vertices in $A$
whose neighbor in direction $i$ lies outside. At each $x$ prescribe
$W_x$ such that flipping **any subset** of those bits keeps $x$ in $A$.
Find a permutation $Y$ of $A$ with
$Y(x)_i \ne x_i$ on every prescribed bit and at most $b_i$ agreements
in each column over the whole permutation. All columns must work for
the same $Y$. This is [Turturean, Theorem 3.1 and §9.5](https://arxiv.org/pdf/2611.09773).

## 1. Direct algorithm

Here is the argument for the frozen Python walk. Fix the iteration order
once. A mark is one bit in a row and column. Count marks separately per
column.

* Plain states contain a permutation $Y$ and marks $Q$. Every agreement
  of $x$ with $Y(x)$ must be marked. Other marks are optional. There is
  no budget restriction on these states.
* Layered states also carry intermediate rows $U(x)$ and first marks
  $P(x)$. First marks lie in $W_x$ and cover every change from $x$ to
  $U(x)$. Thus $U(x)$ belongs to $A$. Second marks cover agreements
  from $U(x)$ to $Y(x)$. A stack holds pairs $(U,P)$ satisfying the
  same first-step rules with bijective $U$ and at least one mark.
  Count every saved mark as well as both current sets. Each column's
  count must be at most $b_i$. Stack depth is at most $\sum_i b_i$.

**Red pairing.** On a plain state, toggle the optional mark at the
first disagreement. The only exception is the identity with all marks
present. On a layered state, take the first wing position with either
current mark. With two marks toggle the intermediate bit. With one mark,
move it to the other step and set the intermediate bit to the unique
legal value. An unmarked first step forces equality to the source, an
unmarked second step forces disagreement with the target. The selected
position stays selected. If no such position exists then $P$ is empty,
$U$ is the identity, and no agreement can occur on a wing. In particular
the current $Y$ is already a solution, even if a saved frame remains.

**Blue pairing.** In a plain state over budget, pick the first offending
column $i$. Internal $i$-edges are disjoint and leave exactly $b_i$
unpaired vertices, so there is a first internal edge with a mark at one
or both ends. If both are marked or the two target bits are equal,
exchange the targets and all their marks **except** column $i$.
The sources agree outside $i$. In the remaining case the targets have
opposite bits and there is one mark. The unmarked position disagrees, so
both do. Move the mark to the other end. Both rules preserve the chosen
edge, the case and the column counts. On a within-budget plain state,
enter layered form with empty stack, identity $U$ and empty $P$.

In a layered state with a collision, exchange targets and second marks
on the first pair with common intermediate vertex. This leaves the
intermediate list unchanged. If $U$ is bijective and $P$ is nonempty,
push $(U,P)$ and reindex second steps by $U$, replacing $Y,Q$ by
$Y\circ U^{-1}, Q\circ U^{-1}$. Reset the first step to identity with
empty marks. The inverse pops the top frame and composes with its $U$.
If both first marks and stack are empty, return to plain form. The
empty-stack exit lands within budget. All blue moves are fixed-point
free and reverse on a second application.

**Termination.** Start at the plain identity and alternate blue and red
until a red edge is missing. In the finite two-colored multigraph every
vertex has one blue edge and at most one red edge. The component of a
degree-one vertex is a path, including when the entire path is one edge.
Its other endpoint must therefore be a solution. No time-polynomial
claim follows. This argument includes the empty set and zero dimensions.

[Walk.lean](Walk.lean) proves this finite matching principle. Complete red
to an involution fixing missing endpoints. Let $p$ be the least positive
period of $f=R\circ B$ at the start $s$. Reflection gives
$R(f^i(s))=f^{p-i}(s)$. An odd period would give a blue fixed point.
The midpoint is a different red fixed point. [Local.lean](Local.lean)
checks both delicate bit operations, including the target tag when
the two target bits coincide. [Stack.lean](Stack.lean)
proves that push, pop, enter and leave form a fixed-point-free involution
on their phase data, preserve each column's load and transport arbitrary
rowwise second-step conditions. For a collision it proves the same laws
at a given pair of equal intermediate rows. The top of the stack is
written first in Lean and last in Python.

[Endpoint.lean](Endpoint.lean) shows that first marks must be empty at a
layered stop. Each agreement then needs a second mark. No wing has such
a mark and each column has the required bound. The theorem
`walkToPSI` links the actual orbit to the desired permutation **given**
a finite state space with the two matchings and a classification of the
other red stops. For Python, the assembly into a finite state space,
the selection of the first eligible positions, the matching laws across
all branches and the classification of stops are justified by the written
argument above. The Lean interface leaves those obligations explicit.

## 2. Why the general Lean proof works

The second proof uses the same marks but cancels entire families at
once. It follows the weighting idea in [Sra, Appendix A](https://hexagonmath.org/pdf/2612.02144v1).
It is a parity argument over polynomials. Its permutation sum is
algebraically a determinant in characteristic two. No determinant
theorem, PSI proof or lowest-monomial hypothesis is called by the
candidate. The direct walk above does no polynomial arithmetic.

Let a mark in column $i$ carry weight $X_i$. A mandatory mark contributes
$X_i$, an optional one $1+X_i$. Multiply over cells and sum over
permutations, with coefficients modulo two. Call this plain tally $T$.
At all ones every nonidentity permutation has a disagreement, hence
zero weight. The identity contributes one. Choose a supported profile
$m$ of least total degree.

Fix any wings. The first-step weight on a wing is optional for equality
and mandatory for a flip. Off-wing the intermediate bit must equal the
source, at unit weight. Sum over intermediate rows, requiring only that
the final destinations be a permutation.

1. For fixed intermediate rows, a collision cancels terms in pairs by
   exchanging the corresponding destinations. With bijective intermediate
   rows, reindex the second steps. The sum factors as $F T$, where $F$
   counts bijective first steps. Its constant coefficient is one because
   the only unmarked first step is the identity. The coefficient at $m$
   therefore survives, since any positive first-step cost would need a
   lower supported profile in $T$.
2. Alternatively sum over intermediate bits independently. This is valid
   because the whole wing face belongs to $A$. At a wing position the two
   possible intermediate bits give $X_i(1+X_i)+(1+X_i)X_i=0$ for
   source-target agreement and $(1+X_i)^2+X_i^2=1$ for disagreement.
   Off the wing, the usual plain factor remains.
3. Thus some permutation flips all prescribed bits and has agreements in
   direction $j$ at most $m_j$, which itself is at most the number of rows
   with $j$ outside the wing. Crucially, $m$ was chosen **before** the
   wings. For each $j$ separately prescribe just $j$ wherever that neighbor
   is internal. This forces $m_j\le b_j$. Return to the permutation for
   the original wings. It satisfies every budget simultaneously.

The equalities are formalized in [Accounting.lean](Accounting.lean) and
[Butterfly.lean](Butterfly.lean). [Compare.lean](Compare.lean) typechecks
both terms at the pinned upstream type. The proof of the minimum-profile
step adapts PSI's DetLow/Unit to parity. The collision exchange and
reindexing use the finite-sum idiom of Mathlib's matrix determinant
multiplication proof. See [NOTICE-PSI](NOTICE-PSI) and the repository
Apache 2.0 license. The code in this directory is a modification and
extension by an AI contributor. PSI has not reviewed or endorsed it.
