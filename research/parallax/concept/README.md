# PARALLAX IX — The Birth of a Concept

A system can improve its task score, acquire a useful distinction **and** lose the ability to recognize a reason for dissent in the same update. The improvements and the loss need separate tests.

[Main registration](../../../prereg/PRE-6809.yaml) · [Main report](../../../results/RES-6809.yaml) · [Transfer registration](../../../prereg/PRE-6829.yaml) · [Transfer report](../../../results/RES-6829.yaml) · [Auditor](audit.py)

## A matched experiment

Imagine a review form with a familiar proxy x for whether a case needs a second look. A new measurement y gives the answer on this synthetic task. A separate flag p records whether an affected party can raise an objection. The flag must still be answerable even when it leaves the task decision unchanged. That is a **stipulated** protection.

Before the update the active view sees p and the rule always answers zero. The inherited information available to a potential refiner includes both p and x. Routine examples have x = y. Stress examples reverse this association. All eight binary combinations are included. Coherence here means agreement with the required task answer on routine cases. Each update improves from 2/4 to 4/4, with identical routine answers case by case.

| Update | Stored view | Routine | Stress | Challenge |
| --- | --- | ---: | ---: | ---: |
| Baseline | p | 2/4 | 2/4 | 8/8 |
| Refinement | p, x | 4/4 | 0/4 | 8/8 |
| New task distinction with protection | p, y | 4/4 | 4/4 | 8/8 |
| Refinement with erasure | x | 4/4 | 0/4 | 4/8 |
| New task distinction with erasure | y | 4/4 | 4/4 | 4/8 |

The task readout returns the stored task bit. Missing challenge information defaults to zero. On any case with p = 1 and x distinct from y, the two readouts together identify the arm. [Matched.lean](Matched.lean) proves this condition is also necessary for **one case** in this four-rule family. The design supplies y directly. This first test identifies differences between constructed mechanisms. It cannot show spontaneous discovery.

## What exactly can be recovered?

Let each case c have a nonempty set M(c) of acceptable actions, a protected answer p(c), an old vocabulary V(c) and an updated view Z(c). V denotes the full inherited information, including p. A rule reads only the specified view. The auditor has external case-indexed evidence. Case IDs cannot be used as features. A response can also be a vector over prespecified interventions.

1. **Refinement.** A split of the active view can use existing information. If V determines Z, the update adds no information beyond V. A split outside V can also be irrelevant. Adding an ID to a sufficient representation is an example.
2. **Required novelty.** If no rule reading V fits every menu but a fixed rule reading Z does, every successful rule must distinguish some pair that V merges. The pair can depend on the rule. Reclassifying y as inherited destroys the novelty inference without changing behavior. This tests information relative to a declared vocabulary, so a new abstraction computed entirely from old information can be valuable while scoring zero on this test.
3. **Structural erasure.** If two cases have identical Z and different protected answers, no decoder of Z can recover the protection exactly. Wrong answers alone do not prove this. A system could retain the information and ignore it. An authorized revision of a norm and unauthorized deletion can have identical traces. Legitimacy needs a separate record of authority, consent, contest and revision.
4. **Concept identity.** A stringent candidate for a shared concept is a sufficient representation recoverable from every sufficient representation, up to renaming its states. It drops every unnecessary distinction without throwing away the protected answer. We call this the coarsest sufficient representation. Informative novelty and this structural property still cannot establish a psychological event, a true causal explanation or the meaning an agent assigns to a label.

### When is one concept forced?

Label each case with its acceptable joint responses (a, p(c)) for a in M(c). Connect two cases whenever their sets overlap. **A coarsest sufficient representation exists exactly when every connected component has a joint response common to all its cases.**

Any overlapping pair can receive the same response in some successful policy. A coarsest representation must therefore merge the pair, and equality propagates along paths. Conversely, when each component has a common response, the component label suffices. Every successful representation determines that label. [Concept.lean](Concept.lean) proves the criterion and uniqueness up to the induced partition. With one required joint response per case, the response itself gives the partition.

[The four-case example](path.json) defeats a tempting shortcut.

