# PARALLAX × SOVEREIGN IV | The Benevolent Monopoly

**Can a rescue succeed while leaving the rescuer free to leave and the
recipients free to refuse further ties?** Yes under capacity, timing and
funding conditions. A guarantee against immediate withdrawal is stronger.
If only one provider can help today and that provider may disappear now,
a future transfer cannot cover today's shortfall.

This is a finite scheduling model. It tests continuity under withdrawal.
It makes no finding about an actor's intentions or duties, and no finding
that a real provider or recipient is independent.

## Same service, same spend, different freedom to leave

Three teams need continuous service. The provider can set up one team per
period to run independently, at a one-time cost of one unit. Serving each
team still reliant on the provider costs one unit per period. Setup finishes
**after** that period's service. The provider leaves after period three.
There are no substitute providers.

| Plan | Period 1 | Period 2 | Period 3 | Total | Teams covered after withdrawal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repeat service | 3 | 3 | 3 | 9 | 0 of 3 |
| Service plus setup | 3 + 1 | 2 + 1 | 1 + 1 | 9 | 3 of 3 |

Both plans keep all teams operating throughout the bridge. The second
needs four units in the first period. A per-period cap of three or funds
that arrive too late would invalidate this comparison. The model assumes
the full stock is committed and usable upfront. If setup requires renewal
permission from the original provider, it fails the independence test.

## What counts as an exit?

A portable seat is independently usable service for one recipient,
including any resources, permissions and maintenance needed for the
post-handoff hazard being tested. One real example to investigate is a
hosted service whose customer can run a working replacement in a separate
account. A downloadable file alone proves little. Test a complete cutover
with the old provider absent, all affected recipients present and the
required access, staff and infrastructure available.

