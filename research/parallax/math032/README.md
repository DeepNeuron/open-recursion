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

# PARALLAX-MATH-032 — Constraint Propagation and Global Frustration

The five-profile repair from [#309](https://github.com/DeepNeuron/open-recursion/pull/309)
violates 22 of the 38 weighted tests here. The original control violates 23.
The shared variables matter even when the graph has **no cycles**.

| Test of the 41 profiles at cubic counts 14 and 15 | Net magnitude |
|---|---:|
| Any disjoint selection of edges from this table, including all singleton bounds | permits > 0.525720 |
| [MATH-031](../math031/PROOF.md) using its own disjoint partition | < 0.519564 |
| Simultaneous weighted tests here | < 0.516365 |
| Feasible in this finite simultaneous relaxation | > 0.516363 |

The first row refers only to the specified weighted tests. The earlier
partition uses different measurements. At physical degree 81 the wave
needs more than 0.524060 at order eleven, so **more than 0.007695**
must come in net magnitude from cubic counts at most 13. The previous
floor was 0.004496. Mixed allocations remain possible. The unrestricted
physical interval is still 81–89. This is a result for the fixed wave
and leaves the general Song–Yue conjecture open.

## Why overlap matters

Give each profile a variable. A single edge can spend its allowance
unevenly between its two endpoints. Two edges sharing a profile must
agree on its value. In the largest component that agreement propagates
through a tree of 17 profiles. The proof below exhibits both local
allocations and the smaller global bound. No holonomy assumption is used.

## From a physical readout to graph constraints

Use the [MATH-031 reduction](../math031/PROOF.md) on 441 blocks.
Each block has a decoded sign and a type in 0 through 3 with probabilities
$P/8=(1,3,3,1)/8$. On an eleven-site support $u$ counts the types,
$K=\sum k u_k$ and $q_u$ denotes the normalized net contribution
of this profile. At $K=14,15$ no unsigned flags fit, so the coefficient
of a single sign character is constant across populations. Its multiplier
in $q_u$ is $D_0\prod P_k^{u_k}/\prod u_k!$ with
$D_0=(441)_{11}/(1024\,8^{11})$. The degree and projection arguments
also apply to originally asymmetric readouts by averaging.

For each entry in [weighted.json](weighted.json) the first list gives
positive integers $w_{eu}$ in the order of the group. The second list
has the [earlier rule format](../math031/PROOF.md#3-pairing-the-profiles).
It describes population counts, direct interpolation grids, and, on
two designated axes, signed evaluations with a common denominator.
Each direct axis of order $r$ assigns weight
$P_k^r/\prod_{y\ne x}(x-y)$ to node $x$. On paired axes $i,j$, project
to parity $d=u_i+u_j$ by simultaneous reversal, then apply the signed
weights. On a monomial of powers $r,s$ in that parity the result is

$$
P_i^rP_j^s\sum_{u:u_i=r,\ u_j=s}w_{eu}.
$$

This is checked through $r+s\le d+2$ whenever the physical cost,
including the direct axes, is at most 81. Lower direct powers vanish.
A character polynomial has leading coefficient $1/r!$ and lower
powers of the same parity. Thus any undesired contributing character
would have to dominate a desired profile coordinatewise. Order 13
cannot do so because it allows $K\le3$. This proves exact extraction,
including arbitrary allowed lower terms. For singleton rows multiply
the ordinary direct rule by the one indicated weight.

Let $c_e$ equal $D_0$ times the product of absolute weight sums,
including that extra factor for a singleton. A bounded readout obeys

$$
\left|\sum_u w_{eu}q_u\right|\le c_e.
$$

Each vertex receives precisely $10^9$ total weight over 38 rows
(35 paired and three singleton). Adding the signed measurements and
then taking absolute values gives

$$
\left|\sum_{K=14,15}q_u\right|\le \sum_e c_e/10^9
=0.516364506252\ldots\quad\text{(rounded)}.
$$

The bound holds without fixing any signs. Subtract from the necessary
magnitude of $q_{11}$ by the reverse triangle inequality.

## What the finite system can decide

Add the 41 singleton bounds from the MATH-031 direct-grid construction,
one for each vertex. No other inequalities enter this comparison.
The first array in [labels.json](labels.json) lists the profile, a
global allocation and a baseline. Divide the last two fields by
$10^{12}$. The global allocation satisfies every inequality and sums
to 0.516363473501. Consequently the upper bound is within 0.000002
of the optimum for this particular finite system.

For each distinct edge, the second array gives zero-based endpoints
and two replacement values in the same units. They obey the endpoint
caps and **every** row on that edge. Their sum is at least the sum of
the two baselines. On any matching, replace both endpoints of each
selected edge and leave unpaired vertices at baseline. No vertex is
assigned twice. The total is at least 0.525721855381. This argument
covers every matching, including the empty one. It proves an actual
gap between disjoint and simultaneous feasibility. It does not claim
that the allocations extend to bounded functions.

There are 30 distinct edges on 41 vertices. Collapsing repeated
measurements of the same pair gives 11 tree components, with sizes
1, 1, 2, 2, 2, 2, 2, 2, 4, 6 and 17. Sharing profiles suffices to
cause frustration on this graph. No conclusion about the absence of
cycles in other constraint systems follows.

## Search, failure cases and verification

We considered all 52 adjacent type transfers between counts 14 and 15.
An early 18-node grid gave a numerical bound around 0.5264 and was
inconclusive. A refined 25-node grid with 16 relative weights per edge
gave a separating combination. We rounded incidence weights to conserve
each vertex total, then solved the selected monomial systems over the
rationals. The certificate retains the active tests. The search is
exploratory and no optimality over other measurements is claimed.
The original and revised MATH-031 controls both reach about 1.22245
times one row's allowance.

From the repository root run

~~~sh
python3 research/parallax/math032/audit.py
python3 -m pytest tests/test_parallax_math032.py -q
bash research/parallax/math032/check-lean.sh
~~~

Lean 4.19.0 checks the integer moments, upper costs with upward
rounding, incidence balance, a signed triangle inequality and allocation
totals. Python verifies the responses in the character basis over all
588 profiles, exact allocation feasibility, graph structure and control
violations. The Boolean-cube reduction and interpretation are written
proofs. Same-author calculations, awaiting independent review.
