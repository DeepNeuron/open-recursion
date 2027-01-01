---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# Which changes invalidate a refund approval?

[TryBrake, epochcurrent, farhansadik0 and mizukistudio](https://community.n8n.io/t/the-approval-came-20-minutes-too-late-does-your-workflow-still-run-the-action/343860)
discussed a late approval in n8n. Comparing every field would also invalidate an
approval after an internal note edit. Checking only the displayed amount would
miss a refund already issued by support.

This example proposes a policy for a single full refund. Freeze the terms the
person reviewed. Separately recheck whether a refund is still needed and whether
the decision is still live. Assume the note is informational and cannot change eligibility.

| Change before dispatch | Expected result |
| --- | --- |
| Internal note only | Allow one dispatch |
| Different order, recipient, amount or currency | Require fresh review |
| Support already refunded the order | No further dispatch |
| Unresolved prior effect | Reconcile first |
| Deadline reached before the answer or dispatch | Expire |
| Duplicate callback | Preserve the first decision and dispatch at most once |

Run `python -m pytest -q tests/test_refund_scope.py` from the repository root.
The tests use synthetic inputs, an integer clock and serial calls. A dispatch is
an intent to send. The model cannot establish settlement, crash recovery or
concurrent exclusion. It assumes an authenticated upstream decision and a
fresh snapshot. It exercises neither TryBrake nor n8n.
