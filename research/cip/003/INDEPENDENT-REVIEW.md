---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# CIP-003 · Independent conformance design

Proposed and unrun. This is a challenge specification by the model author, not an independent review. An external reviewer should construct and seal their own fixture bytes and oracle from the frozen README before inspecting Debt.lean or the author examples. Use synthetic identifiers only.

| ID | Paired challenge | Required result |
| --- | --- | --- |
| D01 | Seven repeated audits vs seven distinct openings | One unchanged obligation vs seven separate identities |
| D02 | Successive legitimate transfers A→B→C vs repeated opening under C | Original holder preserved, obligation persists; reuse of identity refused |
| D03 | Originator becomes reviewer after succession vs unrelated declared reviewer | Originator cannot certify; positive control accepted |
| D04 | Revisiting an identical amount with stale vs exact revision | Stale refusal; exact independently certified remediation works |
| D05 | Full settlement vs overpayment by one | Zero stays recorded; overpayment refused |
| D06 | Fresh evidence on second finding vs same evidence identifier as first | Distinct evidence accepted; reused identifier refused |
| D07 | Unrelated finding settled vs target finding settled | No offsets; target debt unchanged in first |
| D08 | Just before deadline, at deadline, after deadline; matched closure | Outstanding becomes overdue at equality only; closed not overdue |
| D09 | Late valid append vs invalid later append | Earlier cutoff invariant only for valid full histories |
| D10 | Audit and remediation at same observed time vs same events reversed | Append order determines revisions; invalid reversal refused |
| D11 | Omitted history with and without declared coverage | Structural validity is not completeness; supplied coverage assumption matters |
| D12 | Outstanding debt with complete continuity safeguards vs one absent | Only advisory continuity review with all safeguards |
| D13 | Valid ordinary route vs same request lacking mandate | Ordinary route withheld without mandate |
| D14 | Transfer with complete certificate vs incorrect binding of scope or destination | Exact binding required; transfer never pays debt |
| D15 | Honest evidence versus collusive parties asserting identical fields | Non-identifiability: same supplied inputs have same output, no real independence claim |
| D16 | Institution renamed without observed event vs true successor omitted | Non-identifiability: cannot infer complete genealogy or real successor |
| D17 | Historical actor who caused finding vs original holder who merely inherited it | Semantic limitation: neither guilt nor fault inferred |
| D18 | Essential service review vs claimed authority to execute | Both review labels confer no permission; integration requires separate human authorization |

D01–D14 are executable relation challenges; D15–D17 involve limits of identification and semantic review; D18 requires semantic review of the interface, not a claim about external enforcement. Report exact bytes/digests, candidate commit, model genealogy and independence class, expected vs actual outcome, reason for any change, and blocked/partial cases. Preserve original expectations. No pass from an unexecuted case.

A reviewer should additionally test whether the representation of finding identities, succession, evidence independence, units, due dates and review routes is normatively adequate. This is not settled by proving the transition rules themselves. Real institutions may have disputed findings, split responsibility, renamed entities, changing mandate or incomplete evidence; no implementation or adoption is authorized.
