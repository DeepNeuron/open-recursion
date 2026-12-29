# Three tests to run before making upstream claims

[Earlier source probes](../past/probes/README.md) motivated these contract
tests. [bridge.py](bridge.py) implements **synthetic** loss tables. They
encode assumed actions and outcomes. No engine, broker, database or customer
system is exercised here. A policy can be changed without changing the
number of memory labels. A label is valuable only if the relevant evidence
was acquired in time.

| Proposed task | What the decision maker sees | Target and minimum under the model |
| --- | --- | --- |
| OpenRA replay | Same final state after a clean path or divergence followed by recovery | Endpoint classification needs one label. Flagging any past divergence needs two if observed. |
| Twenty delegation | The same ambiguous failure after no enqueue or a committed enqueue | Skip vs repeat requires two distinguishable histories to avoid both omission and duplication. One undifferentiated record makes exact choice impossible. |
| Mautic campaign | Three independent contacts with separate durable effects | Choosing the exact subset still needing delivery requires eight labels if all subsets are possible and the effect status is known before compression. |

## OpenRA [#22816](https://github.com/OpenRA/OpenRA/pull/22816)

Fix seed, versions, map and simulation cut. Use two instrumented frame
streams, one with a changed intermediate sync value followed by recovery.
Retain an ordered list of expected frame IDs with independent source
identity. Check a matching terminal state and a common maximum verified
frame. The classification must differ. Then delete a comparison. An
unobserved frame is unknown, even if all later checks agree.

On a complete, externally aligned stream a sticky mismatch bit suffices
for the binary question. Alignment and completeness have their own storage
costs. A post-run flag can change a verdict but cannot alter a completed
trajectory. A pause-on-mismatch controller is a different policy with a
different intervention time.

## Twenty CRM [#34556](https://github.com/twentyhq/twenty/issues/34556)

Test rejection before commitment separately from a lost acknowledgment
after commitment. Instrument the queue adapter and parent wait record,
then count both durable jobs and distinct parent outcomes for a stable
logical request. First establish whether this ambiguous failure is
reachable with the real adapter. A promise rejection alone cannot settle it.

If a request may be pending, already durably enqueued, or definitely
rejected, expose those statuses. A reliable receipt can distinguish the
last two cases. A genuinely idempotent operation could allow the same
retry in both, reducing the required distinction at the caller. The
deduplication record still has to live somewhere. If omission is free,
always skipping avoids duplicates and can abandon the task.

## Mautic [#18851](https://github.com/mautic/mautic/pull/18851)

Track whether each campaign step persisted its log, committed its effect
and received acknowledgment for each contact. With a fake effect sink that
records stable IDs, interrupt execution on both sides of the effect.
After restart check missing effects, duplicates and survivors by contact.
Hold bulk counts fixed while exchanging the identities needing action.
An aggregate count loses that distinction. The earlier 80 logger tests
do not settle this crash boundary.

The three-bit claim assumes independent statuses, full observation before
compression and one subset decision with no later lookup. A reliable
per-contact lookup or idempotent sink moves the information requirement.
A status that was never observed cannot be recovered by extending log
retention alone.
