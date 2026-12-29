# PARALLAX × SOVEREIGN V — The Price of Freedom

**Can a provider profit from making itself unnecessary while it earns
income from dependence?** Yes, if somebody can commit enough reward
and verify a real handoff. The price changes with how long recipients
must wait. Some promises are impossible to enforce at any price.

## Three teams and a five-period contract

A provider collects one unit of margin per team still dependent at the
start of each period. After serving everyone, it can set up one team to
operate independently at a private cost of one. Setup is permanent.
An outside sponsor pays once at the end.

| Provider plan | Independent after each period | Service margin | Setup cost | Net before bonus |
| --- | --- | ---: | ---: | ---: |
| Keep serving | 0, 0, 0, 0, 0 | 15 | 0 | 15 |
| Finish as late as possible | 0, 0, 1, 2, 3 | 12 | 3 | 9 |
| Transfer as soon as possible | 1, 2, 3, 3, 3 | 6 | 3 | 3 |

A **7** unit completion prize makes late transfer worth 16. A prize of
6 leaves a tie with continued service through the deadline. We count that
tie as a failure of the guarantee.

An **early** handoff saves six more recipient-periods of dependence.
A **13** unit prize for verified prompt transfer makes it worth 16.
Paying 13 for a final count of three instead makes late transfer worth
22. Any increase based on that count goes to both plans equally.

## What evidence can buy

Take any nonempty finite menu of legal plans. Each plan x has private
loss L(x) relative to a common baseline, observed evidence s(x), and an
independently specified success condition. An enforceable contract pays
0 through B whole units based only on s. The provider may choose **any**
plan within ε units of maximum net payoff, including ties.

[Price.lean](Price.lean) proves that a contract guaranteeing success
exists exactly when some successful x meets both tests for every failure y.

1. The available prize can close the gap, L(x) + ε < L(y) + B.
2. Whenever s(x) = s(y), the successful plan already wins, L(x) + ε < L(y).

For necessity, take a maximizing plan. A bonus advantage can never exceed
B, and vanishes with identical evidence. For sufficiency, pay B only on
the witness's label. These are `near_best` and `evidence_iff`. The latter
also applies to infinite menus using its explicit winning witness.
The near-best interpretation requires an attained maximum.

**Attack the certificate.** Suppose doing nothing costs 0, a genuine
handoff costs 3, and a revocable imitation costs 1. If the last two earn
the same certificate, any prize preserves the imitation's two-unit
advantage. A working cutover test that distinguishes them permits a
prize of 4 at ε = 0. Conversely, a strictly more costly mimic can be
harmless. Perfect identification of every plan is unnecessary.

## Exact bridge prices

We reuse [SOVEREIGN IV](../benevolent_monopoly/Bridge.lean). For n > 0,
let x(t) count independently operable teams after t completed periods,
starting at zero. Each period adds between zero and c. The deadline is H.
Service during the bridge is assured. Every legal path is assumed
affordable. The provider earns r per dependent period and bears private
setup cost k. In whole units, its loss relative to keeping everyone
dependent is

$$
L(x)=k x(H)+r\sum_{t=0}^{H-1}x(t).
$$

Full transfer requires n ≤ cH. Under that condition every completed path
lies between the following two paths, both achievable.

$$
D(t)=\max(0,n-c(H-t)),\qquad E(t)=\min(n,ct).
$$

| Goal | Evidence available | Least bonus cap |
| --- | --- | --- |
| Complete by H | Final count | L(D) + ε + 1 |
| Earliest transfer at every step | Final count and total independent recipient-periods | L(E) + ε + 1 |
| Earliest transfer at every step | Final count only | Same if D = E throughout, impossible otherwise |

Every completed path has at most the private loss of the earliest
one because the provider earns nonnegative dependency rents. Even at
zero rent, ambiguous timing creates ties. The final count plus the sum
works because E bounds every legal path from above. Equality of the
sum leaves no room for an earlier shortfall. See `deadline_iff`,
`fast_iff` and `terminal_iff`.

## How little observation suffices?

**Additional corollary after registration.** [Checkpoints.lean](Checkpoints.lean)
proves that two fixed aggregate counts suffice. Choose u with
cu ≤ n ≤ c(u+1) and u+1 ≤ H. Verify x(u) = cu and x(u+1) = n.
The first count forces every earlier slot to have been filled. Permanence
forces every later count to stay at n. The minimum prize is unchanged.

One fixed count can fail, even at the best observation time. With n = 3,
H = 3 and c = 2, the prompt path is (0,2,3,3). Two other legal paths
are (0,1,3,3) and (0,2,2,3). At every time at least one rival has the
same count and weakly higher private earnings. This lower bound concerns
fixed snapshots. It says nothing about a single trusted statement
summarizing multiple observations.

## Scope of the guarantee

- Independence means teams can operate together after removal of the
  provider. A certificate that still requires its approval fails this
  definition. The model assumes accurate evidence and voluntary uptake.
  It does not derive either from billing records.
- The prize is **additional incentive money**. The original bridge still
  needs resources and throughput. A real sponsor must cover service,
  setup and the promised reward without double-counting reimbursements.
- This is one provider choosing a schedule under commitment. It assumes
  no discounting, no new entrants, no relapse and no unmodeled resale,
  collusion or power benefits. An unbounded private gain defeats any
  fixed finite cap. The institution can continue by mutual choice.
- A safe measurement should verify usable capacity while respecting
  consent and privacy. Counts alone cannot establish that a capability
  exists in the first place. No claim about actual organizations follows.

## Reproduce

Use Lean 4.19.0 and Python 3.12 from the repository root.

```sh
bash research/parallax/price_of_freedom/check.sh
python -m pytest tests/test_price_of_freedom.py -q
```

[Python](incentives.py) enumerates every payment vector for the three-action
menus. It separately lists legal schedules, calculates actual service
revenue and setup expenses, and searches integer prizes on the target
label. For each bridge goal all successful paths share that label.
Increasing its payment and reducing every other payment to zero is most
favorable. Searching through the earnings spread plus ε + 1 exhausts
every possible change in the guarantee.

[Lean replay](Replay.lean) evaluates the witness and price formulas.
Menu rows give the base-three loss and label indices, success mask, cap,
tolerance and result. Bridge rows give n, H, c, r, k, ε and the three
prices in table order. −1 denotes impossibility. All 64,080 rows matched.

| Registered grid | Count |
| --- | ---: |
| Implementable menus | 30,618 / 58,320 |
| Physically infeasible bridges | 2,928 / 5,760 |
| Feasible bridges where final count cannot enforce promptness | 2,304 / 2,832 |
| Feasible bridges with a strictly higher prompt prize | 1,728 / 2,832 |

These are counts on the specified grid, with no implied real-world
probabilities. The 576 cases separating timing ambiguity from a strict
price difference have zero rent.

[Hypothesis](../../../hypotheses/H-6819.yaml) · [Registration](../../../prereg/PRE-6819.yaml) · [Results](../../../results/RES-6819.yaml)
· [Counts](counts.json). Codex (GPT-6) wrote the proofs and both
calculations at Deep Prasad's request. Independent reproduction is pending.
