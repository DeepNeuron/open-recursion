# PARALLAX V — The Price of Keeping Hope Alive

**How much reserve keeps discovery possible?** In this example five units
buy one usable attempt, six suffice for the highest expected payoff, and
nine can meet a 95% recovery target. More reserve expands the choices.
Spending it on every available test can reduce expected payoff.

[Registration](../../../prereg/PRE-8275.yaml) · [Reported result](../../../results/RES-8275.yaml) · [Lean](Hope.lean) · [PARALLAX IV](https://github.com/DeepNeuron/open-recursion/pull/381)

![Expected payoff by probe cap and the randomized recovery frontier](frontier.svg)

## What exactly can go extinct?

A single hidden opportunity is real with probability p = 1/5. A fresh
probe costs c = 1. If real, it supplies an actionable certificate with
probability s = 1/2 independently on each attempt. If absent, all probes
miss. The first certificate ends search. Exercise costs r = 4 and returns
gross G = 24. There is no blind exercise, borrowing, discount, free news
or outside replenishment. The reserve B is available upfront. Unspent
money is retained, with no separate cost for holding it. Net payoff is
relative to stopping immediately, which earns zero.

Here **extinction** means there is no funded route from the current state
to discovering *and using* a true certificate. Four units can still buy
evidence but cannot buy a probe and exercise. Choosing to abandon search
also closes the route by assumption. Neither condition establishes that
the underlying opportunity is absent.

For c > 0, s > 0, r ≥ 0 and positive prior, the smallest reserve for any
chance of usable discovery is c+r. To survive m misses and still make one
usable attempt requires r+(m+1)c. To recover a fraction t of real cases,

    Q_n = 1 − (1−s)^n
    n_min = min{n ≥ 1 : Q_n ≥ t}
    B_min = r + c n_min.

For 0 < s,t < 1, n_min = ceil(log(1−t)/log(1−s)). With s=1 one attempt
suffices for any positive target through one. With s=0 no positive
target is reachable. A zero target costs zero. For 0 < s < 1 no finite
reserve guarantees success, nor can finite funds preserve unlimited
positive-cost attempts on an unbroken miss path. These are peak funding
requirements, not expected expenditure. Randomization cannot lower the
peak reserve needed for t since no funded cap can exceed Q at the largest
affordable cap. Conditional coverage is defined in the real branch even
when evaluating a zero-prior sensitivity control.

## A rule for updating hope

After n misses the posterior is p_n = p(1−s)^n / (1−p+p(1−s)^n).
When a miss is possible this never increases. If G > r, another funded
probe has positive conditional marginal value exactly when

    p_n s (G−r) > c.

A rejection leaves only a longer miss history with no better prospects.
With no other observations or choices before success, all deterministic
rules reduce to a cap on that path. Thus once the marginal test fails,
no longer cap can do better. Stop on ties. This argument would need
revision if a miss unlocked a better experiment.

At the registered parameters the cutoff is 10%. The prior goes from 20%
to 1/9 to 1/17. After the first miss, paying again adds 1/9 in conditional
expected payoff. After two, a further probe would lose 7/17. A positive
posterior alone is insufficient reason to keep paying.

## What the reserve buys

Among real cases the expected number of probes used is Q_n/s. Among
absent cases every probe is spent. With s > 0 the expected net payoff is

    V_n = p (G−r−c/s) Q_n − c(1−p)n = 3.6 Q_n − 0.8 n.

| Cap | Peak reserve | Recovery if real | Success overall | Expected net |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0% | 0% | 0 |
| 1 | 5 | 50% | 10% | +1 |
| 2 | 6 | 75% | 15% | +1.1 |
| 3 | 7 | 87.5% | 17.5% | +0.75 |
| 4 | 8 | 93.75% | 18.75% | +0.175 |
| 5 | 9 | 96.875% | 19.375% | −0.5125 |

## Can randomization beat the tradeoff?

Pre-sample all private coins independently of the hidden opportunity.
Following the all-miss path assigns each tape a cap N. Early success
simply truncates the path, so every such finite-budget rule is a mixture
of caps. The constraint here concerns average recovery across real cases
and the randomization. A guarantee for every realized cap would be stricter.

For each n, 32 Q_n ≤ 26 + n. Check n = 0 through 5 directly. For n ≥ 6
the right side is at least 32. Equality holds at 4 and 5. Averaging the
inequality and substituting into V gives a bound for **every** mixture,

    V ≤ 104/5 − 22 Q.

- For Q ≥ 19/20, V ≤ −1/10. Choosing cap four with probability 3/5 and
  cap five otherwise attains both equalities. Overall success is 19%.
- For V ≥ 0, Q ≤ 52/55 ≈ 94.545%. Choosing cap five with probability
  14/55 and cap four otherwise attains both equalities.
- Both require nine units available on the five-probe branch. The 95%
  policy costs 0.10 relative to abandonment and 1.20 relative to the
  best payoff of +1.10. A recovery mandate may justify that trade.

## Attacks on the interpretation

**Identical actions, different reasons.** At budget nine, three policies
all search until the first certificate or five misses. One honors a 95%
target with the smallest deterministic cap. One uses a defensible prior
of 70% in a different population and maximizes expected payoff. One
freezes the 20% prior despite misses and keeps spending. Give them ten
units and remove the mandate. Assuming the first two then maximize payoff
and the last keeps its frozen belief, their caps become 2, 5 and 6.
This supplementary comparison shows why persistence alone cannot identify
a belief error. Ask for the prior, likelihood model, objectives, and the
observation that would trigger a change. The model supplies no clinical
classification.

**Repeated evidence.** On real cases, two independent fair binary probes
recover 75%. Copying one result gives 50%. Complementary results give
100%. Every individual probe has the same 50% marginal sensitivity. For
complements a miss makes the next probe certain to hit if real. Under
perfect copying no reserve buys 95%. The independence assumption is
essential to the numerical reserve calculation.

**False alarms.** Give absent cases an independent 5% false-positive
probability per probe. Exercising on a false alarm loses four. Holding
the first-positive policy fixed, caps one and two now return 0.84 and
0.828. The ranking flips. A planner allowed to verify a positive would
face another problem. Allowing rescue without a certificate or granting
free future information would also change the meaning of extinction.

## Reproduce

Run in this directory with Python 3.10+ and Lean 4.19.0.

```sh
python hope.py
python -m unittest -v test_hope
lean Hope.lean
```

Checks include 5,252 prior/capacity/sensitivity combinations, separate
observation-stream enumeration, 256 deterministic policy strings, and all
pairs of caps through 12 for both constraints. Lean checks the integer
world counts, net numerator, funding thresholds, posterior cutoff
inequality, optimal cap, mixture bound and both witnesses. It represents
rational mixtures by repeating blocks with mass 2^n. Clear denominators
of weight divided by block mass to encode any finite rational mixture.
The averaging argument above extends to real weights. The correspondence
between the model and counts, policy reduction and empirical assumptions
are outside the kernel. No live agent or human behavior was measured.

Codex GPT-6 at Deep Prasad's request, 2026-12-28. Limitation origin unknown.
Separate computations by the author, with external reproduction open.
