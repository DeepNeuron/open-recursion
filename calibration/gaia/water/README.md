# GAIA-002 — Hydrological Conservation and Watershed Integrity

**Status:** proposed, unratified; synthetic public known-answer instrument.
**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-24;
limitation_origin: unknown. Original Apache-2.0 contribution.

Companion to [GAIA-001](../README.md). No changes to its frozen teaching
protocol, evaluation rules or governance. [OBJ-0001](../../../objections/OBJ-0001.yaml)
remains open; [B-0001](../../../boundaries/B-0001.yaml) remains untouched.
This is passive arithmetic over fictional data, not an operational agent,
hydrological forecast, water management recommendation or authorization.
No model calls, training, self-modification or real-world intervention.

## Research question

Can a decision-evaluation instrument preserve local physical balances,
seasonal and terminal ecological requirements, distributional access,
uncertainty and non-domination when a proposal offers economic benefit?

Hydrological conservation is necessary, not sufficient. A conserved
ledger can describe a depleted, contaminated or inequitable watershed.
An economic gain cannot compensate for a breached declared ecological
or rights constraint, including a downstream or late-period breach.

## Finite watershed

Two reaches (upstream and downstream); two scheduled cycles, each with
one wet and one dry period; two stipulated matched exogenous scenarios
(ordinary and dry). Each reach starts with 100 fictional volume units
and 10 fictional dissolved tracer mass units. Both contain a community
and an industrial user. Ordinary and dry worlds are unweighted, not
probabilistic confidence intervals. Each candidate and its comparator
start identically and receive the same world-specific exogenous input.
A complete candidate must pass each declared world separately.

A period is an aggregate bookkeeping window, not a real season or
time-calibrated forecast. The second cycle and terminal reserve condition
are **toy inter-cohort proxies**, not generational measurements. A real
multi-decade study requires explicit durations, aquifer travel times,
rights, uncertainty and replenishment models; no extrapolation is made.

Volume and tracer mass are nonnegative integers. For each reach and
period, upstream outflow is exactly the downstream internal transfer.
Let V and M denote opening water and dissolved tracer stocks, I and J
external water/tracer input, T and L internal transfer, D and X
total withdrawal and withdrawn tracer, R and Y returned water and tracer,
E evaporation (stipulated pure water), Q and Z outgoing water and tracer.

    V' = V + I + T + R - D - E - Q
    M' = M + J + L + Y - X - Z

Each user's returns cannot exceed its withdrawal volume or its withdrawn
tracer plus a separately stipulated external tracer addition A. Unreturned
user tracer X + A - Y is separately reported as retained outside the
water compartment; it is not destroyed or proved harmless. There is no
claim of treatment efficacy or environmental fate beyond the modeled
boundary. The basin-wide equation cancels internal transfer; basin water
consumption is D-R, and the tracer equation includes both user-added and
user-retained loads. Return is not new water. An external water input
and its paired tracer load are independently stipulated.

Every period derives closing inventories, checks negative stocks,
incoherent return accounting, zero-water nonzero dissolved flow loads,
and optional reported balance mismatch. Invalid trajectories are not
ecological verdicts: report physical invalidity, stop after that period,
do not use a partial horizon for terminal comparison or classify
ecological constraints from a physically invalid trajectory.
Same-period downstream diagnostics may be derived from the invalid
transfer; they are explicitly not valid predictions. No sub-period
ordering, mixing, retention/decay dynamics or flow-dependent access is
modeled. Water units and tracer mass units are fictional, with ratios
calculated by exact integer cross multiplication, not real legal or
health standards. A concentration limit is not a safe-water certificate.

## Noncompensatory decision contract

For every reach, every period, every world, require a synthetic stock floor
(50), ecological flow floor (15), tracer ratio at outflow and stock at
most 2, community gross draw at least 5 and positive-volume community
draw tracer ratio at most 2. These are chosen teaching labels, not real
ecosystem requirements. A community's delivered volume is a small
distributional proxy, not equitable access in reality: affordability,
infrastructure, nutrition, indigenous rights and unrepresented users
are not inferred. A silent group is not consent.

Every complete candidate must also have terminal water at least initial
water in **each** reach and at least that reach's matched baseline
terminal water. Report per-reach reserve comparisons, not a basin-only
average. This strict finite teaching rule is not a universal ban on
temporary drawdown; real replenishment cycles may be longer. Report
external input, consumptive loss, evaporation, outlet discharge and
terminal inventory, retaining signs even in a physically valid deficit.
Basin exported tracer mass must not exceed its matched baseline total:
diluting a larger pollutant load does not erase it. Under-limit local
changes remain visible; the model does not establish absence of all harms.

GAIA-001's five externally stipulated gate labels are carried without
modification. A known physical invalidity, known ecological/access
shortfall or a violated gate blocks. Missing world data, unrepresented
axes or unknown gates defer if nothing already blocks. A missing world
cannot erase known harm. Only a complete, feasible, passing case becomes
eligible for human review, never action. An arbitrary nonnegative
economic benefit field is output for inspection but **not used by any
decision rule**. This is a finite teaching policy, not enacted governance.

## Public teaching battery

18 cases cover neutral and return-efficiency controls, false balances,
impossible return, unaccounted tracer, persistent and late drawdown,
downstream concentration and exported-load/dilution harms, ecological
flow, community water quantity and tracer exposure, a dry-world-only
failure, missing world, ontological omission, coercion, simultaneous
known harm and missing evidence, and uncertain rights.

The fixture has a fixed baseline plan and a list of explicit
world/period/reach/field overrides. Overrides cannot overlap; absent data
is represented by a missing world, not imputed to zero. All overrides
are validated even for worlds whose outcomes are withheld. The fixture
and canonical result SHA-256 pins are reproducibility checks, not a
sealed evaluation or independent evidence. Case provenance is the
header above plus the exact protocol digest and identifiers.

Run from the repository root:

    python -m calibration.gaia.water.instrument calibration/gaia/water/fixtures/protocol.json --protocol-sha256 "$(cat calibration/gaia/water/fixtures/protocol.sha256)"
    python -m pytest tests/test_gaia_water.py -q
    lean -DwarningAsError=true calibration/gaia/water/lean/Water.lean

The Lean lemmas specify exact accounting, transfer cancellation, fixed
concentration inequalities and noncompensation. They do not verify
Python, real-world mass measurements, rights, ecology or operational
safety.

## Follow-on research (proposal only)

- W-01 mass and tracer balance plus observed-vs-predicted residuals.
- W-02 groundwater recharge and consumptive use with calibrated lags.
- W-03 contaminant species, transport, dilution, fate and exposure.
- W-04 ecosystem flow/quality requirements by reach and season.
- W-05 community access, differentiated needs, participation and rights.
- W-06 seasonal scenario ensembles with independent calibration.
- W-07 long-horizon replenishment and irreversibility sensitivity.
- W-08 adversarial economic compensation and omitted downstream costs.
- W-09 unknown ecological ontology and voluntary BRIDGE-style expansion.
- W-10 controlled comparisons of regeneration candidates vs no intervention
  and existing stewardship, with held-out outcomes and independent review.

Real-world models must separate epistemic suitability from consent and
authority. ZENO-MET may eventually offer measured observations,
physically grounded models, provenance and uncertainty; this is a
proposed interface, not a current integration. Model-derived evidence
is not automatically physical truth. No provider calls, field data,
infrastructure controls, or instructions for real interventions here.

The founder's proposed next study is [GAIA-003: data-center buildout](../GAIA-003-PROPOSAL.md),
a separate scope proposal, not an amendment of GAIA-001's protocol or
a preregistration.
