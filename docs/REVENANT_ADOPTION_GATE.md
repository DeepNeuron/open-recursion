# Case study: the REVENANT adoption gate

Filed with ADR-0004 (proposed). Author: Darell McDaniel. Drafted with material
AI assistance (Astro, a Muse model by Meta), disclosed per this project's
contribution guide. Offered as a worked example for this repository's
authorizations, decisions and verifications records: a mechanism that has been
built and tested, at small scale, against the problem the constitution names —
how a system may change itself with authority that is bounded, accountable and
auditable, where nobody gets root. Including the agent.

## The system it governs

REVENANT is a governed learning layer over ARTEX (an open-source autonomous
pentest agent), public at github.com/Insider77Circle/REVENANT. A Scout reads
code from the upstream fork ecosystem (12,503 forks at last census, 2026-12-08)
and extracts candidate techniques into a registry — 96 techniques, **all still
candidates, none adopted**. A Builder reimplements selected techniques
clean-room (it never copies or executes fork code). Nothing the Scout or
Builder produces enters the running system except through the gate.

## The gate

Adoption of any technique requires ALL of:

1. **Feature flag ON for that technique** — default is OFF; the overlay ships
   inert.
2. **A passing benchmark** — pre-registered bars, run against the technique;
   a failed benchmark blocks that technique permanently, not until retry.
3. **A recorded human approval** — a named human's decision, stored,
   attributable.

The gate refuses if any condition is missing. Every gate decision — approvals,
refusals, benchmark results — is written to a **hash-chained receipt log**, so
the authorization history is tamper-evident and auditable after the fact.
(Phase 2 of the build: gate CLI + receipts, 14/14 tests passing, 2026-11-22.)

## Properties, mapped to this repository's scaffold

- **Bounded:** the agent's self-modification surface is exactly the registry;
  it cannot adopt outside it, and it cannot adopt at all without conditions
  1–3.
- **Accountable:** every adoption names its human approver and its benchmark
  evidence in the receipt chain.
- **Refusals remain auditable:** refusals and failures are preserved, not
  deleted — a blocked technique stays blocked on the record, and the record
  is the product. (This property is preservation, not contestability: see
  Limitations and the proposed amendment below.)
- **Policy changes are gated too:** two later modules were themselves filed as
  governed candidates with pre-registered kill criteria. FRONTIER
  (information-gain re-ranking of the work queue) dies on <10% improvement in
  time-to-first-finding/findings-per-1k-tokens or >5% coverage regression.
  NEGATIVE GRAPH (failure-constraint propagation with expiring, defeasible
  constraints and a probation quota so new techniques cannot be starved) dies
  if findings lost exceed 2%, token savings fall below 15% in long runs, or a
  replay audit is breached. Interaction between policy modules is benchmarked
  factorially (module × technique) so effects stay attributable.
- **A third module, ANTI-HONEYPOT** (a staged probe ladder that tests whether
  a target is a honeypot before the agent engages it), carries the same
  discipline, including a self-referential kill criterion: if a merely
  prompt-primed agent matches the module's cost-adjusted detection, the module
  dies and the prompt ships instead.

## Limitations (disclosed)

- Scale is small and the human gatekeeper is one person, who is also the
  system's architect: a bias and a single point of failure, not a solved
  problem. Independent review is invited precisely because self-review by the
  gatekeeper is not independent confirmation.
- No independent appeal path exists in the current build; a refusal can be
  inspected and cited, but reconsideration is decided by the original
  gatekeeper. Role-separated appeal, per Article 7.3, is an open design
  question this case study does not answer.
- Benchmarks gate only what they measure; a technique can pass its bars and
  still be unwise to adopt. The gate governs adoption, not discovery, and not
  aims.
- The mechanism is tested at the registry/gate level (unit tests,
  pre-registered phase bars — a companion defensive build's Phase 2 met 11/11
  pre-registered bars, flagged 5/5 planted decoys, and ran 125 tests green).
  It has not been tested under adversarial pressure from a hostile fork
  ecosystem at scale, and we do not claim otherwise.

## Proposed amendment: SECOND READING (design only, not built)

Raised by review of this case study (PR #3): if reconsideration runs through
the original gatekeeper, what catches the gatekeeper's own errors — the good
techniques a refusal wrongly kept out? SECOND READING is a proposed
error-correction loop scoped to **judgment refusals only** — techniques that
passed their benchmarks and were refused by human judgment. Benchmark
failures are measurements, not opinions, and stay blocked.

![SECOND READING — an error-correction loop for refusals](second-reading.png)

1. **Blind second reading** (after radiology double-reading): an independent
   re-score that sees the dossier and benchmark evidence, never the original
   refusal rationale. Disagreement beyond a pre-registered margin forces a
   documented re-decision. The second reader can escalate; it cannot adopt
   or overturn.
2. **Re-filing on new evidence** (after revise-and-resubmit): anyone may
   re-file a refused technique with materially new evidence; the gate must
   answer with a fresh receipted decision addressing that evidence.
3. **Sunset re-review:** every judgment refusal carries a review date
   (proposed: 90 days, or a material change in the ecosystem). At the date
   the technique is re-benchmarked and returns as a fresh decision packet.
4. **Miss accounting:** when a refused technique later succeeds elsewhere,
   the Scout logs a GATE MISS in the receipt chain, and the gate's miss rate
   is published with the registry — the gate becomes a governed candidate
   with a falsifiable record of its own.

Authority does not move: the human gatekeeper still decides every adoption
and every re-decision. Pre-registered kill criteria: if blind second readings
agree with the original refusal in ~all of the first 20 cases, the channel
carries no signal and is reduced to a sampled audit; if re-hearings produce
zero reversals over two cycles while GATE MISSes accumulate, the loop is
theater and dies; if more than 40% of refusals escalate, the second reader is
noise and is recalibrated or removed.

## What is being offered

The gate's design contract and receipt format, as a documented case study the
project may adapt into its authorizations/decisions record types — plus the
underlying run records (dated, with failures included) as verifications
material. Offered, not imposed: if the maintainers prefer a different record
shape, the substance ports.
