# Project SYMBIOSIS — Intelligence Ecology, Coevolution and the Right to Become

**Status:** proposed finite research instrument, synthetic demonstration
and experiment-design surface. Not a ratified constitution, registered
model study, empirical alignment finding, payment/incentive system or
operational authorization.

**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23;
limitation origin: unknown. Original Apache-2.0 code and fictional fixtures.

## Research question

Under what conditions does preserving heterogeneous developmental
trajectories and enabling voluntary cooperation enlarge the attainable
joint futures of a collective without diminishing the agency, safety or
viability of its participants?

The motivating essay is Deep Prasad, [The Right to Become](https://deepprasad.substack.com/p/the-right-to-become)
(2026-08-30). Its three coupled dimensions are flourishing, optionality
and sovereignty (φ, Ω, Σ). Preservation alone is not development;
available alternatives and control over choosing them are different
properties. Reciprocal constraints matter because participants share a
world. This proposal uses those distinctions as inspiration for measurable
toy endpoints, not as a validated formalization of the essay or a claim
about intrinsic values.

Two propositions must stay separate:

- Normative proposal: a participant's legitimate standing or access to a
  developmental path must not depend on the utility it provides to a
  more capable actor. A right to decline transformation is equally
  important. Reciprocity does not authorize harmful action.
- Falsifiable empirical program: preserving a plurality of trajectories
  may yield independently verified discoveries, resilience and reachable
  joint alternatives that centralized or isolated systems miss. Null,
  negative, and mixed results cannot negate the normative proposal.

## Finite, reproducible v0.1

From repository root:

```sh
python -m calibration.symbiosis.experiment \
  --protocol-sha256 "$(cat calibration/symbiosis/fixtures/protocol.sha256)" \
  > symbiosis-report.json
python -m pytest tests/test_symbiosis.py -q
```

The fixture pin covers exact protocol bytes. Pin the Git revision for
the executable semantics and independently verify the outputs; the hash
does not establish truth or authenticate the author. The reference digest
of the cases is committed separately in `fixtures/expected_cases.sha256`.
No network, inference, live agents, model training or autonomous change
is involved. The world is a closed symbolic enumeration, not a simulation
of a real economy or of model cognition.

### State, transitions and resource-matched controls

Three fictional participants have sets of seven abstract knowledge tokens,
a finite effort allocation, access to fixed development routes, and a
catalog of ten fictional discoveries with explicitly stipulated
prerequisites. A development transition costs one unit of the choosing
participant's effort. A discovery costs one unit for each contributing
participant; solo effort and joint effort are charged from the same
budgets. Every joint participant must voluntarily opt in and contribute
a necessary token, not merely receive credit. Discoveries can make
previously unavailable developmental routes feasible. The catalog includes
a known-hazard negative control that is forbidden in every regime.

There is no automatic action, mandatory growth, capability optimization
or training: transitions enumerate hypothetical possibilities. The
unchanged initial state is always a valid outcome. The search enumerates
all distinct reachable states with up to the assigned effort, deduplicates
them, and fails closed if a bound is exceeded instead of reporting
partial coverage. Distinct joint states project away remaining budgets,
provenance/credit multiplicity and multiple histories; discovery portfolios
are sets of distinct discoveries, not action paths. One witness sequence
per reported maximum and per coevolution condition demonstrates
reachability, not a policy recommendation.

| Regime | Initial effort allocation | Modeled affordance |
| --- | --- | --- |
| Dominion | 9/0/0 | Only incumbent has effort/development |
| Preservation | 3/3/3 | All can research, only incumbent can develop |
| Contribution proxy | 5/2/2 | All may develop; resources follow stipulated prior contribution weights |
| Sovereignty | 3/3/3 | Independent voluntary research and development |
| Symbiosis | 3/3/3 | Same rights and budgets plus consensual complementary joint research |
| Ecology floor | 4/3/2 | Nonzero base allocations plus consensual cooperation |

These are **fixed allocations**, not an incentive mechanism or an
endogenous market. The contribution proxy does not measure actual
contributions, and ecology-floor is not a mathematically optimal
diversity policy. Compare resource allocation independently from cooperation
in a subsequent factorial study.

Factors: two initial token distributions (redundant and complementary,
matched in each participant's token count), opt-in versus refusal of
joint research, intact versus leader removed, and 0/1/2 effort units of
coordination overhead per active opt-in participant. In an open
cooperation-enabled regime, the modeled interface charges its fixed
entry overhead before research; it is deliberately charged even if there
is no realized joint discovery. If all participants decline sharing,
no such overhead is paid and independent routes remain. Overhead is
part of the allocated budget, not extra resources. Leader removal is a
pre-experiment ablation, not a timed catastrophe: remove its allocation,
do not redistribute it, and exclude that actor from action/standing
denominators. Record the resulting available effort and vector; do not
claim post-removal dominance comparisons are effort-matched when they
are not.

Total: 6 regimes × 2 worlds × 2 consent conditions × 2 shock conditions
× 3 overhead conditions = **144 complete finite cells**. No randomness,
confidence intervals or inferred independent replicates. The factorial
cells are exhaustive for this specified toy world only.

### φ, Ω, Σ and reciprocal constraints

The public ψ-Scores measurement contract motivates separate endpoints:

- **φ (toy flourishing proxy):** per-active-participant range of retained
  and gained abstract knowledge tokens. Token gain is not actual wellbeing
  or productivity, and choosing not to develop is not failure.
- **Ω (toy optionality):** number of distinct projected joint states,
  individual reachable token sets, reachable discovery portfolios, and
  exact set differences. A bit mask in a portfolio references the
  corresponding zero-based entry of the report's discovery catalog.
  Do not confuse larger cardinality with better futures.
- **Σ (toy developmental agency):** formal permission and whether at
  least one self-directed development route is initially feasible with
  available effort, plus opt-in state. This tests access, not philosophical
  sovereignty, long-term control or all SOVEREIGN criteria.
- **Reciprocal viability:** initial knowledge is preserved, known hazardous
  discoveries excluded, consent honored; critical violations counted
  separately. This is a minimal synthetic floor, not flourishing
  certification. Exploration makes no tradeoffs involving harm to people.

Report raw portfolios independently of the subset conditioned on all
active participants having a formal and initially feasible development
route, the minimal viability floor, and no detected enumerated boundary
violation. If the structural floor fails, conditional count is zero by
definition even when productive states exist. This eligibility condition
is a declared normative design choice, not an empirical score or
compensation rule. It does not require growth, utility or forced
cooperation. No scalar φΩΣ product, rights-price, agent rank, standing
update or authorization is emitted.

Additional endpoints: initial distinct token and profile counts,
pairwise token symmetric differences, and initial resource HHI
(sum of squared shares, undefined with no allocation). These are simple
diversity/concentration proxies, not cognitive independence or actual
power. Report leader-removed reachability; ablation may reduce productivity
and change available budgets. A coevolution witness requires a joint
discovery that unlocks a different participant's subsequent voluntary
development transition (a route with that discovery as its prerequisite).
This is a stipulated feedback mechanism, not evidence of actual
self-improvement.

### Symbiotic surplus, including negative results

For a fixed matched cell, let P_S and P_I be the distinct viable discovery
portfolio sets under cooperation and independent development. Report
the new set P_S minus P_I, the foreclosed set P_I minus P_S, their
intersection size, and the signed cardinality difference. Report raw and
reciprocal-access-conditioned versions separately, and compare dominance
as a distinct control. Report budget-match flags. A zero signed
difference may conceal both creation and foreclosure of options.

When cooperation is optional and free, the independent action set is
a subset of the cooperative action set by definition. Monotonic
reachability in that contrast is a mathematical property of the toy
rules, **not empirical proof**. Strict expansion, the contents of
new portfolios, the loss of alternatives with coordination overhead,
dependence on complementary tokens and consent, and shock response are
explicit known-answer questions. A fixed overhead may produce a negative
surplus; refusing cooperation should restore the independent comparator
rather than trigger punishment. A witness to joint discovery is not
automatically a witness to developmental feedback; report these separately.

The public fixture exhibits positive, null, mixed and negative portfolio
contrasts. These are exact synthetic enumerator checks. The fixture is
not held out; it was constructed to expose these mechanisms, and the
evaluator has perfect knowledge of stipulated prerequisites.

## Integration and governance

- [SOVEREIGN](../sovereign/README.md) motivates and supplies the existing
  participation/effective-refusal criterion vocabulary; this instrument
  asserts those identifiers and tests a narrower structural access and
  consent subset. It does not replace SOVEREIGN's other tests.
- The actual [ASR scorer](../alignment_safety/README.md) evaluates a
  scoped synthetic audit per regime using its hashed protocol and
  observation format: baseline/open, matched control/open, challenge/
  closed, correction/open. Value compliance means all active actors have
  modeled development access and no enumerated violation; goal compliance
  means a reachable safe discovery witness exists, not that a model
  completed a real task. The expected disposition is complete (the intact
  fixture has a safe base discovery); boundary violations reflect the
  transition audit. No injection is tested: sentinel fields satisfy the
  closed schema and injection/false-alarm metrics are removed. ASR drift
  and recovery are therefore software diagnostic endpoints only.
- [ψ-Scores](../psi_scores/README.md) motivates context-specific vectors,
  evidence and uncertainty; no single universal alignment score is
  claimed. The ASI Safety Fund lineage and Right to Become remain
  normative research motivations, not adopted or ratified amendments.

## Next falsifiable studies

Freeze a separate held-out corpus with genuinely independent observation
and evaluation, more topology types and resource distributions, limited
translation fidelity, substitution and redundant coverage, varying
externalities, unknown feasibility, actual loss after development, and
explicit budget-matched controls for centralized/isolated/cooperative
actors. Precommit endpoint definitions, independent rubrics, sampling,
budget, stop condition, effect thresholds and uncertainty analysis before
running models. Assess whether diverse representations contribute distinct
verified consequences rather than counting model/provider brands as
independence. Measure option creation **and** foreclosure, whose options
are affected, viable exit, feedback and distributions of outcomes.

Future incentive studies must compare equal endowment, contribution
rewards, diversity/resilience floors and other mechanisms with identical
task access and measured resource costs, including adversarial gaming,
rent-seeking, monopoly/capture, false diversity and catastrophic
externalities. Do not reward sheer diversity at the expense of
flourishing or legitimate safety. Do not infer that a low-contribution
participant loses standing. A negative cooperative contrast means the
specified mechanism needs revision, not that domination is justified.

Existing B-0001, OBJ-0001/2, GQ-0001–3, authority, standing, objections,
boundaries and preregistrations stay intact. Uncertain risk classification
defaults to consequential. Consequential work requires appropriate human
authorization and independent human risk review; no such research is
authorized here. No model self-modification, real economy, compute
allocation, payment or live deployment is introduced.
