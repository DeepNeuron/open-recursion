# Can a retry cross two independent stores exactly once?

[The local write test](README.md#can-a-retry-use-a-checkpoint-verified-before-a-competing-commit)
can reject a stale retry after two searches have already happened. Here
one database owns the authorizing checkpoint. A second database owns the
effect, an increment to a usage meter. They share no transaction.

**Claim for this model.** Each accepted intent produces at most one
committed increment, and the exact authorizing state is still current
when that increment commits. Eventual delivery, recovery and successful
local commits give at least one increment and eventual settlement. The
handler may run repeatedly. The stores can temporarily disagree about
completion.

## What has to cross the boundary?

Consider an initially unprepared receiver, a revocable authorization, a
non-idempotent effect and a sender that must eventually release its hold.

1. **Identify the decision.** Lost replies force a choice. A lost request
   and a committed effect with a lost reply look the same to the sender.
   Blind retry can duplicate the second. Stopping can lose the first. The
   receiver needs durable evidence that distinguishes the operation, or
   equivalent semantics in the effect itself. This example commits a
   stable ID and its exact request body with the increment. A total alone
   can equally well reflect other work.
2. **Order the effect against conflicting writes.** A receiver that has
   only an old authorization cannot distinguish an intervening change from
   no change. Even a final read leaves a gap. The authorizer holds the
   exact state from acceptance until the receiver's durable decision.
   Equivalent exclusion or ordering at the effect would also work.
3. **Learn when release is safe.** Silence is consistent with a message
   still in flight. If the sender releases on silence, a delayed first
   delivery can execute on stale authority. Completion evidence must
   return before release, unless some other mechanism makes that delivery
   impossible. A timeout alone cannot do so.

One successful request and a matching acknowledgment suffice in the
failure-free path here. The two causal directions are authorization before
effect and evidence of the effect before release. The receipt lookup models
the return path. This is not a universal packet count. Predelegation,
different cancellation rules or a shared transaction change the problem.

## Protocol and recovery

| Step | One local transaction | After interruption |
| --- | --- | --- |
| Reserve | Compare task, lifetime, revision and ordered checkpoint. Persist the intent and exclude changes to this task. | Scan pending intents. A repeated ID must carry the identical body. |
| Deliver | If unseen, increment the meter and store the receipt together. Otherwise compare the body and replay or reject. | Redeliver the same intent. A delayed copy after settlement finds the retained receipt. |
| Settle | After reading a committed matching receipt, mark done and advance the held checkpoint together. | Retry settlement. A completed intent cannot advance the task twice. |

The first effect must precede release because release requires its receipt.
No competing change can commit during that interval. The receipt survives
release, so a later copy cannot create a new effect. A permanently silent
receiver leaves the task blocked. Other tasks can still progress.

The dispatcher sends only committed intents. Both stores and the dispatcher
are trusted. One operation ID denotes one immutable decision in this
namespace, for one receiver and one skill. All writers respect the hold.
The model assumes durable history without rollback, permanent deduplication
records, representable counts and eventual recovery for progress. It does
not cover an independent physical action outside the receiver transaction,
abandoned reservations, or a requirement that revocation always take effect
immediately. There is no shared clock or automatic expiry.

## What does a receipt actually establish?

A transaction can commit successfully when a statement silently skips
its work. The following faults are deliberately injected into the local
fixture. For a two-unit operation starting at zero, the unchecked outcomes
are observable even if the dispatcher always uses the same operation ID.

| Fault | Unchecked result |
| --- | --- |
| Skip the meter update | A receipt allows settlement at zero units. |
| Skip the receipt insert | Two deliveries add four units. Settlement stays pending. |
| Rewrite the meter after the receipt insert | Both statements can report one affected row while the amount is wrong. |

The revised fixture reads back the participating rows **inside each
write transaction**, after the last write. Reservation requires the exact
pending intent and unchanged head. Delivery requires one meter, the exact
increment from its prior value and the matching receipt. Settlement
requires the completed intent and the expected successor head. A failed
check rolls back that transaction. After the fault is removed, retry the
same ID. If settlement failed, the receiver still has the original receipt.

These checks cost local reads and require no extra exchange between stores.
They cover the specified write faults. They cannot establish that a
preexisting receipt was truthful, repair a later rollback, or check an
effect that happened outside the receiver transaction.

## Reproduce

```sh
python -m playground.parallax.live.check_retry --coordination
python -m pytest tests/test_retry_coordination.py -q
```

[The checker](retry_coordination.py) enumerates 30 orders of two deliveries,
two receipt checks and one competing write after acceptance. In 19 orders
the hold blocks the write. Five require a recovery pass. All end with one
increment and one settlement. These counts describe the grid only.

[The tests](../../../tests/test_retry_coordination.py) race reservations,
delivery and settlement, reopen independent database files after lost
responses and force transaction failures. Broken controls deliberately
release on timeout, forget receipts, or separate the effect and receipt.
They retain stale, duplicate and missing effects as counterexamples.
No request leaves the fixture.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
  notes: Local SQLite controls for two independent stores and their commit checks.
```
