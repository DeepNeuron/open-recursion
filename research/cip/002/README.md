---
class: normative-aspiration
status: proposed-unratified
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-26"
  limitation_origin: unknown
---

# CIP-002 · Temporal Authority Genealogy

Depends on CIP-001 at merged main 67db655ada9be46e45d7d3929b217c0db10494b6. Offline abstract research; no ratification, grants, actor surveillance, real civic execution, trust oracle, or authority changes.

## Problem

Historical ancestry and current control are different. Control can propagate via economic, infrastructure, formal, informational or delegated relationships; influence can remain after a title changes. We should retain historical assertions and corrections, not manufacture either founder independence or permanent founder privilege. Knowledge that arrives late can change a retrospective account without changing what was known earlier.

## Frozen toy contract

* Event identity: edge ID, immutable endpoints, scope, axis (CIP-001's six ordinal dimensions) and kind (ancestry or control). Revision is consecutive starting at 0 per edge; observation timestamp is nondecreasing across accepted events, ties resolved by append order. Source and target differ; evidence ID is nonzero but its authenticity and independence are assumed. All numbers synthetic. No semantic identity resolution, signature or trusted clock.
* Effective interval is half-open [start, end), optional unbounded end; empty/inverted intervals refused. An ancestry edge must have strength zero. A verified control edge requires positive strength. Other control statuses may carry any asserted strength but never supply a verified bound.
* Admission checks the entire previous history via replay when accepting external histories. A valid append preserves all previous events. Invalid events are refused, not silently dropped; the entire supplied history is invalid if one event is invalid. Direct abstract query helpers assume admitted history; checked entry points distinguish invalid history from unavailable edges.
* Query at effective time t and knowledge cut k: latest appended revision for that edge with observedAt <= k and start <= t. Later-effective revisions do not take precedence early. Once selected, an expired or withdrawn revision is inactive: **never fall back** to an older assertion. A contested or declared nonexpired assertion is uncertain; verified ancestry is genealogy only; verified nonexpired control supplies an ordinal bound. Unrecorded is different from inactive or unknown. This is a piecewise override convention, not universal bitemporal semantics; overlapping corrections are allowed and ordered by admission. Future effective queries are projections, not observed fact.
* No inference that absent records or inactive edges mean an actor lacks power. Coverage is a separate assessment in CIP-001. Founder names and ancestry convey no authority, votes or veto.
* A path certificate is a nonempty ordered list of exact selected event records at one query cut, all verified active control in one scope and one axis. Endpoints must connect, no repeated nodes; all strengths positive, target exact. Bottleneck minimum is an illustrative conservative ordinal path bound under an explicitly assumed compositional rubric, not actual causal or voting strength. No sum, cross-axis mixing, coalition detector, or automatic authorization. Uncertain, expired, superseded, genealogy, mismatched scope or disconnected path is refused; no path is not proof of independence.

## Formal targets

1. Accepted append retains prefix and all historical events; replay accepts valid successive append and rejects invalid histories.
2. A record observed after k cannot change the view at k; an event effective after t cannot change view at t.
3. A visible selected event must satisfy edge ID, observation and effective-start conditions (selection soundness).
4. A visible newer matching event replaces the older selection, including expiry or withdrawal; no fallback.
5. Ancestry and uncertain status do not produce a verified control amount.
6. A valid path's bound is positive and cannot exceed any of its edge strengths; empty paths are refused, not grants. Scope, endpoint and identity checks are executable.
7. Maintaining genealogy does not imply current control. No authority is granted by any function.

## Independent-review protocol

Freeze concrete Lean examples before execution. Preserve any mismatches; never silently rewrite a frozen expectation. The same model authored this contract and candidate, hence author-reported only. Ask a separate reviewer to construct new fixtures from this contract before reading code, record independence class and dependencies, exact revision, assumptions, expected and observed result. Correlated model evidence is not external confirmation (Constitution Art. 2).

Independent challenge families: retrospective corrections; same-time order; interval boundary; unsupported independence claim; missing provenance; identity or scope change; stale path; mixed dimensions; historical vs current control; cycles; inaccurate observation timestamps; colluding witnesses; unrecorded shadow control; competing claims; change in ownership with unchanged funding dependence; loss of an entire record history. The last five are partly outside the oracle; do not claim detection of facts not recorded. A reviewer must include positive controls, and report not-run/blocked separately.

## Governance

Preserve Constitution, grants, open OBJ-0001/OBJ-0002, GQ-0001–0003 and B-0001 unchanged. No operational agent, training, self-modification, automatic governance, political campaigning, identity profiling or voting. Effective authority review concerns material control over institutional decisions; protect personal beliefs and private cognitive data. Real-world inference and auditing need appropriate evidence, contestability, privacy and human oversight. No proposal here purports to establish that any natural person or institution exercises a particular influence.
