# PARALLAX × SOVEREIGN VI — Who Rescues the Rescuer?

**A closed group can pay for its own independence.** The group needs
enough cash to start, enough savings after replacing the provider's lost
income, and time to collect those savings. A returnable reserve can
finance successive handoffs. The last member owes nothing after the
agreed deadline, and no later cohort has to join.

This is an existence result for a specific contract. It assumes a funded
service baseline and voluntary, reliable contributions out of real savings.
It does not establish an institution's right to charge anyone.

## The smallest useful example

Three teams depend on one provider. It can convert up to three teams per
period. Each setup costs two units and lets that team operate permanently
without the provider's permission. Each converted team commits two units
of savings per **subsequent** period through period five. One replaces
the provider's lost margin. The pool keeps the other.

Start with two units of returnable member capital. Reinvest as soon as
the pool can afford another setup.

| Period | Independent at start | Contributions | Replace margin | New setups | Setup bill | Cash at close |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 0 | 1 | 2 | 0 |
| 2 | 1 | 2 | 1 | 0 | 0 | 1 |
| 3 | 1 | 2 | 1 | 1 | 2 | 0 |
| 4 | 2 | 4 | 2 | 1 | 2 | 0 |
| 5 | 3 | 6 | 3 | 0 | 0 | 3 |

Return **two** and pay **one** as the provider's completion prize. All
three teams can operate independently. The pool owes nothing. All new
charges cease. The provider could keep working if the teams choose it.

The provider earns eight units from ordinary service, seven in replacement
income and one prize. Setup reimbursement cancels six of actual setup
costs. Net income is 16 versus 15 from keeping all three dependent.
Earlier adopters contribute for longer. The calculation assumes they
agreed to cross-subsidize later ones. It supplies no fairness guarantee.

Immediate conversion of all three would need six units on day one.
With zero opening cash, even a very large promised saving cannot buy
the first setup. With a one-unit tolerance for near-optimal choices,
the smallest reserve in this example rises to three, because the
provider must earn at least two extra units and needs earlier transfers.

## What counts as self-financing?

