# Affinity · Can the order of ideas reveal firsthand experience?

[LeanDuet IX](../README.md) lets someone accept an invitation, refuse it or change on their own. Deep Prasad asked whether a writer's way of stitching ideas together could reveal a relationship to the topic even after names and grammatical person disappear.

**An observer can detect a relationship between two sequences under specific assumptions. The route by which it arose can remain unknowable.** Even someone who had every opportunity to learn can elect to leave no trace of it. This supplement tests that distinction in a synthetic setting. It contains no human writing corpus or trained detector.

## Keep the sequence

Suppose three threads in a story are a gate, the rain and a lamp. Tag each beat with its thread.

| Account | Sequence | Links between visits | Crossing pairs of links |
| --- | --- | --- | ---: |
| One | A B A C B C | 1–3, 2–5, 4–6 | 2 |
| Two | A C B A B C | 1–4, 2–6, 3–5 | 2 |

The opening, closing, vocabulary, frequencies, directed transition counts and **even the number of crossings** agree. No return arc occurs at the same two positions. In the first sequence a pair of threads is separated in time. In the second one thread closes inside another. A graph that keeps edge order can retain the difference. A final transition count matrix loses it.

[trace.py](trace.py) accepts ordered, whitespace-separated tags. It saves only successive returns in its structural summary. Their chains recover the full equivalence relation on positions. The optional transition comparison uses the original names across accounts. The return comparison allows each account its own vocabulary.

```sh
python research/leanduet009/affinity/trace.py "a b a c b c" "a c b a b c"
```

The theorem `maximal` proves that two ordered equality relations agree exactly when a bijection between the **visited** labels maps one path to the other. It includes empty paths and allows different label types. By IX's preview theorem, a Boolean source claim is readable precisely when it is constant across all candidate histories with that shape (`identifiable`).

This is a precise kind of erasure. The observer retains positions and knows which visits refer to the same thing. Word identity alone misses synonyms and conflates senses. Idea tags require a semantic judgment before erasure. If all tags are distinct, all equal-length traces collapse. Without an external anchor, relabeling also erases which particular topic the text concerns. Length matching by itself does not establish meaningful alignment.

## An exact test with an aligned reference

Think of an event record X and a report Y, each with eight aligned beats and four threads visited twice. Each unlabeled path is a perfect matching of positions. There are 7 × 5 × 3 × 1 = 105 paths, 28 possible links and 15 completions of any link. Compare four mechanisms.

1. **Independent.** Draw both paths independently and uniformly.
2. **Copy.** Draw X uniformly. Select one of its four links uniformly. Form Y by completing that link uniformly. This is an artificial rule for guaranteed uptake.
3. **Shared outline.** Draw one of 28 links first. Independently complete both paths around it. Neither writer sees the other.
4. **Relay.** An intermediary sees X and sends one uniformly drawn link. The writer completes it without seeing X.

For a pair with k common links, independence gives mass 1/11,025. Copy gives k/(105 × 4 × 15). The shared outline gives k/(28 × 15 × 15), exactly the same. So does the relay. The likelihood ratio against independence is **7k/4**. It is symmetric in X and Y. Even exact alignment cannot identify direction under these laws.

| Common links | Distinct ordered pairs | Elementary copy histories | Elementary shared-outline histories |
| ---: | ---: | ---: | ---: |
| 0 | 6,300 | 0 | 0 |
| 1 | 3,360 | 3,360 | 3,360 |
| 2 | 1,260 | 2,520 | 2,520 |
| 3 | 0 | 0 | 0 |
| 4 | 105 | 420 | 420 |

Three links force the fourth. Counts in the final columns include which link was chosen. For every pair the two generators differ only in the order in which one sums the equally weighted histories. Lean proves the sum identity for arbitrary incidence tables and arbitrary integer-valued tests with nonnegative values (`shared_plan`). Equal degrees justify those uniform weights here. The census checks each cell in Python.

With equal prior weights, comparing **copy against independence**, choose copy whenever at least one link matches. Copy always produces a match. Independence produces none in 6,300/11,025 = 4/7 of cases. Optimal accuracy is (1 + 4/7)/2 = **11/14**. The report alone has exactly the same uniform distribution in all four arms. It gives **1/2**. Against the shared outline or relay the entire pair also gives **1/2**. These numbers describe specified synthetic comparisons. They say nothing quantitative about a person's honesty or experience.

## Does keeping the order actually help?

