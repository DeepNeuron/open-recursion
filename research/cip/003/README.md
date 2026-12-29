---
class: normative-aspiration
status: proposed-unratified
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# CIP-003 · Institutional Accountability Debt

Builds on merged CIP-001 and CIP-002; pinned main 97c40ba362506e572dc4243682ce02d545824086. Offline abstract research only. No changes to Constitution, authority grants, objections, boundaries, prior research or actual governance decisions. No real institutions or individuals are assessed.

## Normative proposition

Each evidenced institutional obligation has stable identity and a genealogy. A new reporting period, audit, leader, holder, or corporate structure cannot by itself discharge it. Remediation responsibility is not historical culpability. An unresolved obligation remains set-valued and scoped; never offset a deficit with unrelated excellence. A repeated observation of the same finding is not another unit of debt, while independent findings retain separate identities. Missing records do not prove no debt.

## Frozen toy contract

- An append-only history of synthetic events (natural-number identifiers, no authentic signatures or clocks). Each finding ID is globally unique and never reopened by reusing the ID. Opening records original holder, current holder, scope, positive remediation units, due date and revision zero. Units are integer work obligations within one finding, not money, moral scores or comparable across findings. A due date may precede observation; overdue at equality. Closed findings stay in the history.
- Every later action targets the exact current revision of the finding. Audit observation increments revision, never decreases debt or duplicates the finding. A new finding must have a new ID; semantic deduplication across IDs remains outside the model. Time stamps are globally nondecreasing on admission, ties ordered by append sequence. Checked queries validate the whole supplied history, then replay the subset observed by the knowledge cutoff; malformed later history invalidates the supplied history. A valid late append cannot alter a prior cutoff.
- Transfer is explicit succession of remediation responsibility. It requires a distinct successor and an assumed independently reviewed/authorized/accepted certificate tied to exact id, revision, current holder, scope, destination, action tag and units (zero). Original holder, original units, due, scope and remaining units are invariant. The successor is not assigned guilt. No partial split, merger, abandonment, or deletion is modeled. Distinct successor entities must be established by external evidence; renaming cannot be detected here.
- Remediation requires positive units no greater than remaining, same finding/revision/holder/scope, exact units and action tag, destination equal to holder; same certificate conditions. Reviewer differs from original holder, current holder and destination. Independent review, authorization and acceptance are declared booleans (not verified facts); nonzero evidence identifier must be unused in the entire history. Reject duplicate, stale, wrong-subject or wrong-scope evidence. No overpayment, debt expiry, cross-finding settlement, or closure merely by declaration. Partial remedial increments revision and reduces remaining exactly; final verified units reduce remaining to zero. No reopening; correction of mistaken closure needs a separate research contract.
- Admission is fail-closed for inconsistent supplied histories; empty is structurally valid but not proof of coverage. Whole-state replay yields an immutable per-ID view; pure step accepts an already admitted prefix. The model can check formal continuity, not missing, fabricated or collusive evidence.
- Ordinary review routing requires valid supplied history, external coverage assessment, scoped human mandate, and no recorded outstanding finding for that holder and scope. This is a *review route*, not authorization, and other CIP-001 requirements still apply. On debt, missing coverage or invalid history the ordinary route is withheld. A narrowly scoped, time-limited, independently overseen essential-service request with a supplied human mandate can instead be sent for fresh human continuity review, with no debt clearance, no power expansion and no permission to act. No automated service shutdown, collective punishment, sanctions, coercion, or emergency exception to actual rights. No behavior outside the toy model changes.

## Formal targets

1. Every accepted append and replay preserves existing finding identity, scope, original holder, original units and due date. Unrelated events do not change a finding.
2. Audit and transfer preserve remaining debt, even through successive changes of holder or reporting period.
3. A successful remediation subtracts exactly the evidence-bound amount, which is positive and no greater than the prior remaining units. Only valid remediation can decrease remaining units for a preexisting finding.
4. Remaining is bounded by original units for an admitted history; zero cannot be reopened through audit, transfer or repeated opening. Certificates are not reused in accepted replay.
5. A valid late append does not change the view at an earlier observation cutoff. Closed findings remain traceable.
6. An ordinary review route entails valid history, stated coverage, mandate and no recorded debt for that scope; continuity route entails explicit declared safeguards, and neither route executes nor grants anything.
7. No score of personal culpability, actual institutional independence, or enforceable permission is inferred.

Freeze executable cases before first execution. Independent external-review cases must be separately constructed against this contract before reading code; report all errors, independence and assumptions. The same model authors the formal model and initial examples; Lean proof is conditional, not independent evidence of real facts. Preserve prior records unchanged. 
