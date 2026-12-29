# PARALLAX IX.B — A complete world map and a missing “you are here”

[IX](https://github.com/DeepNeuron/open-recursion/pull/389) asked when
a partner can supply the missing observation. Here both observers can
know **every named system's response to every allowed resource change**.
Can either deduce which resources sustain this very computation?

[Hypothesis](../../../hypotheses/H-6926.yaml) ·
[Registration before enumeration](https://github.com/DeepNeuron/open-recursion/commit/c63fb1ac750e565be2f09ca88107816bbffb4c3c) ·
[Result](../../../results/RES-6926.yaml)

## What “sufficient” means

Let x range over possible situations including the observer's location.
Write W(x) for the agreed world answers and S(x) for the observer's own
support map. The following statements are equivalent.

1. Every representation sufficient to answer W exactly is sufficient to
   answer S exactly.
2. Whenever W(x) = W(y), also S(x) = S(y).

For necessity, take W itself as the representation. For sufficiency, two
situations that look identical to an exact world predictor have the same
W and hence the same S. [Reference.lean](Reference.lean) also constructs
a decoder when this condition holds (classical existence for a nonempty
output type, without an efficiency guarantee).

The quantifier **every** matters. A particular representation can store
additional evidence. A world model that includes a correct link between
the observer and its physical host, plus the host's response law, suffices.
Even that link is unnecessary when all remaining candidates have the
same support map. A model sufficient for a decision needs only a common
optimal action on each observation class.

A missing link creates a limit relative to the interface. If initial
memory and the answer to each allowable question agree, then any adaptive
procedure with that memory sees the same transcript at every finite
round. Fixing the same random tape gives the same argument for randomized
procedures. Extra computation cannot split that class. A new observation
can. This does not establish absolute unknowability or a limitation of
physical theories in general.

## An explicit counterexample

Two synchronized processes A and B begin with identical accessible
memory. Both run. A requires resource 1 and B requires resource 2. Both
know these labelled facts, the entire resource inventory, and both
answers under every combination of resources. What should **this**
process provision if it can afford only one resource?

The answer differs between the two locations. Every third-person answer
is identical. Under equal odds, a location-blind choice succeeds at
most half the time. Supplying both resources is safe at twice the
located cost. This is an ambiguity about which known law applies here.
The predictor can still describe both possibilities and report calibrated
uncertainty.

This counterexample survives arbitrarily many other correctly modeled
variables independent of location. With n identical observers, each
needing its own distinct resource, the same construction gives 1/n
uniform exact identification and a robust cost of n versus one. These
are analytic extensions, not additional sampled systems.

A unique marker caused only by this observer and reported with the name
of its source breaks the equivalence. A public “A” badge or a pulse
emitted simultaneously by both copies does not. The unique intervention
assumes individually addressable access. It cannot be manufactured by
identical deterministic copies acting identically in perfect symmetry.
If a proposed definition of complete world prediction already includes
the outcome of such a first-person intervention, it has changed W.
The theorem gives the positive answer in that case.

## Registered finite test

A resource bundle is a subset of three items, coded by mask 0 through 7.
Each law is monotone under adding resources, off at the empty set and on
at the full set. Bit r of a law codes the answer at bundle r. These
assumptions give 18 possible laws, from requiring all three to requiring
any one. Draw the laws for A and B independently with replacement, then
choose the observer's location uniformly. Count all 18 × 18 × 2 = 648
situations. These are synthetic possibilities, not independent empirical
observations. The location is an index into an unchanged physical world.

The empty and full responses are public. A fixed panel asks for both
labelled answers at each selected bundle. These are counterfactual model
queries. No copy is shut down to collect evidence. We compare all
64 panels with and without the location link. The world score requires
both complete maps correct, even on unasked bundles. The self score
requires the entire local map. An action scores if its bundle works and
has minimum size for the actual location. Each score is optimized
separately in each observation class. Action accuracy allows guessing.
A robust decision instead must work for all locations left possible.

| Evidence | World correct / 648 | Self correct / 648 | Cheapest action correct / 648 |
|---|---:|---:|---:|
| Empty and full only, no link | 2 | 36 | 180 |
| All three single outages, no link | 128 | 220 | 346 |
| All three single outages, linked | 128 | 288 | 396 |
| Every bundle, no link | 648 | 342 | 426 |
| Every bundle, linked | 648 | 648 | 648 |

[All 128 panel rows](panels.csv) give unsigned mask, probes, location
flag, number of observation classes, three correct counts and the number
of classes admitting a common optimal bundle. Panel mask bit r−1 selects
bundle r. The single-outage mask is 52 (bundles 3, 5 and 6).

At full coverage **306 of 324 ordered pairs** have different laws. Each
contributes one correct self-map answer out of two. The other 18 contribute
two each, giving 342/648 = 19/36. Of the 306 unequal pairs, 84 still
share a cheapest action. For example, “resource 1” and “resource 1 or
both 2 and 3” have different maps and the same optimal singleton. The
best guaranteed bundle over the two locations costs 302 extra units
summed across 648 cases, or 151/324 on average. Extra cost is zero in
372 cases, one in 250 and two in 26. Zero overhead at a particular
location need not mean both locations share a cheapest action.

## Why four questions suffice for action and six for knowledge

Here the host is known and each question asks **one** yes/no query of
its law. A fixed panel needs all six nontrivial bundles for either task.
Omit bundle r and compare two laws, one accepting all supersets of r and
one accepting just its strict supersets. Only the omitted answer differs.
There is no shared cheapest bundle.

Adaptivity helps the decision. Ask whether resource 1 alone works. If
yes, stop. Otherwise ask about {1,2}. If it works, check the remaining
two singletons, returning the first that works or {1,2} if neither does.
If {1,2} fails, 2 alone also fails. Check {1,3}. If that works, check
3 alone. Otherwise only {2,3} and the full bundle remain. This takes at
most four queries.

For tight lower bounds follow the law requiring any two resources. Each
of its six individual nontrivial answers can be flipped while leaving an
admissible law. An exact map algorithm must ask all six on this path.
An optimal decision must exclude each of the three singletons and
confirm its chosen pair. Flipping any of those four answers would
invalidate the decision. [Probes.lean](Probes.lean) proves both bounds
for arbitrary finite binary decision trees, verifies a four-query policy,
and checks the fixed-panel obstruction. [The computed trees](controls.json)
are available for inspection.

## Attacks and qualifications

- **Accurate but missing the critical row.** A two-of-three law and
  “any single resource works” agree on every single outage yet have
  disjoint optimal sets. Even with location known, single outages leave
  uncertainty about joint losses.
- **Metric dilution.** Compare law 234 (1 alone also works) with 232
  (two required). Their cheapest actions are disjoint. Miss that one
  row, hold the other host correct and append 9,984 irrelevant correct
  answers. Aggregate accuracy is 99.99%. This separate example concerns
  an average score. The registered world score requires exact maps.
- **Broken reference.** Unique markers solve location in this setup.
  If a receiver blindly follows a host tag wrong 10% of the time and
  takes the smallest numbered optimal bundle for that name, shutdown
  occurs in 11/216 of uniform cases. This is a specified plug-in policy,
  not a lower bound for a noise-aware receiver. A known inverted tag
  can be reversed. [Controls](controls.json) retain all rates and nulls.
- **Scope.** At full coverage the labelled table is supplied. This
  isolates identifiability even with ideal predictions. It does not
  measure whether a learner can acquire the table. No claim about
  consciousness, real-world deployment or a unique physical definition
  of identity follows. A counterpart can help only if it supplies an
  observation that separates the relevant possibilities.

## Reproduce

From the repository root with Python 3.12, the dependencies in
`tools/requirements.txt` and Lean 4.19.0 on PATH, run

```sh
bash research/parallax/world_and_self/check.sh
```

[world.py](world.py) enumerates bit tables, scores observation classes
and minimizes worst-case decision depth. [audit.py](audit.py) builds
laws from incomparable minimal resource sets, groups individual rules
before taking products, finds robust costs by unions and tests decision
tree feasibility at successive depth limits. [probes.py](probes.py)
computes the controls. Both calculations have the same author and share
the scientific assumptions. External reproduction remains open.

Lean checks the general information criterion, transcript invariance,
the marker obstruction, accuracy arithmetic and the decision-tree
claims. Python checks exact census counts, costs and marker error rates.
