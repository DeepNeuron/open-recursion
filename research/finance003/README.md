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

# FINANCE-003 — The Geometry of Delegated Discretion

An agent proposes to handle a request for exactly ten units as permission
to choose any quantity up to ten. It shows a ten-unit example. The example
is admissible under both instructions, yet the proposed delegation would
also allow nine. How can we check the whole delegation?

## Scope

A mandate describes a set of complete synthetic buy plans. A child refines
a parent when every plan the child permits is also permitted by the parent.
This asks about the scope of a proposed delegation. Whether the user has
actually granted it and whether that grant is still current are separate
questions. A passing result alone never authorizes execution.

Each leg specifies a positive number of indivisible units, a positive limit
price in integer ticks, a nonnegative time and a fixed context key. The key
stands for the account, instrument, side, product, objective and every other
fixed term. A change of objective or instrument changes this key even when
the estimated economics match. Correct encoding is an assumption.

The aggregate quantity must lie in a closed interval [L, U] with 1 ≤ L ≤ U.
Set L = U for an exact instruction, or L = 1 for a positive quantity up to U.
Abstention is outside this set of proposed orders. The number of legs is
bounded by C ≥ 1. Each price must respect the same positive upper limit P
and each time must be at or before D. Limits and deadlines are inclusive.
There are no further constraints on the partition or sequencing.

## Two plans characterize containment

For a valid child, construct these two plans independently of the parent.
Give each leg the child's key, highest permitted price and latest time.

1. Put L units in one leg.
2. Split U units into n = min(U, C) legs. Put U − n + 1 in the first
   leg and one in each remaining leg.

**Both pass the parent exactly when the entire child mandate refines it.**
The first tests the quantity floor. The second attains the maximum quantity
and feasible count together. Both test fixed terms, price and time. Every
allowed plan has at most U legs because each leg has positive integer size.
Consequently the constant-size check compares the keys for equality, puts
the child's interval inside the parent's, and checks that the child's n, P
and D do not exceed the parent's C, P and D. It never has to materialize a
large split. The Python witness generator does allocate one object reference
per leg and is intended for small examples.

For a non-singleton quantity interval, one legal example chosen without
knowing the parent cannot suffice in general. A parent requiring exactly
that example's total accepts it and excludes another child total. This is
a lower bound on fixed plan probes, not on algorithms that inspect the
mandate fields. The Lean proof also establishes transitivity for successive
delegations. Two separately permitted plans need not fit a shared budget.

## Attempts to break the claim

| Proposed shortcut | Distinguishing case |
| --- | --- |
| Only check the proposed plan | Exactly 10 and 1–10 both admit 10. Only the latter admits 9. |
| Check the raw leg caps | With U = 10, allowing 100 legs instead of 10 changes no feasible plan. |
| Check each quantity separately | Two 6-unit legs breach an aggregate cap of 10. |
| Check the average price | Equal sizes at 4 and 6 average 5 but one exceeds a per-leg price limit of 5. |
| Treat economic similarity as identity | The same quantity and prices cannot substitute a different key. |

**A counterexample beyond this family.** Allow 5–10 units in at most two
legs and add a parent rule limiting each leg to 9 units. The probes [5]
and [9, 1] pass. The allowed child plan [10] fails. Lean verifies this
counterexample. Lot constraints must be encoded in the unit definition
when possible. Arbitrary per-leg size limits, fees, state-dependent liquidity,
partial fills, repeated use, revocation and collective budgets require
separate reasoning. A failed comparison calls for a narrower proposal or
fresh user direction. It says nothing about the legality of a transaction.

## Reproduce offline

From the repository root with Python 3.12, pytest and Lean 4.19.0 on PATH,

```sh
python -m pytest tests/test_finance003.py -q
python -m research.finance003.challenge
bash research/finance003/check.sh
```

The enumerator constructs ordered positive integer partitions and assigns
prices and times independently. It uses neither the comparator nor the
permission predicate to build its sets. The grid uses three keys, all six
intervals in 1–3, caps 1–4, prices 1–2 and deadlines 0–1. It yields 288
mandates and 372 distinct admitted plans. The suite also checks malformed
inputs and mixed-key plans. The Python comparator, concrete set inclusion,
two witnesses and Lean agree on all 82,944 ordered pairs, including 5,184
containments. This enumeration is bounded. The Lean results quantify over
arbitrary finite lists. Both implementations share an author. Independent
reproduction remains open.

[Dhan's slice helper](https://github.com/dhan-oss/dhanhq-skills/blob/6b43f98b97209368e27932fa604ab243c5120a99/skills/dhanhq/references/orders.md)
and [Upstox's lot-size validator](https://github.com/upstox/upstox-skills/blob/1ae72b1a59e80ae43c890ffec525de05ee0fa86c/skills/upstox/scripts/validate_order.py)
motivate the examples. No deployed system was evaluated. The suite uses
no credentials, API calls or live orders.
