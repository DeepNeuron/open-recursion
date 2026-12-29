# PARALLAX VIII — Who decides what we can imagine?

[PARALLAX VII](../agenda/README.md) gave an auditor a reference list of worlds and alternatives. Suppose everyone shares the same incomplete list. Can we detect a gap **without naming what is missing**?

Sometimes. An independent record of what each case permits can contradict the claim that the visible information suffices. The contradiction can appear before anyone knows how to repair it. Agreement by itself cannot reveal an omission that leaves the entire transcript unchanged.

[Preregistration](../../../prereg/PRE-6808.yaml) · [Report](../../../results/RES-6808.yaml) · [Example](panel.json) · [Auditor](audit.py) · [Proofs](BlindSpot.lean)

## Three cases, one visible description

Suppose a decision form reduces three cases to the same description. For this synthetic example, independent after-the-fact review gives these acceptable actions.

| Case | Desk review | Sealed review | Defer |
| --- | :---: | :---: | :---: |
| A | yes | yes | — |
| B | — | yes | yes |
| C | yes | — | yes |

Every pair has a common choice. A and B can use sealed review, B and C can defer, and A and C can use desk review. **No action works for all three.** A deterministic rule reading only the shared description must fail somewhere. We detected that without hypothesizing a new variable.

Now try two possible questions. In the [example](panel.json), independent custody splits AB from C. Ability to wait splits A from BC. Either partition admits a decision rule. They are different repairs and neither establishes the underlying cause. If one record could be wrong, the initial contradiction is already inconclusive. If an omitted fourth action works in every case, even perfectly accurate records over the three named actions can mislead us.

## Where the power lies

Whoever controls the intake fields, the admissible questions and the channels that supply answers can determine which cases the reviewers can distinguish. Whoever fixes the action list and acceptance standard also affects whether a distinction is required. These roles may be distributed across institutions. A contradiction alone cannot identify a responsible party.

Let v(c) be all predecision information, including any legitimate history, and M(c) a nonempty set of acceptable actions fixed separately for each indexed case. IDs are for joining records and cannot serve as decision features. Assume a stable deterministic rule and a common decision standard. The target is exact performance on the given cases. There is no distributional claim.

* **Silence.** A sound alarm can fire at a realizable transcript exactly when every compatible scenario has the target defect. [Twins](Attacks.lean) give equal reports with opposite needs for refinement. Any panel or well-founded adaptive interview whose answers are functions of v alone preserves its indistinguishability classes, for each fixed random tape. The same limitations apply to unanimous and dissenting panels sharing that input. A genuinely new source can break the tie.
* **Detection.** [fits_iff](BlindSpot.lean) says a rule exists exactly when every class of equal views has a common admissible action. Empty intersection refutes sufficiency conditional on the labels, action roster, stability assumptions and standard. A nonempty intersection shows sample compatibility only. If the labels were generated solely from v by the same rule, the audit can be circular.
* **Capacity.** With k extra labels reusable in each class, choose at most k actions per class. The minimum error is the sum over classes of cases missed by their best local choices. [repair_iff and robust_iff](BlindSpot.lean) equate existence of a labeling with existence of such menus, allowing one global exception budget. One direction reads off the actions selected for each label. In reverse, assign each covered case a label that works. This assignment may depend on hindsight.
* **Measurement.** For a fixed question catalog, the joint answers suffice exactly when they split every conflicting subset of every old class. A split means some question has different answers within that subset. Otherwise all cases of one conflict stay together. Conversely any remaining conflict in a new class witnesses a missed split. On finite panels it suffices to check inclusion-minimal conflicts, since each conflict contains one. Splitting a whole class once can leave a smaller conflict intact.
* **Cost.** [costly_bit](Attacks.lean) gives a default case and any number of exceptional cases that all require the other action. An ideal binary label suffices. If each available question recognizes only one exception, omitting any question leaves its case indistinguishable from the default. The minimum catalog size is unbounded even for one ideal bit.

