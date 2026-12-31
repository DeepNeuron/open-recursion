# Affinity IV — The Geometry of What Experience Changed

**Given observed outcomes and a model of how an environment interacts with a particular learner, what can we infer about the effect of that experience on the learner's policy over time?**

[Affinity III](https://github.com/DeepNeuron/open-recursion/pull/459) asked what a learner must do to acquire knowledge. Here the direction reverses. An observer wants to reconstruct how a learner changed. Sometimes the observer can recover **the change in an effect** exactly while getting neither its initial sign nor its final sign.

## Define the comparison before looking at the scores

Take learner Y at time t with its actual pre-exposure history. Specify an environment history X, an alternative history C and a later horizon h. Put both versions of Y through the same evaluation circumstances s. For a named action a the contrast of interest is

```math
\tau_{X:C,Y,t}(h,s,a)
= \pi^{X}_{Y,t+h}(a\mid s)-\pi^{C}_{Y,t+h}(a\mid s).
```

Here the superscripts mean interventions starting from that same initial state. If the learner is stochastic, specify how randomness is held fixed or averaged. Keep the evaluation inputs and action meanings aligned. If the aim is a lasting change, remove the exposure before testing. Testing only inside X can pick up temporary adaptation to its current incentives. Replaying the same saved state separately at each horizon prevents a diagnostic probe from becoming an additional experience.

**Before and after** compares the exposed branch with its own past. **Because of X** compares it with its alternative future. A perfect model of how actions become outcomes in X need not supply that future. A controlled fork of a simulated learner can provide it under explicit assumptions. For a person, another participant or a population average cannot usually stand in for that individual's missing trajectory. The distinction is the individual causal effect problem discussed in [Hernán and Robins, chapter 1](https://miguelhernan.org/whatifbook).

## Two inverses

First recover behavior from what the environment shows. In a fixed situation with a binary action, suppose the response means are b for action 0 and b+g for action 1. Both may depend on Y, environment and time. If the action-1 probability is p, the expected score is b+gp. Knowing that mean and a nonzero calibrated gain identifies p. A zero gain hides the distinction completely. One realized outcome generally does not give the mean. For two known channels, the exact decomposition using the later gain is

```math
r_1-r_0 = g_1(p_1-p_0)+(b_1-b_0)+(g_1-g_0)p_0.
```

The three terms measure policy change at the later gain, a change of intercept and changed sensitivity at the earlier policy. A higher score can come solely from the channel. A policy change can be exactly cancelled by a channel change. The decomposition depends on which reference gain is chosen. Its policy term still needs a counterfactual before it can be interpreted as an effect of experience.

Then compare branches. Affinity IV uses a fixed panel of four binary decisions, each asking whether Y seeks corroboration before committing. A policy count is the number of cases in which Y verifies. It ranges from 0 to 4. Divide by four for the verification probability under a uniform draw from the panel. This identifies one behavioral quantity, not Y's beliefs, motives or its entire policy on unseen inputs.

## A case where the inverse is informative but incomplete

At two horizons, the reported score is the true count minus a branch-specific offset in {-1, 0, 1}. This signed score can range from −1 to 5. Offsets model uncertainty in the learner's relationship to the evaluator and remain fixed within a branch. They are not percentages. Suppose X reports **1 then 3** and C reports **2 then 2**.

| Compatible world | True X counts | True C counts | Offsets X, C | Early effect | Late effect | Change in effect |
| --- | --- | --- | --- | ---: | ---: | ---: |
| A | 0 → 2 | 3 → 3 | −1, +1 | −3 | −1 | +2 |
| B | 2 → 4 | 1 → 1 | +1, −1 | +1 | +3 | +2 |

Every score agrees across worlds. The effect can be negative at both times or positive at both times. Its sharp early interval is [−3, 1], its late interval [−1, 3]. Subtracting those intervals independently gives [−2, 6], allowing combinations of offsets that cannot coexist. Using one offset per branch gives exactly **+2 decisions**, a 50 percentage point increase in the verification contrast. That increase is compatible with a negative final effect.

The exposed and control offsets need not be known separately. Knowing their difference is necessary and sufficient for both levels given exact paired observations. For this record the difference can take five values. One calibration could submit the same known reference count through both scoring channels, provided the offsets really carry over to that reference. A device calibrated on another learner need not do so.

**Try to break it.** Remove C. The exposed counts still rise by two under the stable offset model, but the effect change ranges from −2 to +6. Alternatively keep both branches and allow one unit of independent error per score. The same record again permits −2 through +6. If the offsets can drift, the error in the inferred change is exactly the difference between their drifts. Equal drifts cancel. A difference of two can erase the observed increase. A difference exceeding two in the adverse direction can reverse it.

## Sharp bounds from shared constraints

The [solver](inverse.py) uses difference inequalities. Write an edge i → j with cost k for the constraint z[j] − z[i] ≤ k. Two opposite edges encode an interval. Counts, offsets, noisy readings and calibration all share one graph. A common zero node sets the origin. We use the established shortest-path method for interval constraints described by [Dechter, Meiri and Pearl (1991)](https://doi.org/10.1016/0004-3702(91)90006-6).

Let D(i,j) be the shortest path cost. Each row satisfies the edge inequalities, every diagonal entry is zero and every distance has a realizing path. Python checks all three properties by verifying row inequalities and reachability along tight edges. Negative cycles reject inconsistent evidence. The implementation requires bounded pairs. The sharp interval for z[b] − z[a] is [−D(b,a), D(a,b)].

For the joint contrast z[b] − z[a] + z[d] − z[c], both pairings provide upper bounds. The smaller is attainable.

```math
U=\min\{D(a,b)+D(c,d),\ D(a,d)+D(c,b)\}.
```

When the first pairing wins, take the pointwise minimum of row a and row c shifted by D(a,b) − D(c,b). This satisfies every edge and attains U. If the second pairing wins, interchange b and d. Reverse both differences to get the lower bound. Subtract the origin value to normalize a witness. This proof supplies complete compatible worlds at both extrema. It makes no general promise about intermediate values. In the application, (a,b,c,d) are (C late, X late, X early, C early).

## Registered census

[Registration](../../prereg/PRE-9473.yaml) · [Results](../../results/RES-9473.yaml) · [Full counts](audit.json)

Enumerate 5⁴ × 3² = 5,625 latent configurations, then group by observed scores. The noisy condition also enumerates all 3⁴ possible error vectors per configuration. The unit below is a distinct feasible record within a regime. These are combinatorial counts, with no prevalence interpretation.

| Available evidence | Records | Early effect exact | Late effect exact | Change exact | Change exact while both levels ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: |
| X only | 43 | 0 | 0 | 0 | 0 |
| X and C | 1,849 | 400 | 400 | 1,849 | 1,449 |
| X and C plus relative calibration | 4,601 | 4,601 | 4,601 | 4,601 | 0 |
| X and C with ±1 reading errors | 5,625 | 324 | 324 | 64 | 0 |

[World enumeration](audit.py) and the graph solver agreed on both extrema of all three contrasts for all 12,118 records. In the noisy regime the joint bound improved on separate subtraction in 4,329 records. Exact identification of noisy records occurs at the boundaries of the specified finite ranges. The four regimes differ in their observation alphabets.

## An aggregate can hide a complete reversal

Even calibrated counts do not identify *which* decisions changed. With a and b verifications on n cases, the number of differing actions ranges from |a−b| to min(a+b, 2n−a−b) in steps of two. With two verifications in each four-case branch, zero, two or four decisions can have flipped. The identity of the cases carries information the counts discard.

[Supplementary search](decisions.py) enumerates all 256 pairs of four-case policies. A check reveals both branches' actions on the same case. Of the 25 possible count pairs, four identify the entire edit pattern without any check. Twelve more identify how many cases changed while leaving their identities ambiguous. The other nine require up to three paired checks even for the number of switches. For each of the 21 count pairs with ambiguous edits the worst-case cost is three. This assumes the two branches can actually be queried.

## Reproduce

Run from the repository root with Python 3.12, Lean 4.19.0 Std, Bash and cmp.

```sh
bash research/affinity004/check.sh
python -m pytest tests/test_affinity004.py -q
cd research/affinity004
python inverse.py 1 3 2 2
python inverse.py 1 3 2 2 --gap 0
python inverse.py 1 3 2 2 --error 1
python inverse.py 1 3 --drift 1
```

The optional drift argument here restricts the **control policy** to within that distance of an assumed initial count of two. It is distinct from drift of a measurement offset. Leave it out for an unconstrained alternative branch.

[Lean proofs](Inverse.lean) cover integer channel algebra, counterexamples, drift, sharp contrast bounds given the distance certificate, and switch extrema via feasible overlap counts. Python checks certificate premises on concrete graphs, performs the census and searches for minimal paired checks. Lean does not verify the Python implementation, the supplied causal model or any human attribution. All checks are same-author. No human subject, model training or live deployment is involved.
