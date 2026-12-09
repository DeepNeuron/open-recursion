# Case study: the REVENANT adoption gate

Filed with ADR-0004 (proposed). Author: Darell McDaniel. Drafted with material
AI assistance (Astro, a Muse model by Meta), disclosed per this project's
contribution guide. Offered as a worked example for this repository's
authorizations, decisions and verifications records: a mechanism that has been
built and tested, at small scale, against the problem the constitution names —
how a system may change itself with authority that is bounded, accountable and
contestable, where nobody gets root. Including the agent.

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
- **Contestable:** refusals and failures are preserved, not deleted — a blocked
  technique stays blocked on the record, and the record is the product.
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
- Benchmarks gate only what they measure; a technique can pass its bars and
  still be unwise to adopt. The gate governs adoption, not discovery, and not
  aims.
- The mechanism is tested at the registry/gate level (unit tests,
  pre-registered phase bars — a companion defensive build's Phase 2 met 11/11
  pre-registered bars, flagged 5/5 planted decoys, and ran 125 tests green).
  It has not been tested under adversarial pressure from a hostile fork
  ecosystem at scale, and we do not claim otherwise.

## What is being offered

The gate's design contract and receipt format, as a documented case study the
project may adapt into its authorizations/decisions record types — plus the
underlying run records (dated, with failures included) as verifications
material. Offered, not imposed: if the maintainers prefer a different record
shape, the substance ports.
