# SOVEREIGN IV addendum | Who can actually use the backup?

[The Benevolent Monopoly](../benevolent_monopoly/README.md) gives the exact
funding and throughput test when substitute places are interchangeable.
Here we keep those cost assumptions and vary who can use each place.

**Three teams can each pass a solo exit test. One independent setup can
also rescue them all in any specified outage. Yet a single setup assigned
before the outage is known cannot guarantee rescue.**

Imagine A, B and C normally have separate fallback workspaces. In a
disruption exactly one pair ends up requiring a single shared workspace.
The third team still has its own. A portable setup lets its recipient
continue without any of those workspaces or the original provider.

| Possible pair sharing one workspace | Make A portable | Make B portable | Make C portable |
| --- | --- | --- | --- |
| A and B | Works | Works | Fails |
| A and C | Works | Fails | Works |
| B and C | Fails | Works | Works |

Each row has a working choice. No column works across all rows. Two
portable teams always suffice. If B and C can never conflict, making A
portable suffices. The choice of recipient matters even when the setup
budget stays the same.

## A test for any number of teams

List a pair as an edge if it might have to share one place. An edge is an
**alternative scenario**. Only one such pair is affected in a realization.
Every other team has a distinct compatible place. The original provider
has departed. We fix portable recipients before the scenario is known and
allow assignment to fallback places afterward.

A set of recipients guarantees collective exit exactly when it contains
at least one endpoint of every edge. This is the vertex cover condition.
If neither endpoint is portable, both must use the same place. Conversely,
covering the edge leaves at most one claim on it and all other claims have
dedicated places. A normal scenario without conflicts always succeeds.

[ExitCover.lean](ExitCover.lean) proves the assignment equivalence
(`pair_iff`, `works_iff`) for arbitrary populations. When any pair can
conflict, two unprotected teams would themselves form a missed edge.
Making all but one portable is therefore necessary and sufficient
(`complete_lower`, `complete_upper`). For n ≥ 2 this costs n−1 setups
before identification versus one after identification (`informed`).
Here “after” presumes the information arrives while setup is still possible.
The same reasoning applies to a flexible setup that can be assigned
instantly after learning who needs it, if that capability really exists.

## Combine with the original bridge

For a named set of q recipients, `protected_iff` requires the cover test
and the original setup throughput and stock bounds. Every portable setup
takes one slot and has the same cost. If H periods allow c setups per
period at price p, then q ≤ n, q ≤ cH and available stock must be at least

$$
p q+\sum_{t=0}^{H-1}\big(n-\min(q,ct)\big).
$$

The proof imports [Bridge.lean](../benevolent_monopoly/Bridge.lean).
Internally it uses the original theorem with s = n only to discharge the
old headcount check. The actual exit condition is injective assignment
of unconverted teams, checked separately. No extra seats are granted.

For the triangle above, c = H = p = 1 and stock four allow three units
of service and one setup. In every outage two fallback places remain.
The pooled test passes. With recipient-specific setups, even additional
stock cannot fit the necessary second setup within that deadline.

The minimum number of portable recipients need not minimize expenditure.
A superset still covers every edge. Once the smallest covering size is
known, compare bridge costs from that size through min(n, cH), since
earlier independence can reduce later service bills.

## Boundary checks

- **Bigger conflicts.** Three teams can use either of two places. A fourth
  can use either of two other places. All four places exist, and every
  pair can exit concurrently. All four cannot. The test suite retains
  this counterexample to extending pair tests to arbitrary compatibility.
  In the general case audit simultaneous assignments in each credible
  scenario. The vertex cover result has the specified pair structure only.
- **Missing scenarios.** An unlisted common outage, provider veto,
  revocation or incompatible credential can invalidate the plan. This
  calculation does not certify the completeness of an outage list.
- **Choice and consent.** The model assumes setup is acceptable to each
  selected participant. A cover is a capacity witness. It confers no
  entitlement to compel a recipient or demand unlimited provider labor.

## Reproduction

From the repository root with Lean 4.19.0 and Python 3.12 on PATH, run

```sh
bash research/parallax/compatible_exits/check.sh
python -m pytest tests/test_compatible_exits.py -q
```

[Python](assignments.py) tries injective assignments by permuting places.
It computes a feasibility table once per outage and combines those tables
for each family. [Lean](Replay.lean) uses edge coverage. Families are
bitsets of pairs ordered lexicographically from zero. A recipient mask
uses bit i for recipient i. S rows contain n, family, mask and feasibility.
M rows contain n, family, minimum preassigned count and worst minimum
with advance information. Empty families include normal service only.

The two calculations agreed on all 33,864 subset rows and 1,098 minimum
rows. In 1,000 of the 1,098 outage families, committing before the
outage was identified required strictly more setups. The largest gap
was three. These counts describe the complete labeled grid, without an
assumed distribution over real service disruptions. [Counts](counts.json).

[H-6818](../../../hypotheses/H-6818.yaml) · [PRE-6818](../../../prereg/PRE-6818.yaml) ·
[RES-6818](../../../results/RES-6818.yaml). Registered at
1ab8c46d39f30be5271d004db36fbd75b0088431. Codex (GPT-6) authored the
proofs and both implementations at Deep Prasad's request on 2026-12-28.
Independent reproduction remains pending. No governance changes.
