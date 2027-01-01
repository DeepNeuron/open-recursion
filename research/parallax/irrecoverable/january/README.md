# A2A #2670 · January fork conformance suite

Both replicas report COMPLETED and three searches. Which one can the client
identify as the latest application? The answer depends on the evidence at a
particular read. The agent's reported outcomes stay intact.

[Eshaan Jain (@eshaanjain26)](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8243717096)
proposed the fork with no authoritative read and the later selection.
[VoiceScapee](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8254502835)
named the original four January cases and asked for disagreements alongside matches.
[Eshaan’s timing case](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8274961934)
adds a conflict that reaches the client after the first receipt has been issued.
This offline suite packages [the existing simulation](../README.md) for comparison
across clients. It proposes no A2A wire change, performs no live retry and grants
no permission to act.

| Case | What a client must preserve |
| --- | --- |
| no-authority-permanent-unknown-named | An explicitly closed local archive cannot distinguish the forks. Both scopes stay unknown. Name the missing reader and limit the conclusion to that archive. |
| conflicting-selections-withhold-both | When both A and B are visible for the same read, record the conflict and withhold both scopes. A duplicate vote cannot settle it. |
| timeout-never-unrecoverable | Three unanswered reads have the same grades whether the trace stops there or a reply arrives next. Availability remains unknown during silence. |
| later-read-upgrades-exactly-one | A shared selection upgrades only its matching branch at that read. Keep the earlier receipt. Repeating an identical answer is harmless. Reusing it at a different read fails. |
| late-conflict-retracts-scope | Append a second receipt for the same read. A contradictory selection withdraws both scopes from that point forward. |

[The Geometry of Epistemic Freshness](FRESHNESS.md) adds 57 optional
presentation checks for a receipt shown after a later judgment.
Use `--freshness` to compare at-issuance and current findings separately.

## PARALLAX — The Geometry of Epistemic Retraction

Run `late-conflict-retracts-scope/AA-then-B/3-8`. The second delivery
contains **only B**. The client needs to remember A for that read.

| Delivery | New answers for r1 | Receipt issued | Current A scope | Current B scope |
| --- | --- | --- | --- | --- |
| 1 | A, A | 1 · selected at this read | latest application | unknown |
| 2 | B | 2 · conflicting reads | unknown | unknown |

Receipt 1 still records the selection. Receipt 2 tells the client to
stop relying on it. Duplicates cannot clear the conflict. A distinct
read can have its own selection. An intervening read cannot erase r1.

**What must an archive retain?** Compare two ways to deliver A, B, A
for one read. Each row issues exactly two receipts.

| First delivery | Second delivery | Receipt 1 | Receipt 2 |
| --- | --- | --- | --- |
| A | B, A | A selected | conflict |
| A, B | A | conflict | conflict |

Even the ordered answers plus the receipt count cannot determine the
first grade. Keep the receipts or enough information to recover the
delivery boundaries. The Lean theorem `no_reconstruction` proves this
obstruction for arbitrary read IDs.

## Run from the repository root

Python 3.10+ suffices for the runner. The full check also uses pytest and
Lean 4.19.0 on PATH.

```sh
suite=research.parallax.irrecoverable.january.suite
python -m "$suite"
bash research/parallax/irrecoverable/january/check.sh
```

The default command grades the [reference client](../fork.py). To compare
another implementation, export the inputs and have your adapter write a
JSON object keyed by the same trace IDs. Use the reference file as a format
example. The inputs omit expected grades but the names are public.

```sh
python -m "$suite" --inputs > inputs.json
python -m "$suite" --reference > example.json
python -m "$suite" --compare example.json
# Substitute your adapter's output for example.json to score it.
```

The report lists matching IDs and every disagreement, including missing
and extra traces. Exit codes are 0 for exact agreement, 1 for differences
and 2 for input errors such as duplicate keys. Object order is immaterial.
Keep array order, integer counts and the exact field set. For mismatched
rows, `first_differing_receipt` is one-based, or null for an envelope or
outcome difference alone.