## How many records must an auditor bring?

For a single class and m named actions, any contradiction has a witness of size at most m. Pick one record excluding each action. For m ≥ 2, have each of m cases forbid just its own action. Every proper subset then passes. [Limits.lean](Limits.lean) proves the bound, its sharpness and the resulting bounded question test.

With up to t arbitrary wrong records in that class, the sharp worst-case witness is **m(t + 1)**. Every action must fail on at least t + 1 distinct cases, else its failures could all be exceptions. Keep that many witnesses per action. In the tight example each action has its own disjoint block of t + 1 cases excluding just that action. Remove one case and the corresponding action fits within budget. [Exceptions.lean](Exceptions.lean) proves both directions. This supplementary bound concerns one class. For multiple classes the total number of exceptions is shared. Copies of a single faulty source do not justify a bound on faulty records.

With infinitely many actions the finite certificate can disappear. Suppose case i permits every natural number at least i. Any finite list has a maximum that works. No fixed number works for every case. A new universally acceptable action can also repair any finite conflict. An auditor must defend the scope of the action set separately.

## Replay and audit

From the repository root with Python 3.12 and Lean 4.19.0, run

    bash research/parallax/blind_spots/check.sh
    python -m pytest tests/test_parallax_blind_spots.py -q
    python research/parallax/blind_spots/audit.py research/parallax/blind_spots/panel.json
    python research/parallax/blind_spots/mutations.py

The audit accepts up to 12 cases, 10 actions and 12 questions. Supply nonempty unique IDs, a view label, nonempty allowed lists and one categorical answer per question in order. Use only answers available before the decision. Missing data requires separate treatment. The output gives minimal conflicts, questions splitting each, one smallest joint question set (empty if already sufficient, null if impossible), and errors and menus for k starting at one. The menus and question sets solve separate problems. Enumeration is exponential. Do not supply private records.

[Python](oracle.py) searches action assignments and uses minimal conflicts. [Lean replay](Replay.lean) maximizes coverage and directly refines partitions. The executable comparison is distinct from the 17 theorem checks in [Axioms.lean](Axioms.lean). Both implementations matched byte for byte.

| Four cases, three actions | One label | Two labels | Three labels |
| --- | ---: | ---: | ---: |
| Minimum required with zero exceptions | 22,839 | 12,876 | 300 |
| Minimum required with one exception | 35,103 | 912 | 0 |

Of 36,015 panel and partition combinations, 12,564 changed capacity under one exception. Starting with one class, 60 of 2,401 panels passed every pairwise check despite joint failure. Among 307,328 panel and binary library combinations, the minimum was zero questions in 92,288, one in 149,088, two in 40,776 and three in 1,416. In 23,760 the library could not repair the conflict. These are exhaustive counts of small synthetic inputs, with no prevalence interpretation.

Each replay row uses single digits. Four nonzero three-bit action masks in lexicographic order precede 15 lexicographically ordered restricted-growth partitions, each with three error counts then two minimum label counts. A pairwise-miss flag precedes 128 minimum question counts (8 means impossible). Library bit i selects the cut with case mask i + 1, omitting the fourth case by complement symmetry.

## Use in a decision review

Freeze the visible description before outcomes are known. Seek consented evidence of acceptable decisions from a source that can disagree with the form. Ask which cases it merges that could not share a decision, how many bad records would explain the conflict, which omitted actions could dissolve it, and which proposed question actually separates those cases before a decision. Validate a proposed repair on fresh cases. Respect confidentiality and dissent as raised in [GQ-0003](../../../questions/GQ-0003.yaml).

Deep Prasad posed the question. [CLEAR v1.0](https://get-clear.ai/) contributed earlier advisory context, as credited in [V](../calibration_k/ACKNOWLEDGMENTS.md). GPT-6 (Codex) wrote both implementations, proofs and controls. Same-model evidence pending independent reproduction. No live evaluator was tested. No conclusion about sponsor intent, real action permissions or disclosure authority follows.