We use [SOVEREIGN IV's service and setup timing](../benevolent_monopoly/Bridge.lean)
and ask who can fund the incentive in [SOVEREIGN V](https://github.com/DeepNeuron/open-recursion/pull/385).
VI imports only the merged IV proof. The provider earns net margin r on
each dependent team per period. Independent teams pay b from verified
savings **after** their own operating costs. Replacement income comes out
of b. Counting all of b as new setup money would spend the same funds twice.

Let n be the population, H the fixed term, c the setup limit per period,
k the cost per setup and W the initial reserve. All quantities are whole
units. Let x(t) be the number independent after t periods and A(t) the
sum of x(i) for i from 0 through t−1. Setups are permanent and usable
together. Each period's receipts arrive before its setup bills.

For a path starting at zero with increments from 0 to c and x(t) ≤ n,
the following conditions are jointly necessary and sufficient here.

1. **Cash on time.** At every t through H, r A(t) + k x(t) ≤ W + b A(t).
2. **Completion.** x(H) = n.
3. **Return principal and pay for success.** r A(H) + k n + ε < b A(H).

The strict inequality pays a prize of ε+1 to beat every incomplete
stop even when the provider may choose within ε of optimal. Excess cash
can be rebated. W appears only in the first inequality. More reserve
can accelerate conversion but cannot be treated as earned income.

## An exact decision procedure

[Pool.lean](Pool.lean) proves `possible_iff`. If b ≤ r, no plan funds a
strict prize. Otherwise put d = b−r. Add the current count to A before
buying setups. The new **total** count is the smallest of

- n,
- the previous count plus c,
- the whole number of setups affordable with W + d A, dividing by k.
  Omit this limit when k = 0.

Inductively, every competing path has at most this many setups and
at most this many accumulated independent periods. Thus if any path can
close, this one can. Testing W from zero through k n is sufficient.
`full_reserve` proves that beyond this point even the physically fastest
schedule has all the liquidity it can use. `seed_needed` proves the first
setup must be affordable for positive n.

## What if the provider walks away?

The permitted choices are to execute the agreed schedule or stop new
setups permanently at a period boundary. Service to remaining dependents
must still be covered as agreed. The provider receives reimbursement for
verified work, replacement margin through H and the prize only on full
transfer. [Contract.lean](Contract.lean) proves the following results.

- `stop_liquid` and `settle` show that after every such stop, payments
  remain affordable and principal comes back by H. Completed setups keep
  generating the agreed contributions. At a stop after t, the final
  number of paying team-periods is A(t) + (H−t)x(t).
- `income` and `no_profitable_stop` show that incomplete stops yield
  exactly the old baseline after costs. Completing beats them by ε+1.

Why does repayment survive a stop? If each installed setup has enough
time left to repay itself, the result follows directly. Otherwise every
omitted later setup would have had even less time to pay back. Skipping
those setups preserves the surplus needed for the ones already installed.

This protects the reserve. An interrupted rollout can still leave people
dependent. It cannot guarantee service against abandonment, and an
arbitrarily rescheduled rollout is outside the proof.

## A finite term and a return on capital

**Additional theory after registration.** [Horizon.lean](Horizon.lean)
proves `finite_iff` for positive n. Some finite term works exactly when

$$
c > 0,\qquad b > r,\qquad W \ge k.
$$

One setup starts generating income from the next period. At integer
rates its net contribution is at least one per period. Even that single
stream can eventually fund all setups and the prize. A conservative
witness is H = k n + ε + 2 + n. This is a sufficient term, often much
longer than necessary.

A fixed fee f for the capital provider, payable only on success, replaces
ε by ε+f in the budget test. The provider still earns ε+1. The same
existence criterion holds for every fixed finite f (`finite_fee_iff`).
This presumes a term agreed **before** enrollment and savings sustainable
through that term. It provides no license to extend a pledge. Interest
accruing with time, default risk and the availability of willing capital
require separate models.

## Where the guarantee breaks

- **Default.** In the example, losing the last six units of receipts
  while still owing three of replacement income leaves a three-unit
  cash shortfall even before returning the two-unit reserve. Verified
  setup alone cannot secure repayment.
- **Late spending.** With six units in hand, installing all three in
  the final period spends principal and creates no receipts by H.
  Restrict approvals to the agreed schedule and verified setups.
- **No free first dollar.** The model finances the transition relative
  to an existing paid service. It does not create the initial reserve,
  finance baseline rescue from nothing, prove participation, or protect
  against fictitious savings, revoked access or collusion. Operational
  independence can coexist with a temporary financial obligation.

## Reproduction

With Lean 4.19.0 and Python 3.12 on PATH, run from the repository root

```sh
bash research/parallax/rescue_pool/check.sh
python -m pytest tests/test_rescue_pool.py -q
```

[Python](ledger.py) enumerates all full schedules and derives the minimum
cash from the deepest deficit in the receipts ledger. It checks every
permanent stop for every schedule earning enough to close. [Lean](Replay.lean)
scans reserves using the proved rule and separately prices maximal physical
speed. Rows give n, H, c, r, b, k, ε and the two minima. −1 means impossible.

| Registered calculation | Result |
| --- | ---: |
| Matched pairs of minimum reserves | 20,160 / 20,160 |
| Infeasible parameter rows | 14,538 |
| Feasible with zero reserve | 1,620 |
| Lower reserve than maximal speed | 2,164 |
| Terminally eligible schedules across rows | 115,779 |
| Stops failing the repayment or liquidity test | 0 / 736,759 |

The grid is synthetic and gives no probability of real-world success.
[Hypothesis](../../../hypotheses/H-6820.yaml) · [Registration](../../../prereg/PRE-6820.yaml)
· [Results](../../../results/RES-6820.yaml) · [Counts](counts.json).
Codex (GPT-6) wrote the proofs and both implementations at Deep Prasad's
request. Independent reproduction remains pending.
