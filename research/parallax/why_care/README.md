# PARALLAX VII — Why Does Anything Care?

**The registered conjunction is refuted.** Interaction directs whole groups
toward either outcome. A systematic preference for preservation appears
when preservation changes whose decisions reach the next chooser. The
strongest collective feedback also destroys the variation needed to
identify a changing objective.

[Hypothesis](../../../hypotheses/H-6923.yaml) ·
[Plan](../../../prereg/PRE-6923.yaml) ·
[Result](../../../results/RES-6923.yaml) ·
[Registration before enumeration](https://github.com/DeepNeuron/open-recursion/commit/f31f1395c7be7151fef63483eafe3936b2086ba4)

## What is being preserved?

Imagine six input ports on a desk. Each has one irreversible switch.
P leaves its input connected so a subsequent bit can change its state.
E disconnects it permanently. The experiment counts switch settings.
An external ledger holds every setting, including E. An archived E message
can therefore be read without reactivating its sender. The input channel
defines the labels. The count program needs only the labels and message
availability. It does not run a subsequent task or measure experienced value.

This follows the question in [VI](https://github.com/DeepNeuron/open-recursion/pull/379)
about flexibility versus a fixed commitment. VII replaces the voucher task
with a new binary mechanism. A site has no explicit reward for persistence,
no learned policy, no payoff for a surviving descendant and only one turn.
We impose a local inclination and a response to contact. Calling that
response a preference is a behavioral convention. Causal direction,
intrinsic motivation and subjective experience are different claims.

## Two kinds of selection

On each graph take the product of all 20 balanced assignments, 720 orders
and one independent uniform neighbor draw per site. Hold the draws fixed
when changing which signs can travel. A future peer or a suppressed sign
gives silence. Never redraw, skip an actor or replace a run.

For site i let b be its starting sign, m its received sign (zero for silence)
and d the sum of all earlier choices. Signs are +1 for P and −1 for E.
Choose P on a positive gap and E on a negative gap. Ties cannot occur.

- The fixed local score gives one point for matching b and two for matching
  a message. Its gap is b + 2m. This implements exactly the rule “copy a
  received sign, otherwise keep your inclination.” No optimization machinery
  is required.
- The feedback score has gap b + 2m + 2 sign(d). Both signs can travel.
  Every site also sees the majority of the complete prior ledger, including
  E. This supplies a global signal even to a site whose own peer is silent.

The primary rate is the number of P decisions divided by **six times the
number of starting worlds**. Measuring only connected ports at the end
returns 100% P whenever any remain. It is undefined when all six erase.
That reporting bias exists even in the silent control. Differential
transmission is a separate, deliberately imposed physical asymmetry that
can change the very next choice. It represents selection inside the process.
There is no inference of directional preference from symmetric laws alone.

## Exact results

| Network | Worlds per regime | Silent P | Both archived P | Only P heard | Only E heard | Feedback P | Unanimous with both archived |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cycle | 921,600 | 50% | 50% | 66.3021% | 33.6979% | 50% | 15% |
| Six rhombi | 2,073,600 | 50% | 50% | 66.4921% | 33.5079% | 50% | 15.9722% |
| Complete | 225,000,000 | 50% | 50% | 67.1% | 32.9% | 50% | 18% |

The five regimes represent 1,139,976,000 weighted histories, aggregated by
exact integer counts. These are coupled counterfactual worlds, not
independent observations. No sampling uncertainty or p-values are involved.
[All seven bins, absolute imbalances and undefined counts](census.json)
include 165,600 all-E patch worlds and just as many all-P patch worlds
under equal access. Silent interaction always ends 3–3. Immediate feedback
always ends 6–0 or 0–6 with equal mass. Finite unanimity is not a
thermodynamic phase transition.

### Why the objective prediction failed

The first decision equals its inclination. After a unanimous prefix the
majority bonus beats even a contrary inclination and any received message
agrees with the majority. Induction locks every later decision to the first.
Consequently a received sign already determines the choice. There are no
two reachable prefixes with opposite choices at fixed site, turn, starting
sign, peer and **received sign**. A rule that remembers just the founder
predicts every immediate-feedback choice. Even the feedback coefficient's
sign never switches within such a run after it first becomes nonzero.

The registration says “observed peer.” We require a message for this
test and report the other reading too. If two observations of silence
qualify, reversals exist on all three graphs at turn two, as the unseen
founder can differ. The initial search kept the entire start and order
fixed and found no received-message witness. The reported search also
allows both to vary. See [paired prefixes](attacks.json). A history may be
merged with another history having the same decision vector because the
next score and all legal continuations depend only on that vector and the
start. The primary result retains the failure under the received-sign test.

### Exploratory intervention after the failed prediction

Let the first two decisions use the ordinary local rule before enabling
the majority bonus. On the patch, sites 0, 1 and 2 start P. Sites 3, 4 and
5 start E. The first two sites to decide are 0 and 3, both drawing the
still undecided site 1. They record P and E. The third site, 1, sees a tie.

| Third site's drawn peer | Prior decisions seen by site 5 | Site 5 inclination | Message from site 0 | P minus E | Choice |
|---|---|---|---|---:|---|
| 0 | P, E, P | E | P | +3 | P |
| 3 | P, E, E | E | P | −1 | E |

Only the third draw changes. Site 5 goes fourth in both histories.
This rejects a deterministic function of the focal site's inclination
and current peer alone. It does not establish a change of values inside
one agent. Each site acts once.

There are two equivalent descriptions of the feedback term. A changing
coefficient θ = 2 sign(d) multiplies the indicator for P. Alternatively a
fixed score gives two points for matching the public majority and zero
when tied. Their action gaps agree on every state. The first description
changes the apparent price of preservation. The second changes the state
being evaluated. Both yield the same strict decisions, including after
the intervention. An unconstrained hidden state makes the distinction
unidentifiable from these choices.

A next experiment would revisit the same decision maker, freeze the menu,
peer, public ledger and predictions about consequences, and independently
reset or transfer a proposed memory register. A stable change in the cost
it pays for responsiveness would challenge a specified fixed-state model.
It would still require an explicit restriction on hidden state to identify
genuine changes of objective.

## What the geometry contributes

[patch.py](patch.py) constructs a finite dual pentagrid sample following
[de Bruijn's construction](https://research.tue.nl/en/publications/algebraic-theory-of-penroses-non-periodic-tilings-of-the-plane-i/).
For the offsets in PRE-6923, project a five-index label v to the sum of
its entries times the corresponding normal vectors. At each two-line
intersection, the four adjacent cell labels give a rhombus. Reject
near-triple crossings. Doubling the search radius gives identical vertices
and edges. Only shared edges enter the mechanism. Any embedding with this
same adjacency has identical results. We test neither matching-rule
energies nor an infinite tiling's aperiodicity. The patch motivates a
distinction between a fixed local rule and the changing context it meets.

An independent derivation explains exactly where wiring enters. From a
uniformly selected reader follow the drawn peer backward while that peer
decided earlier. Count the reader itself in path length L. With equal
access the root determines the answer. Under P-only transmission the
answer is P if **any** path member started P. Under E-only it is P if
**all** did. Thus E-only ≤ equal access ≤ P-only for each matched path.
Reversing all starting signs pairs equal-access worlds and interchanges
the one-sided channels.

Write tₖ = Pr(L ≥ k). For each simple path of k sites, multiply the
probability of its first k−1 draws by 1/k! for decreasing ranks and average
over readers. Thus t₂ = 1/2, t₃ ≤ 1/6 and t₄ ≤ 1/24. Conditional on path
length 1, 2, 3 or ≥4, respectively 10, 4, 1 or 0 of the 20 balanced starts
are entirely E. Therefore

    Pr(P | only P heard) = (13 + 3 t₃ + t₄) / 20.

The full distribution of path lengths is in [attacks.json](attacks.json).
The analytic interval is [13/20, 65/96]. An exploratory [graph sweep](geometry.json)
tightens it to **65%–67.1%** across all 27,449 labeled simple undirected
six-site graphs without isolated vertices. Three disconnected pairs attain
the minimum. Among the 26,704 connected graphs the path minimizes the rate
at 1903/2880. The complete graph maximizes it. Changing topology shifts
the magnitude within this model. Reversing which sign travels reverses
the direction on every graph.

## Reproduction and limits

From the repository root with Python 3.12, the dependencies in
`tools/requirements.txt` and Lean 4.19.0 on PATH, run

```sh
bash research/parallax/why_care/check.sh
```

- [census.py](census.py) propagates signed scores forward and separately
  counts suffixes with disjoint bit sets and a direct voting rule. All
  300 start-by-regime-by-graph histograms agree. [attacks.py](attacks.py)
  reconstructs one-sided means from paths.
- [geometry.py](geometry.py) counts short paths in each graph.
  [verify_geometry.py](verify_geometry.py) uses permutations to cover
  every labeling and recomputes extrema and multiplicities from decisions
  on class representatives. These are author-run cross-checks with shared
  assumptions. No outside reproduction has been performed.
- [WhyCare.lean](WhyCare.lean) verifies the chain identities, ordering,
  reflection, complementary ledger count, arithmetic bound conditional on
  the rank inequalities and counts, equivalence of scores, induction for
  unanimous prefixes and the delayed local impossibility. The induction
  parameterizes the two possible messages after a unanimous prefix.
  Lean does not certify the graph generator, sampling law, histogram
  programs, tight sweep extrema or interpretation of the switch.