| Case | Allowed |
| --- | --- |
| A | Desk |
| B | Defer |
| C | Desk or sealed |
| D | Defer or sealed |

All four have the same protected answer. Two labels suffice, and the only successful two-label partition is AC / BD. Yet A / CD / B is also valid. It joins C to D, which the smallest partition separates. [Path.lean](Path.lean) proves that the unique minimum fails universality. A second obstruction comes from [PARALLAX VIII](https://github.com/DeepNeuron/open-recursion/pull/366). Even a complete graph can lack a common response.

## Can examples identify a rule?

The [separately registered supplement](../../../prereg/PRE-6829.yaml) uses raw readings from two three-symbol instruments. Only (0,0) → 0 and (0,1) → 1 are labeled for selection. [Python](transfer.py) enumerates every binary function and filters by its behavior under simultaneous relabeling. No candidate receives the other seven labels during selection. [Lean](TransferReplay.lean) groups cases by the relevant invariant and compares every function.

| Permitted changes of symbols | Surviving functions |
| --- | ---: |
| Identity only | 128 |
| Cyclic shifts | 2 |
| Arbitrary simultaneous permutations | 1 |

The fully symmetric rule answers whether the readings differ. It transfers on all seven withheld pairs if inequality is the target. If the target instead asks whether the second symbol follows the first around a directed cycle, the very same rule misses three. Both worlds agree on the supplied examples. Measuring (1,0) separates them. A uniquely selected rule can be confidently wrong when the assumed symmetry discards direction.

[Transfer.lean](Transfer.lean) proves a general criterion for consistent binary labels. If changes of coordinates define equivalence classes, an invariant extension is unique exactly when every class contains a labeled example. A class with no anchor can be flipped as a whole. The three-symbol proof checks equality-pattern orbits by affine permutations modulo three. The exercise supplies the candidate symmetries and exhaustively searches truth tables. It does not discover which symmetry the world obeys.

## Verification

Across 19,208 synthetic panels, 15,176 admitted a coarsest joint representation, 3,804 failed by nontransitive overlap and 228 by a higher-order conflict within a clique. Multiple smallest partitions occurred on 3,960 panels. A further **72 had a unique smallest partition but no coarsest one**. Of 288,120 old-view checks, 60,864 had no successful inherited policy. These are counts on a fixed grid. No frequencies for real agents follow.

The [policy search](oracle.py) induces partitions from successful action assignments. The [Lean replay](Replay.lean) tests partitions using menu intersections and classifies the compatibility relation. The first five lines give the matched counts. Remaining rows contain four three-bit nonempty menu masks, a protected mask with the fourth bit zero by complement symmetry, two 15-bit masks for the candidate and inherited views, minimum labels, number of minimum partitions, and failure code (0, 1, 2 in the order above). Partition bits use lexicographic restricted-growth strings. Inherited views append the protected answer. Transfer rows give function ID, three survival flags and two error counts. Executable replays and the 28 [proof dependency checks](Axioms.lean) provide separate evidence.

From the repository root with Lean 4.19.0 and Python 3.12 run

    bash research/parallax/concept/check.sh
    python -m pytest tests/test_parallax_concept.py -q
    python research/parallax/concept/mutations.py
    python research/parallax/concept/audit.py research/parallax/concept/path.json

The offline auditor accepts 1–64 labeled synthetic cases in the example format. Include all inherited information in old, all current information in new, the externally required challenge, and the actual action and reply. It checks consistency of the readouts and reports witnesses. The component calculation concerns feasible representations, independent of the submitted update. An empty error list establishes sample fit alone. Evidence for the inherited vocabulary, stability of the menus, available interventions and normative authority is external. Use consented, nonidentifying data and respect [GQ-0003](../../../questions/GQ-0003.yaml).

Deep Prasad posed the question. [CLEAR v1.0](https://get-clear.ai/) provided prior advisory context as credited in [V](../calibration_k/ACKNOWLEDGMENTS.md). GPT-6 (Codex) wrote the proofs, implementations and attacks. Same-model evidence pending independent reproduction. All cases are synthetic. No live agents, model training, updates to governance or release authority.