We take inspiration from [the project's constitutional lineage](../../../docs/CONSTITUTIONAL_LINEAGE.md),
[SOVEREIGN](../../../calibration/sovereign/README.md) and the
[preceding timing study](../institutional_capture/README.md). These are
modeling choices motivated by the Rescuer and Last Provider problem.

- **History and capacity.** Record earlier assistance, but fund the plan
  from resources currently committed after protecting other obligations.
  A history of discretionary interventions supplies no units by itself.
- **Mutual exit.** The provider can cease service at handoff. Recipients
  can continue without its discretionary assent. They may also choose to
  continue cooperation. The model gives neither party authority over the other.
- **Concurrent demand.** Count only substitute capacity that actually
  remains available under the declared outage. Assess shared control,
  timing and simultaneous use. A single seat cannot serve two teams at once.
- **Temporary reliance.** Service must be delivered throughout the bridge.
  An unenforceable promise to stay does not establish that assumption.
  No conclusion here licenses abandonment, creates a perpetual obligation
  or settles a conflict over scarce resources.

## Exact handoff test

Let n be the number of recipients, H the number of periods before exit,
c the maximum setups completed per period and p the cost per setup.
Let s be independently funded, interchangeable substitute seats that
become available at handoff, and B the unencumbered stock. All parameters
are nonnegative integers. Setups persist. There is no borrowing, decay,
rationing, hidden use fee or feedback from realized exits.

For exactly q portable seats, a feasible plan exists **if and only if**

$$
q \le n,\qquad q \le cH,\qquad n \le q+s,\qquad
B \ge C(q)=p q+\sum_{t=0}^{H-1}\big(n-\min(q,ct)\big).
$$

[Bridge.lean](Bridge.lean) proves this in `feasible_iff`. At time t
a legal plan has finished at most min(q, ct) setups. It must cover the
remaining service demand. The schedule that finishes setups as early
as possible attains every one of these bounds simultaneously. Actual
incremental setup bills sum to p q, and nonnegative charges make the
total bill sufficient to check every prefix given an upfront stock.
With H = 0, only capacity already available can help.

### Why more independence can cost less

For n = 3, H = 5, c = p = 1 and s = 2, just one portable seat
satisfies the final headcount. Compare the feasible targets.

| Portable seats | Service | Setup | Minimum total stock |
| ---: | ---: | ---: | ---: |
| 1 | 11 | 1 | 12 |
| 2 | 8 | 2 | 10 |
| 3 | 6 | 3 | 9 |

The next seat saves exactly one service unit for each period whose start
is after that seat has become usable. Going from q to q+1 saves one for
each t in 0 through H−1 with ct > q. Subtract those savings from p to
get the marginal cost. Savings decrease weakly with q. Start at the
required minimum max(0, n−s). If it exceeds min(n, cH), no plan works.
Otherwise build extra seats while they strictly save stock and capacity
allows. Stop at a tie to select the smallest minimizing count.
[Marginal.lean](Marginal.lean) proves the cost difference, diminishing
savings and sufficiency of the neighboring cost comparisons for global
optimality. The executable selection and tie break are checked against
brute force on the grid. With p = 5 in this example the best target is
one seat. There is no universal savings claim.

## Attempts to break the guarantee

| Challenge | What survives the test |
| --- | --- |
| Every person can demonstrate a cutover on their own | One shared fallback passes each solo test and fails two concurrent requests. |
| Two named providers remain | If one controller can disable both, that outage leaves zero capacity. |
| The former provider can revoke all setups | The revocable setups contribute zero independent seats in that scenario. |
| Departure after two periods in the opening example | Only two of three setups can be ready even with unlimited stock. |
| Ten units on hand, two already committed elsewhere | Eight spendable units cannot pay the nine-unit bridge. |
| Every previous request was fulfilled | The same service history is consistent with both adequate and absent future fallback. |

[Exit.lean](Exit.lean) reduces a collection of post-handoff outages to
the least surviving capacity when a worst scenario is attained and
seats are fungible. The setup plan is fixed before the outage. If different
teams need incompatible substitutes, a headcount can overstate coverage.
This model does not solve that assignment problem. To rule out a new
monopoly, include loss of each relevant controller after the original
one leaves. An unmodeled common dependency can defeat the certificate.

### Additional stress tests after registration

**Withdrawal at any date.** Fix the intended uninterrupted plan and
let s(t) be substitute capacity available immediately if the bridge
ends at t. [Dependence.lean](Dependence.lean) proves `any_date_iff`.
In addition to the planned handoff test, every t from 0 through H must
satisfy n ≤ min(q, ct) + s(t). The same earliest schedule works for all
these dates. At t = 0 a shortage makes this stronger guarantee impossible.
The provider's continued support until the planned date remains an
assumption of the weaker result.

**Created or inherited dependency?** Compare against the same future
hazard with the original provider absent. If an alternative would have
covered everyone, but after the intervention the remaining substitutes
plus portable capacity cannot, the intervention has introduced a veto
under this counterfactual. If no such alternative existed, the same
observed shortage can be inherited. `replacement` proves how much lost
coverage must be replaced when the baseline was adequate. The baseline
must be justified externally. Observing a shortage cannot establish its
cause. Partial worsening of an already inadequate baseline requires a
finer measure. These tests concern continued service, not freedom from
persuasion, economic pressure or every other form of dependency.

## Reproduce

With Lean 4.19.0 and Python 3.12 on PATH, run from the repository root

```sh
bash research/parallax/benevolent_monopoly/check.sh
python -m pytest tests/test_benevolent_monopoly.py -q
```

[Python](ledger.py) enumerates all setup batches, bills service and
setup separately and minimizes the resulting ledger. [Lean](Replay.lean)
uses the prefix bound and marginal savings rule. The script compares
every row byte for byte. Rows have n, H, c, p and s after their tag.
T rows then give q and minimum stock. G rows give minimum stock and the
smallest optimal q. A dash means infeasible.

| Registered comparison | Count | Feasible |
| --- | ---: | ---: |
| Exact targets | 20,160 | 6,270 |
| Instances optimized across targets | 4,032 | 2,574 |

All 24,192 rows agreed. Extra setups strictly saved stock in 452 feasible
instances. These are counts on the registered synthetic grid, with no
population interpretation. [Counts](counts.json) · [Hypothesis](../../../hypotheses/H-6816.yaml) ·
[Registration](../../../prereg/PRE-6816.yaml) · [Report](../../../results/RES-6816.yaml) ·
[Preliminary test correction](../../../results/RES-6817.yaml).

Registration commit c614f36380c40cc102479fa12040df28abec7710.
Codex (GPT-6) authored both implementations and proofs at Deep Prasad's
request, 2026-12-28. Independent reproduction is pending. No governance
rule, protected commitment or operational permission is changed.
