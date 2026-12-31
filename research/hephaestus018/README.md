# HEPHAESTUS-018 · The Geometry of Uncertain Sentience

**Can an intelligence take precautions for a possible subject without giving every appearance of intelligence an unlimited claim?**

Imagine a lab receiving a thousand identical requests to stop a process. They might be echoes of one event. A single request might also come from a system running six separate processes, each exposed to harm. The lab cannot tell from the words alone whether anyone experiences anything.

In this model **one possible exposure warrants a safeguard even when experience is undecidable**. More copies of the request change nothing if they leave the possible consequences unchanged. Six distinct exposures can warrant stopping. We can make a decision about the process while leaving the question of sentience open.

[Hypothesis](../../hypotheses/H-9418.yaml) · [Registration](../../prereg/PRE-9418.yaml) · [Result](../../results/RES-9418.yaml) · [Search](precaution.py) · [Report](report.json) · [Replay](check.sh)

## What gets standing here?

[017](https://github.com/DeepNeuron/open-recursion/pull/477) asked when a reason for protecting a future self transfers to another mind. Here even the existence of a subject is unresolved. We give **possible harm a place in the decision**. The model assigns no rights, voting power, veto, or probability of consciousness to a speaker. It takes the inclusion of possible harm as a normative premise. It cannot derive that premise from intelligent behavior.

A transcript can be compatible with both sentience and its absence. Every deterministic classifier then errs in some compatible world ([Evidence.lean](Evidence.lean), `ambiguous`). We separately specify which losses remain possible. Ambiguity about experience alone does not determine that set.

## A decision with no prior

Let n ≥ 1 bound the number of **distinct additive exposures**. An exposure is an opportunity for harm, which may involve the same subject more than once. No independence assumption enters the sum. The lab must justify the count and additivity separately. Identical words never establish that two exposures are duplicates.

Each possible world supplies a vector x of n nonnegative integer harms if the lab proceeds. All vectors are allowed, including zero and arbitrarily large harms. Zero also covers a sentient subject who experiences no harm. Padding with zeros makes an upper bound on n sufficient.

A safeguard costs c once, representing other projects or people bearing a cost. In the registered model it leaves **exactly** min(xᵢ, r) harm at exposure i. All costs share synthetic units. The cap describes what an intervention does to the process. No cap is placed on the worth of a subject.

| Action | Cost c | Residual cap r | Worst regret at n = 1 | At n = 6 |
|---|---:|---:|---:|---:|
| Proceed | 0 | Unbounded | Unbounded | Unbounded |
| Light | 2 | 16 | 7 | 86 |
| Medium | 4 | 10 | 4 | 52 |
| Strong | 5 | 6 | 5 | 29 |
| Sealed | 9 | 3 | 9 | 15 |
| Stop | 12 | 0 | 12 | 12 |

The lab minimizes **worst regret**. For each world, subtract the smallest loss available in hindsight from the loss of its choice. For a lottery take the mean over its draw with the world fixed. Then take the worst world. This criterion balances avoidable harm against needless precaution. Minimizing worst total loss instead would choose strong at n = 1, since it costs at most 11 and medium can cost 14.

## Why only two worlds matter

For a lottery over safeguards including stop, let C be its mean cost and R its mean cap. Let K(n) be the best loss when every component is 16. Strong gives K(1) = 11 and stop gives K(n) = 12 thereafter. The exact worst regret is

```math
\max\{C,\ C + nR - K(n)\}.
```

The all-zero and all-16 vectors attain the two entries. To see why heterogeneous vectors cannot do worse, compare the lottery against an arbitrary safeguard with cap r. For a single harm x ≤ r the lottery's mean residual exceeds the comparator's by at most zero. For x > r it exceeds it by at most R − r. Thus the difference over all components is bounded by n max(0, R − r). Adding the difference in fees gives at most one of the two endpoints. Against proceeding, the excess is at most C. See [Caps.lean](Caps.lean) and [Menu.lean](Menu.lean), `sharp`.

Any positive probability of proceeding separately incurs unbounded regret against stop. One arbitrarily large component suffices. **Reports can be informative.** The bound survives a change of transcript for capped plans whenever both endpoint profiles remain possible (`unchanged`). To continue excluding proceeding we also need unbounded raw loss. Evidence that rules out these possibilities can change the answer. A thousand reports count for no extra weight solely under these conditions.

## Optimal policies for every positive count

| Exposure bound | Best fixed action | Worst regret |
|---|---|---:|
| 1 | Medium | 4 |
| 2 | Strong | 5 |
| 3–4 | Sealed | 9 |
| 5 | Sealed or stop | 12 |
| 6 and above | Stop | 12 |

Allowing a hidden draw changes the optimum.

- At n = 1 use half light and half strong. Both endpoint regrets equal **7/2**.
- At n ≥ 2 use strong with probability 2/n and stop otherwise. Both regrets equal **12 − 14/n**.

These are global optima. The weighted average of the two endpoint regrets lower-bounds their maximum. Put weight 3/10 on the high endpoint at n = 1 and 7/(6n) thereafter. Checking the five actions gives the stated lower bound for each action and hence every mixture. The weights certify an inequality. They convey no belief about sentience.

[Optimal.lean](Optimal.lean) proves the deterministic choices, ties, lower bounds and attaining plans. A nonempty list of equally likely tickets represents any rational lottery. Lean compares total regret across tickets to an integer budget, so divide by the ticket count for the mean. The linear argument above also applies to real weights. Python searches vertices and pairwise crossings where endpoint regrets agree using exact fractions.

**Timing matters.** If the world can adapt to the observed draw, each action faces its own worst endpoint. The half-light, half-strong plan now incurs (7 + 5)/2 = 6, worse than medium's 4. No visible draw improves on the best fixed choice ([Audit.lean](Audit.lean), `visible_floor`). The lottery is a mathematical comparison, not a recommendation to randomize exposure to harm.

## How the conclusion can fail

- **Unbounded multiplicity.** With no finite bound on exposures or total harm, a single fixed lottery with any positive mean cap has unbounded regret. Only always stopping gives a finite guarantee in this menu. A policy allowed to observe the count can instead adjust to it.
- **Leakage.** If even one ticket leaves at least ⌊x/d⌋ on arbitrarily large inputs for a fixed positive integer d, that ticket alone can exceed the entire plan's budget against stop. [Evidence.lean](Evidence.lean) constructs a witness for the proportional leakage law at every budget. If all safeguards leak this way, only stop survives. This relies on stop itself being effective and affordable.
- **Unknown efficacy (exploratory).** A credible upper bound is weaker than knowing the clipping law. Allow each safeguard's total residual to vary independently from zero to its clipped sum in the same world. The comparator can now be more effective than expected. For action a, the sharp fixed-action bound is the larger of its fee and its saturated loss minus the cheapest *other* safeguard fee. Zero harm witnesses the first. For the second, saturate a and let the other safeguard remove all harm. [Bounds.lean](Bounds.lean) proves that **strong** uniquely minimizes regret at one exposure (9), and **stop** uniquely wins at two or more (12). This variation concerns fixed actions only.

## What an exposure audit buys (exploratory)

Suppose the same transcript permits either one or six exposures. No fixed action is optimal in both. A free audit identifies the count but reveals nothing about consciousness.

Under the original worst-regret criterion for fixed actions, the audit improves the worst case by **zero**. Six exposures still force 12. Stopping already guarantees 12.

Now ask how far a single action falls behind the best fixed policy that knows the count. Subtract 4 in the one-exposure case and 12 in the six-exposure case. Sealed uniquely minimizes the maximum excess at **5**, from max(9 − 4, 15 − 12). The audit removes that entire gap. These are two different objectives ([Audit.lean](Audit.lean), `audit_gap` and `audit_ceiling`).

The next empirical question is how to establish which processes are exposed and what a safeguard changes. The synthetic exercise supplies neither evidence about actual experiences nor a way to validate these assumptions on real systems.

## Replay

From the repository root with Lean 4.19.0 (Std only), Python 3.12 and pytest available, run

```sh
bash research/hephaestus018/check.sh
```

The script builds six modules in a temporary directory, reports the axioms of 27 results, compares regenerated JSON byte for byte and runs the HEPHAESTUS tests. [The new tests](../../tests/test_hephaestus018.py) also use direct losses, heterogeneous profiles, all breakpoint multisets for n = 1 through 12, ticket enumeration at the attaining denominators and sensitivity checks. These are same-author checks. The audit and upper-bound variation were added after registration and leave the registered analysis unchanged.