This **post-registration** comparison in [order.py](order.py) rebuilds the 105 shapes from permutations of AABBCCDD. For each representation, collapse all pairs that look the same and add the mass of each generator within that group. Pick the heavier generator per group. This gives the best possible accuracy from those inputs, with equal priors, on the same copy versus independence question.

| Representation of each account | Distinct summaries | Optimal paired accuracy |
| --- | ---: | ---: |
| Frequency inventory | 1 | 1/2 (50.0%) |
| Counts of nested and crossing pairs | 28 | 13163/22050 (59.7%) |
| Weighted directed graph with both endpoints | 61 | 29147/44100 (66.1%) |
| Ordered returns | 105 | 11/14 (78.6%) |

The graph comparison takes all 24 label permutations per path, preserving loops, direction, multiplicity, start and finish. It discards edge arrival order. The gap is specific to a generator that explicitly retains a timed link. Run `python research/leanduet009/affinity/order.py` to see the exact fractions. This comparison is outside the Lean proof and does not change the registered tests.

## Change the input, then allow refusal

Randomly replace X with a fresh uniform matching independent of the old outline. The outline arm still uses its original link to form Y. The copy and relay arms use the replacement. The first arm now gives independent pairs. Distinguishing it from copying reaches 11/14 in this new experiment. A responsive intermediary preserves the equivalence. Any deterministic adaptive test of two identical response functions produces identical histories (`relay`), even when each reply gives the entire response distribution. This conclusion requires exact fidelity on every query.

The voluntary case is closer to IX. Suppose a fraction a has access and a fraction r of the **whole population** retains one link, with 0 ≤ r ≤ a. Everyone else follows the independent rule, including those who decline. Then

```math
P(X,Y)=(1-a)P_0+(a-r)P_0+rP_1=(1-r)P_0+rP_1.
```

Here P₀ is independence and P₁ is copying. Given the population law in this restricted model, r = 1 − 7 Pr(k=0)/4. All access rates from r through 1 fit. For example, 20% access with universal uptake and 100% access with one in five accepting are observationally identical. Lean proves both directions for finite mixture weights in `voluntary`. The access bound relies on excluding other routes to a match. Allow a shared outline and even zero direct access can explain the copy distribution.

Two proofs use IX's actual state transition. `fork` gives a solo revision and joint learning with different histories but identical reported form. Varying the partner's contribution distinguishes those two fixed responses. In `leak`, the writer orders four visits as A B A B or A B B A according to the updated private bit. Comparing positions 2 and 3 reveals it. When the public gift is known, this also determines the old bit. A BRIDGE or CYBERAN interface would have to audit the sequence it publishes as well as the labels it removes.

## The human question remains open

Word graphs with directed temporal edges have been [used in narrative research](https://doi.org/10.1371/journal.pone.0245113). [Marsh on retelling](https://doi.org/10.1111/j.1467-8721.2007.00467.x) motivates controls for audience and purpose. [Oberlader and colleagues](https://doi.org/10.1002/acp.3776) study content-based assessment of experienced versus fabricated statements. An accurate secondhand account is a different control. None of these papers validates this proposed measure of access.

A prospective experiment could assign consenting writers to perform a novel task, watch a matched replay, hear a faithful account or receive only its outline. Randomly change a dependency halfway through the task. Obtain a prior writing sample and a later free retelling with matched delay and audience. In a separate condition permit a writer to decline a detail. Record exposure independently of what survives in the text.

Before collecting data, fix the alignment rule, blind the taggers, measure tagging agreement and hold out **both writers and tasks**. Compare against length, lexical repetition, syntax, prompt, prior familiarity, a shuffled-order control and a weighted final graph. Test whether ordered links improve held-out prediction of assignment beyond these controls, particularly performance versus faithful replay. Report uncertainty by writer and task. If the effect vanishes on unseen tasks, or replay explains it, restrict the claim accordingly. An author-level verdict would exceed the evidence.

## Reproduce

Run from the repository root with Python 3.12, Lean 4.19.0 Std, Bash and cmp.

```sh
bash research/leanduet009/affinity/check.sh
python -m pytest tests/test_leanduet009_affinity.py tests/test_leanduet009_order.py -q
```

[Registration](../../../prereg/PRE-9470.yaml) · [Results](../../../results/RES-9470.yaml) · [Proofs](Affinity.lean) · [Census](audit.json)

The census and intervention arms were registered separately from IX. The mixture, examples, formal analysis and proposed human protocol are supplementary. Lean proves the accuracy bound conditional on the histogram. Python enumerates that histogram and cross-checks it by a separate permutation calculation in the tests. All checks are same-author.
