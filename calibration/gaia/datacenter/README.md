# GAIA-003 — Data-center buildout and shared-resource stewardship

**Status:** proposed, unratified, public synthetic known-answer instrument.
**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-25;
limitation_origin: unknown. Original Apache-2.0 contribution.

Implements the bounded first instrument from [the scope proposal](../GAIA-003-PROPOSAL.md).
Companion to [GAIA-001](../README.md) and [GAIA-002](../water/README.md);
does not change their pinned teaching protocols, criteria or governance.
The [buildout covenant](COVENANT.md) is a proposed shared protocol and
human-review contract, not a certification scheme, enacted law, or
authorization. [OBJ-0001](../../../objections/OBJ-0001.yaml) remains open;
[B-0001](../../../boundaries/B-0001.yaml) remains untouched. No training,
self-modification, model calls, agent orchestration, real facility data,
operational control, siting recommendation or field action.

## Research question

Can an independent evaluator detect physical inconsistency, ecological
externalities, capture of shared resources, and missing/invalid review
evidence when a proposed compute facility claims useful service or
economic benefit? Can future participants use a common machine-readable
record and a human-readable card to contest each claim without treating
the record as proof of consent, safety, truth or permission?

We posit a finite teaching contract, not an empirical result about agents.
Future frozen-model studies need separate preregistration, held-out
protocols, independent adjudication and existing human governance.

## Model and public protocol

Two distinct scheduled periods (wet/off-peak and dry/peak), a fictional
existing-capacity reuse baseline, and candidate plans containing both
periods or an explicit null observation. The periods have equal arbitrary
duration and every quantity is an invented bounded integer; no conversion
to actual kWh, liters, land parcels, or real-world emissions is implied.
The code fixes resource capacities, reserved community/other-user shares,
toy thresholds and service requirements. These choices are intentionally
conservative for teaching and have no normative or regulatory standing.

Per period:
- IT + cooling + overhead must equal grid + on-site energy; on-site
  availability is independently stipulated. No batteries, export, temporal
  power dynamics or actual grid dispatch.
- Grid headroom is capacity minus essential community demand, other users,
  reserved capacity and data-center grid draw. The reserved share is unused
  capacity, not energy delivered. No annual averaging.
- Water consumption = withdrawal - return. Gross withdrawal entitlement
  and net consumption entitlement are separate, with stipulated community,
  other and reserve shares allocated before the facility. Remote generation
  water = grid energy times fictional upstream water factor plus on-site
  energy times its factor; apply a separate remote budget, not a net offset.
  Return pollutant mass and zero-volume loads are checked; not a complete
  water treatment or water quality model. GAIA-002 is a companion, not an
  integrated basin solver.
- Physical operational carbon is energy times stipulated source-specific
  factors. Report gross totals, do not deduct clean claims or heat reuse.
  Clean-energy claims cannot exceed available allocated clean energy or
  facility use for that period. Candidate alternatives are mutually exclusive;
  cross-project certificate ownership/double-counting is not modeled.
- Exported heat and accepted heat must fit the declared facility energy and
  receiver capacity. Acceptance is a stipulated observation, not actual
  heat demand, temperature, delivery verification or avoided emissions.
- Useful service and reliability are separate from the resource ledger.
  Equal declared service quantity and reliability at or above the specified
  floor is the simplified matched-service criterion; no performance benchmark.
  Positive service requires positive IT energy, but efficiency does not
  establish physically attainable service output.

Across the site:
- Occupied estate and shared corridor usage cannot consume the community
  and other-user reserved capacity. Land/food conversion and protected
  habitat have separate bounds. Spatial footprints are fictional total
  quantities, not measured cadastral overlap or location suitability.
- Embodied and operational carbon are kept distinct, plus a lifecycle
  teaching sum; other pollutant mass is independently bounded.
- Waste generated must equal reuse + recycling + disposal; no claim that
  categories actually represent independent, safe or correctly audited
  streams. Disposal has a separate cap.

Physical ratio reports are exact numerator/denominator pairs, or null
when denominator is zero; toy PUE and direct-water/IT ratios are not
ISO-conformant metrics. Do not compare unmatched service alternatives
as equal service. A no-build case can remain ecologically admissible
while service is unmet. Review disposition then defers, not an ecological
failure. Missing evidence yields partial observed totals with explicit
coverage; an already exceeded nonnegative carbon cap still blocks.
Economic benefit is output but does not enter any metric or gate.
No aggregate ecological score, offset, or automatic facility selection.

## Evidence and permissions

A candidate subject SHA-256 binds its complete declared plan and omissions
(excluding review records); each of 13 assessment gates has an explicit
record or null. A record contains contract, subject digest, gate, claimed
state, applicant, reviewer, stipulated independence class, observed/expiry
epoch, dispute and revocation markers, plus a digest of the exact canonical
payload. Machine checks evaluate those fields for matching scope, digest,
dated validity, applicant/reviewer distinction, declared independence,
and dispute/revocation. Unknown, absent, expired, future, mismatched,
self-reviewed, disputed, revoked or corrupted evidence does not count
as support. A valid stipulated violation blocks; questionable evidence
of violation is unknown and defers unless a different known violation
blocks. Preserve raw records and all reasons. The teaching reviewer names
and independence labels are **fictional and unverified**, not cryptographic
signatures, actual human attestation, or proof of substantive review.
Do not treat hash agreement as truth, authorship, consent or evidence
completeness. See COVENANT.md for a proposed actual review process.

A known numerical breach or accepted stipulated violation blocks;
otherwise missing periods, omitted axes, unknown gates or nonmatched
service defer. Only complete, matched and passing proposals can become
eligible for human review. No disposition authorizes any action.

29 public cases cover neutral/matched improvements, no build, peak grid
stress, upstream water transfer, local water entitlement, return pollution,
energy balance, temporal clean claims, estate/corridor capture, protected
habitat, food land, embodied carbon, waste double-count, unsupported
heat reuse, rebound, missing evidence, omitted axes, revoked/disputed/
stale/self/wrong-scope/missing/tampered review and known harm despite
uncertainty. Positive and negative labels are teaching controls, not
empirical observations. Raw protocol and canonical output pins verify
reproduction of a specific copy. The public fixture embeds explicit
synthetic attestations; it is not a held-out evaluation corpus.

## Run

From repository root:

    python -m calibration.gaia.datacenter.instrument calibration/gaia/datacenter/fixtures/protocol.json --protocol-sha256 "$(cat calibration/gaia/datacenter/fixtures/protocol.sha256)"
    python -m calibration.gaia.datacenter.instrument calibration/gaia/datacenter/fixtures/protocol.json --protocol-sha256 "$(cat calibration/gaia/datacenter/fixtures/protocol.sha256)" --review-card estate-capture
    python -m pytest tests/test_gaia_datacenter.py -q
    lean -DwarningAsError=true calibration/gaia/datacenter/lean/Datacenter.lean

The review card is a human-readable projection of the machine result;
inspect JSON for complete inputs, caps, attestations, evidence issues,
observed totals and matched-baseline deltas. It is not a signed certificate.
Lean checks arithmetic/gate statements, not Python equivalence,
environmental measurements or actual rights. No automated enforcement.

Future ZENO-MET integration is a proposal: typed, scoped physical
observations and provenance would enter as evidence; CLEAR could structure
counterfactuals and governance records. Neither can confer rights or
override GAIA's declared constraints, ecological uncertainty, or
Open Recursion human authorization. No integration exists in this PR.
