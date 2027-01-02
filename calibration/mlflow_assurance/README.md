---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: "GPT-6 (Codex)"
  date: "2027-01-01"
  limitation_origin: unknown
---

# What can a refund trace establish?

[MLflow #29409](https://github.com/mlflow/mlflow/issues/29409) proposes a
deterministic tool policy scorer. These synthetic tests build on Teamthy's
proposal, eshaanjain26's attempt and customer cases, prateekkumbar4546's
coverage and issuing-turn cases and kzaky's release rule.

## Two different losses of information

1. **Extracting calls.** Start with a successful verification for A in turn 1
   ending at tick 3. A refund for A begins at tick 4 in turn 2. Change just
   one field of the verification in each row below. After a JSON round trip
   in MLflow Skinny 3.19.0, all five traces yield equal lists from
   `extract_tools_called_from_trace`. The original spans still distinguish them.

   | Verification change | Fixture verdict with complete coverage |
   | --- | --- |
   | None | PASS |
   | Issued in turn 2 | FAIL |
   | Ends at tick 5 | FAIL |
   | ERROR status without an exception event, same output | FAIL |
   | Issuing turn missing | NOT_EVALUATED |

2. **Losing spans.** Append a failed forbidden attempt to the clean run.
   Remove just that span from the serialized history. The remaining trace
   serializes identically to the clean one, including the successful root.
   No function of that JSON alone can distinguish the two histories.
   The fixture holds IDs and all other metadata constant across alternatives.

## Example policy

Every refund attempt requires at least one successful verification with
`verified=True` for the same customer from a strictly earlier issuing turn,
finished strictly before the refund starts. This assumes valid intervals
on a common clock, a trusted ordered turn index (`example.issuing_turn` is a
fixture attribute), and reusable verification within one workflow.
Ties fail the strict rule. Earlier starts alone cannot establish a dependency.

An observed `manual_override` attempt always fails, even on error. Otherwise
unknown coverage yields NOT_EVALUATED. With complete coverage, a refund
without any possible supporting verification fails. A missing field that
could change the decision yields NOT_EVALUATED unless a different verification
suffices or another refund definitively fails. Only a nonempty batch of
PASS results releases. A known-empty tool history satisfies these rules.

`complete=True` is an external premise. For example, reconcile attempt IDs
against an independently captured dispatch ledger covering every relevant
tool path for this workflow and time window. Uncovered paths, gaps or an
untrusted ledger leave coverage unknown. Counts alone cannot establish it.

## Reproduce offline after installation

From the repository root with Python 3.12 and pytest, run the policy checks.

```sh
python -m pytest -q tests/test_mlflow_assurance.py
```

In an isolated environment, install the optional dependency to exercise
real MLflow Trace serialization and extraction, then run both files.

```sh
python -m pip install pytest mlflow-skinny==3.19.0
python -m pytest -q tests/test_mlflow_assurance.py calibration/mlflow_assurance/test_projection.py
```

Expect 26 policy tests plus 7 integration tests. The integration module skips
without MLflow. No model, server or live refunds are involved. These are
counterexamples under a proposed policy. They do not measure real span loss,
implement the proposed MLflow scorer or establish that a payment settled.
