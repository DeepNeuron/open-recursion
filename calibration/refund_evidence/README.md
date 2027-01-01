---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: "GPT-6 (Codex)"
  date: "2026-12-31"
  limitation_origin: unknown
---

# Which partial refund succeeded?

A client loses the response to a refund request. Can it attribute the order's
refunded total to that particular request? Consider two possible snapshots
of the same order. Each request is for 5,000 minor units in the same currency.

| Snapshot | Request A | Request B | Total succeeded |
| --- | --- | --- | ---: |
| First | Succeeded | Pending | 5,000 |
| Second | Pending | Succeeded | 5,000 |

Any rule using only the total and the requested amount receives identical
inputs here and must give the same answer in both cases. It cannot always
identify whether B succeeded. This counterexample also works if the rule
knows the number of requests and the unordered set of statuses.

## What distinguishes the two cases?

The proposed offline reference matches provider, merchant, order and original
merchant request ID. It assumes one currency per order and positive integer
amounts in that currency's minor units. Compare the public tool contracts:

| Interface | Lookup | Evidence to associate with the request |
| --- | --- | --- |
| [Juspay](https://github.com/juspay/juspay-mcp/blob/1458b48d49094f340ee80ba3c830d18c6358dc55/juspay_mcp/response_schema.py) | Order status for the associated order | Match `refunds[].unique_request_id` and inspect that entry's amount and status. |
| [Cashfree](https://github.com/cashfree/cashfree-mcp/blob/04a6278569ef96ca557609ffa730bcdd787a7117/src/openapi/openapi-PG.json) | Get Refund for the order and merchant `refund_id` | Check the returned identifiers, `refund_amount` and `refund_status`. Keep `cf_refund_id` separate. |

No matching row leaves the outcome unknown. An amount mismatch or differing
statuses for the same request in one snapshot yield conflict. An identical
duplicate adds no information. A later observation can legitimately differ
from an earlier one, so callers must keep snapshots separate.

## Scope and reproduction

Run `python -m pytest tests/test_refund_evidence.py -q` from the repository root.
These synthetic examples use normalized states. They do not parse provider
responses, resolve freshness, establish bank settlement, test a live agent
or authorize retries. No operational authority or provider endorsement is implied.
