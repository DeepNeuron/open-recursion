# Proposed GAIA data-center stewardship covenant v0.1

**Status:** normative design proposal; unratified, not a legal instrument
or an assertion of conformance with any external standard.
**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-25;
limitation_origin: unknown.

## Purpose

Infrastructure capable of supporting increasingly powerful intelligence
must remain subject to physical limits, human rights, ecological protection
and contestable shared governance. It must not monopolize water, power,
land, transport, access corridors or public services merely because it can
pay more or generate useful computation. No required universal sharing
of privately owned assets, expropriation, compulsory participation or
transfer of title is proposed. Rights holders and affected communities
must retain meaningful representation, lawful process, dissent, redress,
and applicable ability to refuse or withdraw. No agent may grant itself
rights or infer permission from measurements or economic benefits.

Conservation, efficiency and absolute consumption are distinct. Improving
intensity is neither evidence of absolute improvement nor permission to
scale demand. Resource savings are not the same as ecological regeneration.

## External reference map — not imported requirements

Public authoritative summaries consulted 2026-12-25. The program can
interoperate with existing practice rather than inventing universal numeric
standards. Detailed standards may be licensed, jurisdiction-dependent,
revised or not applicable. Do not declare conformance without the
applicable complete standard, method, scope and qualified review.

| Reference | Potential interface |
| --- | --- |
| [ISO/IEC 30134-2:2026](https://www.iso.org/standard/30134-2?browse=ics) | PUE reporting, declared IT/facility boundaries; not an absolute ecological budget |
| [ISO/IEC 30134-9:2022](https://www.iso.org/standard/77692.html) | WUE use-phase reporting; additionally record basin, withdrawal, net consumption, source and season |
| [ISO/IEC 30134-6:2021](https://www.iso.org/standard/71717.html) | Energy reuse; require evidence of actual accepted delivery, not projected heat alone |
| [GHG Protocol Scope 2 Guidance](https://ghgprotocol.org/sites/default/files/GHG%20Protocol%20Scope%202%20Guidance.pdf) | Separate location-based and applicable market-based accounting; do not hide gross physical burdens or mix avoided-emissions claims into inventories |
| [IFC Performance Standard 3](https://www.ifc.org/en/insights-reports/2012/ifc-performance-standard-3) | Resource efficiency and pollution prevention process |
| [IFC Performance Standards objectives](https://www.ifc.org/content/dam/ifc/doc/mgrt/ps-objectives-english.pdf) | Community health, land, biodiversity, Indigenous peoples and cultural heritage review, including context-specific consent obligations |

This is a mapping of topics, not a reproduction of standards or legal
advice. GAIA's exact synthetic thresholds are intentionally not ISO,
IFC, GHG Protocol, or real permitting thresholds.

## Proposed common record contract

| Record | Machine-verifiable properties | Human-verifiable questions |
| --- | --- | --- |
| Service and alternatives | stable IDs, functional units, interval coverage; matched service or explicit deficit | Is demand legitimate, useful, realistically measured? Can reuse, no-build or phased capacity meet it? |
| Energy ledger | supply/loads balance, source/time IDs, absolute load and reserve per interval, no duplicate allocation | Are grid capacity, reserve and source attribution independently credible? Are community essential services protected? |
| Water ledger | distinct withdrawal, return, consumption, location, season, water quality, downstream/upstream budgets | Are allocation rights current? Are return flows, basin stress and ecosystem needs adequately represented? |
| Carbon and waste | lifecycle boundaries, emissions streams, documented mass flow and separate recovery claims | Are factors, suppliers, disposal paths and counterfactuals defensible? |
| Land/estate ledger | parcel/easement IDs, area and overlap, capacity/reserve and access-window constraints | Are ownership, tenure, customary interests, cultural heritage, protected habitat, access rights and competing claims correctly assessed? |
| Shared infrastructure agreement | named resource, holders/beneficiaries, capacity, reserved minimum, priority rule, expiry, revision and revocation references | Is sharing voluntary, non-exclusive where negotiated, affordable, fair, contestable and enforceable? Who bears costs and remediation? |
| Rights and review evidence | subject/version digest, provenance, reviewer, date, scope, status, independent review claims, disputes/revocations | Are the decision makers legitimate, affected parties represented and informed, consent obtained where required? Is an independent reviewer actually independent? |
| Restoration and exit | staged milestones, monitoring schedule, responsible party, reserved resources, closure evidence | Is restoration feasible and funded, is the exit plan credible, and are future operators held accountable? |

For real use, define a unit and quantity-kind vocabulary, geographic and
temporal resolution, scope and system boundary, measured/model-derived/
stipulated evidence classes, measurement uncertainty and coverage,
source artifact hashes/method versions, alternative causal baselines,
authentic signatures and role/authority verification, expiry and revocation,
and evidence-appropriate retention. Use transparent versioning and
independent verification; a hash is not evidence that a statement is true.
Preserve privacy, confidential contracts, Indigenous data governance and
authorized access; do not publish private titles, identity data or
sensitive sites by default. Publish appropriate aggregate impacts and
verifiable references rather than compulsory disclosure.

A resource rights register must be reconciled across **all simultaneous
claims**, not just one applicant. A real shared-estate protocol must
identify spatial overlaps, rights holders, easements and encumbrances,
maintenance and liability, access conditions, lawful refusal and dispute
resolution; physical area arithmetic alone does not settle title.
A sharing agreement is a specific voluntary arrangement, not an agent's
entitlement to a resource. Local constraints remain local; an excess
power or water allocation in one region/period cannot purchase a right to
violate another's bounds.

## Proposed lifecycle review checkpoints

1. **Need and alternatives:** independently reviewed service requirement;
   no build, existing capacity, alternative sites and staged growth.
2. **Planning and rights:** relevant land/resource rights, environmental
   and social assessments, community engagement, independent review,
   transparent shared-capacity allocation, redress and consent where required.
3. **Construction:** verify actual footprint and supply-chain terms;
   changes invalidate affected reviews until re-evaluated.
4. **Commissioning:** verify meter boundaries, resource budgets, performance,
   monitoring coverage, incident and correction pathways.
5. **Operation:** audited, time/region-specific actual measurements;
   changes in demand, capacity, rights, uncertainty or environmental condition
   trigger renewed review; no automatic scale-up.
6. **Closure/transfer:** verify liability, waste management, remediation,
   resource/estate access, restoration and obligations through transfer.

Each stage needs explicit human approval under applicable law and governance,
not automatic machine authorization. A known material breach blocks further
eligibility; unknown or contested claims defer. Human reviewers may reject
a passing arithmetic record. External standards, rights, local permits and
regulatory decisions remain context-specific; no universal limits or
automated override are proposed.

## Finite v0.1 coverage

The synthetic instrument instantiates a small subset: two periods of energy,
water, carbon and shared-capacity accounting; land/estate and corridor
reserves, food/protected land, waste and heat; candidate subject and review
payload hashes, synthetic gate state, expiry, dispute and revocation.
It does not verify actual title, permits, consent, access, signatures,
human independence, legal compliance, physical capacity, beneficial
outcomes, or all simultaneous applicants. Those are future research
requirements and independent human responsibilities. Neither GAIA nor
its eventual integrations have authority to approve a buildout.
