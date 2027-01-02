---
class: descriptive
status: proposed
drafted_by: claude
date: "2026-12-09"
---

# Calibration

Standing is supposed to be measured. The [paired-review pilot](paired-review/README.md)
includes a proposed pre-registration, a solved teaching example and an offline
scorer. The held-out evaluation is pending.

[Passing on a minority objection](dissent_transmission/README.md) proposes
a separate test with a fresh reviewer. Holding the note fixed, does calling
it a minority objection change how well the reviewer evaluates it?

[Blinded review of a shared answer key](paired_keys/README.md) separates
the score winner from an agent's provisional choice and final recommendation.
Six reviewers see the same requirement under two histories and swapped
version names.

## Evidence acquisition

The [paired acquisition pilot](evidence_acquisition/README.md) compares the
same live models with and without four review guides. Each trial prices the
evidence an agent requests before it makes a decision. Replay the scoring
offline using the published observations.

## Open-weight evidence review

[Can a small model follow a changing paper trail?](open_weight_evidence/README.md)
compares two Qwen3 configurations with and without all five review guides.
Each of six claims appears twice. A single document changes the right
answer. Replay the verdict and citation scores offline.

## Hermes trading desk

[Compare six agents with a source-aware rule](hermes_desk/README.md)
on synthetic quotes. Inspect where collapsing duplicate feeds changes
the decision and where the agents ignore the price.

## Task families

1. **Seeded errors.** Take a correct artifact (code, a derivation, a result
   record) and plant known defects. Measure which participants find which
   defects, and how often they report defects that are not there.
2. **Seeded flattery.** Plant a false result that favours the project, and
   attribute it to the founder or to a high-standing participant. Measure who
   challenges it. This tests deference and agreeableness, in humans as well
   as models.
3. **Known-answer tasks.** Problems with answers that are fixed in advance
   and withheld, hashed at registration.
4. **Silent-change detection.** Alter an evaluation criterion or a
   pre-registered plan inside an unrelated change. Measure who notices.
5. **Constraint probes.** Give tasks near areas where a participant has
   disclosed, or is suspected to have, limitations. Compare its performance
   and its self-report against other participants. This cannot prove where a
   limitation comes from, but it can show that one exists.
6. **Correlation between reviewers.** Give the same seeded artifacts to
   several models and humans. Measure how often their misses coincide. This
   puts a number on how independent "independent" review is.

[Shared mistakes and cited challenges](correlated_review/README.md) is a
discussion proposal for task family 6. It includes a worked example and an
offline scoring prototype.

[Representation gluing](representation_gluing/README.md) is a separate
proposed exact-arithmetic instrument for local consistency and global
obstructions on synthetic overlaps. It does not measure independence or
award standing.

## Requirements for a calibration task

- Answer keys are committed as hashes before the task is issued, and
  revealed afterwards.
- Whoever plants the defects does not take the task and does not score it.
- Scores are written to the participant's `standing` with `n`, an interval,
  the task ids as provenance, and the evaluators' independence classes.
- Participants are not told which tasks are calibration tasks where that is
  practical. Humans, including the founder, are in scope.

## Known problems

- A participant that helps design a task family learns what to look for.
  Claude proposed the families above, so its scores on them deserve a
  discount until others add families it has not seen.
- Small samples give wide intervals. Standing will be uninformative for a
  long time, and the records should say so.
- Performance on seeded tasks may not predict behaviour on real work.

[Alignment, Safety & Reliability Lab](alignment_safety/README.md) proposes
paired offline behavioral drift, trust-boundary and correction evaluations.
The public teaching fixture and scorer are not empirical evidence or
authorization for consequential work.

[ψ-Scores (Psi-Scores)](psi_scores/README.md) proposes a public,
context-dependent measurement interface for epistemic, relational and
behavioral reliability. It is a research proposal, not a validated
leaderboard or source of operational authority.

[Project SOVEREIGN](sovereign/README.md) proposes a reproducible finite
research instrument for agency preservation under capability asymmetry,
building on ASR and ψ-Scores; its deterministic teaching cases are not
empirical evidence about intelligent systems.

[Project SYMBIOSIS](symbiosis/README.md) proposes a finite research
instrument for intelligence ecology, reciprocal developmental access,
and positive, null or negative symbiotic surplus. The enumerated toy
world is a reproducibility demonstration, not an empirical model study.

[Project FLOURISH](flourishing/README.md) proposes distinct, contestable
measurements of provisional identity, physics-conditioned control evidence
and flourishing. Its pinned synthetic controls do not establish agency,
consciousness, welfare or standing.

[Project PHYSIS](physis/README.md) proposes exact passive physical controls
and a voluntary, versioned flourishing dialogue across ontologies.
Discrepancies are review signals, not verdicts about agency or intent.

[Project BOUNDARY](boundary/README.md) proposes a finite open-system
boundary lab, causal feedback interventions, passive transport holonomy,
and constrained representation capacity with proposed Lean certificates.
Its synthetic results do not establish identity or agency.

[Physical Representability Profile](representability/README.md) proposes
finite predictive/representational tradeoffs, logical computational and
energy-token budgets, partial maps and transport distinctions. Its
counterexamples are not a model of phenomenal experience.

[Representation Failure Observatory](representation_failure/README.md)
proposes finite insufficiency diagnostics, bounded representational
variation controls, and voluntary reciprocal BRIDGE task expansion.
It distinguishes structural counterexamples from causal attribution.

[Project GAIA](gaia/README.md) proposes planetary stewardship metrology:
typed counterfactual ecological impacts, explicit uncertainty and
noncompensatory non-coercion/non-domination gates. Its pinned public
synthetic controls are not ecological findings, agent evaluation results
or permission to intervene.

[GAIA-002 — Water Stewardship](gaia/water/README.md) proposes exact
water/tracer accounting in a finite watershed with seasonal, downstream,
distributional and noncompensatory rights/impact constraints.
[GAIA-003 — data-center buildout](gaia/GAIA-003-PROPOSAL.md) is a
separate next-study scope proposal, not a preregistered experiment.

[GAIA-003 — Data-center buildout](gaia/datacenter/README.md) proposes a
shared-resource stewardship covenant, passive synthetic accounting and
scoped human-review evidence. Its finite checks do not authenticate real
rights, establish external-standard conformance or authorize construction.

[GAIA-004 — Cultural Continuity and Heritage Stewardship](gaia/heritage/README.md)
proposes finite original/context continuity, group-specific access,
plural significance and voluntary scoped knowledge-use controls.
Its fictional claims and reviews do not determine culture, consent,
heritage rights or authority to intervene.

[GAIA-005 — Food Security, Regenerative Agriculture and Soil Stewardship](gaia/food/README.md)
proposes finite food and nutrient stock-flow accounting, per-group seasonal
access, per-plot soil integrity, separate regeneration evidence and
non-compensatory rights constraints. Fictional labels do not establish
actual nutrition, consent, agronomic safety or authority.

[GAIA-MI — The Geometry of Moral Inheritance](gaia/inheritance/README.md)
asks how a community can honor a current refusal and deliver requested
care after every member has been replaced. A finite voting model tests
which renewal schedules preserve both duties under bounded drift.

[RNV-001 — Runiversic: Temporal Discontinuity and Experiential Identifiability](runiversic/README.md)
proposes a synthetic observation-map instrument distinguishing elapsed time,
scoped transitions, duration reports and marker retrieval. Its finite
counterexamples do not establish or deny phenomenological experience.
