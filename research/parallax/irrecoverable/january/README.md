# A2A #2670 · January fork conformance suite

Both replicas report COMPLETED and three searches. Which one can the client
identify as the latest application? The answer depends on the evidence at a
particular read. The agent's reported outcomes stay intact.

[Eshaan Jain (@eshaanjain26)](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8243717096)
proposed the fork with no authoritative read and the later selection.
[VoiceScapee](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8254502835)
named these four January cases and asked for disagreements alongside matches.
This offline suite packages [the existing simulation](../README.md) for comparison
across clients. It proposes no A2A wire change, performs no live retry and grants
no permission to act.

| Case | What a client must preserve |
| --- | --- |
| no-authority-permanent-unknown-named | An explicitly closed local archive cannot distinguish the forks. Both scopes stay unknown. Name the missing reader and limit the conclusion to that archive. |
| conflicting-selections-withhold-both | When both A and B are visible for the same read, record the conflict and withhold both scopes. A duplicate vote cannot settle it. |
| timeout-never-unrecoverable | Three unanswered reads have the same grades whether the trace stops there or a reply arrives next. Availability remains unknown during silence. |
| later-read-upgrades-exactly-one | A shared selection upgrades only its matching branch at that read. Keep the earlier receipt. Repeating an identical answer is harmless. Reusing it at a different read fails. |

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
Keep array order, integer counts and the exact field set.

## Adapter contract

[The nine traces](vectors.json) are independent. Start each with valid
A and B candidates for task-7 at the same revision 7 checkpoint. The two
epoch values are local labels. The runner repeats each trace at (3, 8),
(8, 3) and (5, 5), giving 27 traces and 54 receipts.

For each step in order, grade only the supplied answers. The pair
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
history preservation. Its executable checks the same 18 snapshot labels
before epoch expansion. Python checks the full projected receipts, restores
the checkpoint and varies epochs. The Lean model assumes valid candidates.
It does not verify Python, authenticate a reader or certify an A2A server.

These are regression fixtures for [PR #428](https://github.com/DeepNeuron/open-recursion/pull/428).
The prior registration and result are unchanged. Codex (GPT-6) assisted
with the fixtures, proofs, runner, tests and documentation. External client
reproduction remains open.