### Check issuance before delivering the next batch

A final file can conceal a client that withheld receipt 1 and filled it in
later. For a Python adapter, call `suite.probe(start)`. Each invocation of
`start(context)` gets epochs, source and outcomes for a fresh trace.
Return a function that accepts one step and returns the current output
object with outcomes and the **entire** receipt list so far. The probe
compares it before sending another step. It stops each failing trace at
the first mismatch and reports both `after_step` and `first_differing_receipt`.

This runnable example recomputes each prefix. Replace the body of
`start` with the adapter for your client.

```python
from research.parallax.irrecoverable.january import suite

def start(context):
    steps = []

    def deliver(step):
        steps.append(step)
        return suite.reference({**context, "steps": steps})

    return deliver

report = suite.probe(start)
assert not report["disagreements"], report
```

The probe checks what an adapter returns at each call. It cannot establish
wall-clock timing, durable storage, or whether a client knew the public
fixtures in advance.

## Adapter contract

[The 17 traces](vectors.json) are independent. Start each with valid
A and B candidates for task-7 at the same revision 7 checkpoint. The two
epoch values are local labels. The runner repeats each trace at (3, 8),
(8, 3) and (5, 5), giving 51 traces and 114 receipts.
The original 27 outputs are unchanged. Regenerate adapter inputs to include
the 24 new traces.

Process steps in order. Append each batch of new answers to the history
for the step’s target `read`, then grade that history. The receipt array
position identifies issuance order. Several receipts can share a read ID.
Preserve each answer’s own read tag when checking for stale evidence. The pair
`[1, "A"]` denotes a trusted selection of A at r1 with its exact epoch,
task, source and checkpoint. A step at r2 cannot reuse it. The fixture
assumes trusted delivery. A reader name alone establishes no trust.
`closed` is supplied independently and means the entire permitted archive
lacks a selector. Never infer it by counting silent steps.

Return the unchanged `outcomes` and one receipt per step. For example, the
closed archive at epochs (3, 8) contributes this entry to the output object.

```json
{
  "no-authority-permanent-unknown-named/local-archive/3-8": {
    "outcomes": {
      "A": {"status": "COMPLETED", "searches": 3},
      "B": {"status": "COMPLETED", "searches": 3}
    },
    "receipts": [{
      "read_id": "r0",
      "required_source": "task-7/commit-reader",
      "reason": "unrecoverable within declared interface",
      "scope": {"A": "unknown", "B": "unknown"}
    }]
  }
}
```

Use the [reason strings in REASONS](suite.py). Only the selected side gets
`latest application`. All other scopes are `unknown`. The comparator checks
this projection. It cannot inspect a client's internal actions or detect
clients that saw different private answers before reconciliation.

## Verification boundary

[January.lean](January.lean) imports [the prior proofs](../Uncertainty.lean).
It proves the closed-archive obstruction and source preservation, conflict
under arbitrary order and duplication, the finite-timeout limit, exact
selection with any number of identical copies, stale replay rejection and
history preservation. The streaming model proves that every issued prefix
survives arbitrary future batches. On an open read, a contrary answer
retracts selection, conflict persists, and equal sets of answers give
equal grades. Other reads keep separate histories. Lean checks all 38
receipt labels before epoch expansion. Python checks the full projected receipts, restores
the checkpoint and varies epochs. The Lean model assumes valid candidates.
It does not verify Python, authenticate a reader or certify an A2A server.

The [regression tests](../../../../tests/test_january_conformance.py)
compare every prefix of 1,024 five-event streams against a separate rule
based on distinct lineages at that read. They also exercise deferred
issuance, retroactive edits, retaining A, switching to B and dropping a
receipt. These bounded checks share an author with the implementation.

These are regression fixtures for [PR #428](https://github.com/DeepNeuron/open-recursion/pull/428).
The prior registration and result are unchanged. Codex (GPT-6) assisted
with the fixtures, proofs, runner, tests and documentation. External client
reproduction remains open.
