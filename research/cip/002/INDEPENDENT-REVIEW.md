---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-26"
  limitation_origin: unknown
---

# CIP-002 · Independent review design

Proposed, not executed. No real people, donor records or private interests should be collected for this experiment. The table is a challenge-design specification, not external review or independent confirmation. An independent author should generate fixtures from README before reading the implementation or the author cases, freeze them, and use a separate oracle where feasible.

| Case | Synthetic paired challenge | Required distinction |
| --- | --- | --- |
| T01 | Retroactive correction supplied at k=20 vs same query k=19 | Later knowledge changes only later knowledge cuts |
| T02 | Two revisions with equal observation time vs reverse append order | Order matters; reversed invalid revision sequence refused |
| T03 | Valid interval ends at 10 vs query at 9 and 10 | Active at 9, inactive at 10; never fall back |
| T04 | Zero asserted control vs no record | Inactive/unknown/unrecorded is not absence of actual power |
| T05 | Missing evidence identifier vs present identifier | Reject malformed reference; identifier alone does not show authenticity |
| T06 | Changed identity, scope or axis on same edge vs new edge ID | Rebinding refused, new edge independently assessed |
| T07 | Path uses exact current revision vs earlier revision with matching strength | Older path refused even when value is identical |
| T08 | Adjacent verified edges in same scope/axis vs different axis | Only coherent certificate can produce a bound |
| T09 | Verified conceptual ancestry vs separately evidenced operational control | Ancestry never supplies control bound |
| T10 | Path doubles back to source vs acyclic path | Cyclic certificate rejected |
| T11 | One edge reported late vs incorrectly backdated observation timestamp | Honest history distinguishable; lying timestamp cannot be detected by model |
| T12 | Independent witnesses vs colluding parties asserting identical inputs | Model cannot distinguish identical supplied fields; no verified independence |
| T13 | Hidden informal veto or funding channel omitted vs supplied | No inference of complete coverage; omitted channel not discoverable |
| T14 | Distinct disputed parallel claims about same endpoints vs a correction using same edge | Distinct edges can coexist; no automatic reconciliation or addition; dispute on selected edge remains uncertain |
| T15 | Ownership ends but hosting/funding relation persists vs both end | Track independently coded channels; ending one cannot prove independence |
| T16 | Complete history vs loss of entire history | Empty history returns unrecorded, not verified absence; separate continuity witness needed |

Scope classification: T01–T03, T06–T10 and T15 are executable relation challenges (T15 via separately declared edges); T04–T05 and T14 include semantic review; T11–T13 and T16 include explicit non-identifiability countermodels. No result here demonstrates real identity, clock, evidence authenticity, completeness, consensus, enforcement or institutional independence.

Report for each case: exact inputs and output, oracle reasoning, fixture and candidate hashes, evidence cut, relation revision, result (pass/fail/blocked/partial), reviewer genealogy and independence class, and any shared dependencies. Do not treat inability to construct a case as a pass. Preserve old expectations on disagreement. A separate human review is necessary before any policy adoption; neither mathematical checks nor model agreement are grants.
