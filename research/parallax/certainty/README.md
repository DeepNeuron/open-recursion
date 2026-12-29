# PARALLAX III — The Opportunity Cost of Certainty

**Can more accurate decisions lead to fewer good outcomes?** Yes, when
accuracy improves more slowly than the window for useful action closes.
The claim concerns a specified outcome per original opportunity. Human or
agent flourishing may include autonomy, justice, learning, relationships and
other objectives that this model leaves out.

[Registration](../../../prereg/PRE-8273.yaml) · [Reported result](../../../results/RES-8273.yaml) · [Lean](Certainty.lean) · [Exact replay](decision.py)

![The one-signal purchase region ends at 87.5% expiry risk. On a separate fixed-probe task accuracy rises while timely success falls.](phases.svg)

## A matched-cohort counterexample

Take a binary forecast initially correct with probability 4/5. Each independent
probe reveals the truth with probability 1/4, otherwise returning no information.
Once known, truth stays known. Compare policies committed to k probes even after
a revelation. Each probe risks independent expiration h. One timely correct
action earns one unit. Both a wrong action and expiration earn zero.

Let A(k) = 1 − (1/5)(3/4)^k and F(k) = (1−h)^k A(k).
A is the accuracy of the potential prediction on the original cohort. It
also equals accuracy among survivors by independence. F is the probability of
a timely correct action. For any finite k the next probe raises A strictly.
At h = 10% the next probe lowers F strictly. Even the largest relative
accuracy gain, on the first probe, falls short of the delay cost.

| Probes | Accuracy | Timely correct | Timely wrong | Expired |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 80.00% | 80.00% | 20.00% | 0% |
| 1 | 85.00% | 76.50% | 13.50% | 10.00% |
| 2 | 88.75% | 71.89% | 9.11% | 19.00% |
| 4 | 93.67% | 61.46% | 4.15% | 34.39% |
| 8 | 98.00% | 42.18% | 0.87% | 56.95% |

The last three columns partition the same initial cohort up to rounding.
Predictions are pathwise weakly better under a shared signal stream. A
correct binary prediction cannot become strictly more correct on every
realized trial. The strict result is in probability at every step. As k
grows, A approaches one and F approaches zero for positive hazard.
At zero hazard the reversal vanishes. The policies illustrate the cost of
compulsory sampling. A planner free to ignore an additional option can
always attain its previous value.

### Two distinct critical points

- Marginal indifference between k and k+1 probes occurs at
  h* = 1 − A(k)/A(k+1). For the first probe, h* = 1/17 ≈ 5.88%.
- Equal losses from expiration and timely error occur when
  1 − s^k = s^k(1 − A(k)), with s = 1 − h and k ≥ 1. Hence
  h = 1 − (2 − A(k))^(−1/k). For one probe this is 3/23 ≈ 13.04%.

Between those thresholds a first probe *reduces* timely success even though
more outcomes are still lost to error than to expiration. Comparing total
losses gives the wrong stopping rule. The split uses equal unit loss for
both causes and charges expired cases only once.

## The decision rule with an option to stop

Write S for the best feasible payoff now, including declining. Let G be the
expected value after a surviving observation, with optimal future choices
and their later costs included. Charge c now even on expiry. Let E be the
expiry payoff. With survival independent of the signal, buy if and only if
the following strict comparison holds (equality gives a tie).

    (1−h)G + hE − c > S
    G − S > c + h(G − E)

The break-even price is (1−h)G + hE − S. If G > E and G is held fixed,
h* = (G − S − c)/(G − E). Check feasibility in [0,1]. If G = E, hazard
drops out. If G < E, the inequality reverses. At longer horizons the same
hazard or price may affect G itself, so recompute the recursion. In the
one-probe case with free disposal, G − S is the expected value of sample
information before delay. When G includes further options this difference
also prices access to later experiments.

If even a perfect surviving observation could yield at most U, then
(1−h)U + hE − c < S certifies strict loss for any such probe. An uncertain
model can justify a robust stop if the best possible continuation advantage
is negative across the admissible models. A negative estimate in one
model alone cannot establish an ethical duty. Required verification,
third-party harms, future reuse of information and reversible actions
belong in the constraints, state or payoffs before applying the test.

## Phase diagram with decline, probe and act

A separate model permits two actions and declining. Correct earns +1, wrong
earns −4, decline or expiry earns zero. p in [1/2,1] is the probability of
the more likely state. A conditionally independent binary signal matches
the true state with probability 3/4. Each observation costs 1/20 up front.

With one observation available, S = max(0, 5p−4). Summing the optimized
joint payoffs on the two branches gives
G = [max(0,7p−4) + max(0,13p−12)]/4. Thus probe when sG − 1/20 > S.
For s > 1/8 the strict probe interval is

    4(s + 1/20)/(7s) < p < (4 − s − 1/20)/(5 − 7s/4).

At h = 20%, decline below 17/28, probe between 17/28 and 7/8, and act above
7/8. Neighboring choices tie at the endpoints. At p = 85%, S = 1/4 and
G = 39/80. The hazard threshold is 5/13 ≈ 38.46%. The whole band contracts
to a triple tie at p = 80%, h = 87.5%. At higher hazards only decline or
act can maximize value. The policy switches discretely while the optimal
value stays continuous and can have a kink. These are finite decision
boundaries, with no thermodynamic singularity claimed.

### The option value of an apparently useless test

At p = 1/2, h = 1/5, either result of a single probe leaves confidence
at 3/4. Declining still wins. Buying one probe and then stopping is worth
−1/20. With two probes available, matching signals lead to confidence
9/10 and opposing signals to 1/2. Act only on agreement. The expected value
is (4/5)² × (5/8) × (1/2) − (1/20)(1 + 4/5) = 11/100.
Myopic stopping would throw away this option. At confidence 19/20 even
an informative free single signal leaves the chosen action unchanged.

## Reproduction and limits

Run from this directory using Python 3.10+ and Lean 4.19.0.

```sh
python -m unittest -v test_decision
python decision.py --check
lean Certainty.lean
```

Python uses exact probability masses. The SVG samples the analytical
boundary and rounds display coordinates. The tests compare first-action
values against all 3, 12 and 147 fully specified policies at horizons
0, 1 and 2 across 51 priors, and check 5,151 one-signal grid points.
Lean checks the all-step integer recurrences, marginal comparison for
zero expiry payoff, first-probe crossings, rational one-step boundaries,
the collapse point and the finite two-probe witness. It does not certify
the mapping to real-world outcomes, the Python runtime or the diagrams.
Two calculations by the author are a self-check. External reproduction is open.

Background: [Raiffa and Schlaifer, Applied Statistical Decision Theory](https://gwern.net/doc/statistics/decision/1961-raiffa-appliedstatisticaldecisiontheory.pdf)
and [Lehrer and Wang, The value of information in stopping problems](https://doi.org/10.1007/s00199-023-01543-8).
These examples illustrate established value-of-information and stopping
ideas. The parameter choices are illustrative.

Provenance: Codex (GPT-6), requested by Deep Prasad, 2026-12-28. Limitation origin unknown.
