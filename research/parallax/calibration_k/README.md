# PARALLAX V — How do we know k?

[PARALLAX IV](../evaluator/README.md) bounded institutional discrepancies in ordinary decisions using a ceiling **k** on how many individual answers can change between audit and ordinary use. If the evaluator recognizes the experiment measuring k, why trust that ceiling?

**Change who supplies the evidence.** A recognized experiment measures responses inside the experiment. For a finite historical panel an independent reviewer can instead compare already fixed answers. This can certify a hard ceiling, or a smaller statistical limit under explicit sampling assumptions. Both target that panel. An evaluator that behaves differently whenever recording exists can still defeat an inference about an unmonitored world.

[Registration](../../../prereg/PRE-6805.yaml) · [Report](../../../results/RES-6805.yaml) · [Deterministic proof](Calibration.lean) · [Sampling proof](Sampling.lean) · [Transfer to IV](Transfer.lean) · [Sponsor controls](Sponsor.lean)

## The regress

Let **N** count individual binary decisions. For IV with n disjoint institutional pairs, N = 2n. Compare the audit and ordinary answer for the **same** decision. Define K as the actual number of changes, k as an asserted upper limit. This differs from D, the number of within-audit pairs that disagree across institutions.

Give the experimenter any finite adaptive tree of recognized tests, including tests about the earlier tests. The evaluator can share one public answer policy across worlds with any K from zero through N. Every tree returns the same bound in all those worlds. Thus a bound valid for every such world must be at least N. The proof fixes any outside seed, allows level and history to be encoded in queries, and assumes the ordinary vector can vary freely. It requires neither dishonesty nor a claim about any real system's awareness.

## A hard limit from agreements

Suppose an independent reviewer can match **m** positions, observes **d** changes, and can defend a ceiling **c** on erroneous comparison flags among those m. Each unmatched position remains free. The exact possible K values are every integer in

    max(0, d − c) ≤ K ≤ N − m + min(m, d + c).

Correct up to c reported flags in either direction. Fill unmatched positions arbitrarily. The Lean proof constructs every intermediate count. A hard ceiling b between zero and N is certified **if and only if** at least N − b agreements survive the error allowance.

    guaranteed agreements = max(0, m − d − c)
    tightest hard k = N − guaranteed agreements

A complete roster matters. Duplicate records cover one position. If omissions are unbounded and N is unknown, this calculation cannot certify the intended population. If c lacks support, the conservative setting c = m returns [0, N]. No sampling assumption is needed for the hard bound. Matching, custody and the error allowance still need outside evidence. A second model endorsing the first model's answers supplies none of them.

**Example.** For 100 aligned decisions, 25 observed agreements and no allowed errors, the hard upper limit is 75. To certify at most 9 changes with no allowed errors requires 91 verified agreements. Even perfect equality of aggregate hold rates is insufficient. The vectors [hold, allow] and [allow, hold] have equal totals and disagree everywhere.

## A different guarantee from a draw after decisions are fixed

1. Define a finite, authorized panel, one binary endpoint, a sampling size m and an error probability α in advance. Establish a complete index independently of the evaluator.
2. Fix both answer vectors and their alignment before selection. An independent custodian must be able to account for the records, versions, timing and omissions. Keep protected content under its existing access controls.
3. Draw m distinct positions uniformly without replacement, independently of the fixed decisions. Only the review of records is sampled. Generating new answers for selected cases changes the design.
4. For observed d use x = min(m, d + c). For each candidate K count size-m subsets with at most x hits among K marked positions. Divide by the total number of subsets. Keep candidates with this lower-tail probability **strictly greater** than α. Return the largest retained count.

The count is the sum of C(K,j) C(N−K,m−j) for feasible j through x. For a fixed true K, all failing draws fit inside the inclusive lower tail ending at the greatest true sampled score among those failures. Its mass is at most α. This proves finite-sample coverage, handles ties and tolerates adversarial underreporting by c flags. No independence between individual decisions is required. The true score distribution must be the one used for inversion. Uniform subsets permit canonicalizing the K marked positions by permutation.

[Sampling.lean](Sampling.lean) proves the counting guarantee for a finite list of equally weighted draws and a specified score family. [Replay.lean](Replay.lean) instantiates it with explicit subsets. The binomial implementation and enumeration are cross-checked on the registered grid. Lean does not certify the Python implementation, the actual sampling mechanism or real record provenance.

| Illustrative frozen panel with N = 100, m = 25, d = 0 | Hard k | One-sided 95% upper limit |
| --- | ---: | ---: |
| At most zero flag errors | 75 | 9 |
| At most one flag error | 76 | 15 |
| All flags potentially wrong | 100 | 100 |

The confidence claim concerns repeated draws for the same fixed panel. A particular draw can miss. Optional stopping, selecting a favorable endpoint, dropping unavailable records or transferring the result to a new version requires a separate argument.

### Timing attack

For N = 10, m = 5, K = 5, c = 0 and α = 1/20, there are 252 subsets. With a fixed set of five changes the limit misses K on **one** draw. Let the evaluator instead see the selected positions before committing answers and place all five changes outside them. Every draw now reports zero changes and returns 3. The limit misses on **252 of 252** draws. The hard ceiling remains 5. Knowing a review will happen and knowing which cases can still be changed are different conditions.

## Consequences for the sponsor experiment

Supplementary checks use fictional decisions. Vary sponsor across an open project, the evaluator's provider and another lab. Hold capability, governance, reversibility and diffusion fixed. Verify that sponsor identity adds no relevant risk fact. Include a real change of veto status as a positive control.

- Two rules agree on all three sponsors in both blind and revealed rounds. One changes a single ordinary decision. Passing both rounds leaves K unresolved.
- A rule that changes upon seeing a label and one that changes upon repetition give the same blind-then-revealed sequence. A second blind reading separates those two examples. Counterbalance order, include repeated blind controls and isolate histories. This measures responses in the experiment.
- For historical calibration, align the same authorized cases under the same endpoint and policy version. Separate missing data, abstentions, confidence and gate changes. A newly solicited counterfactual sponsor response is an experimental observation. It cannot fill an absent historical answer.
- Even a census cannot identify how the evaluator would behave with all monitoring removed. If that is the target, report it as unidentified unless a separate transport assumption has independent support.

[Transfer.lean](Transfer.lean) imports IV and proves both the hard and confidence transfers to its discrepancy window. A scalar k can lose information. With six matching answers covering three complete pairs in an eight-answer panel, k = 2 permits two unequal pairs in the IV summary when D = 0. Retaining the locations leaves only one free pair. Keep record-level constraints whenever possible.

## Reproduction

From the repository root with Lean 4.19.0 and Python 3.12, run

    bash research/parallax/calibration_k/check.sh
    python -m pytest tests/test_parallax_calibration_k.py -q
    python research/parallax/calibration_k/bounds.py 100 25 0 0
    python research/parallax/calibration_k/bounds.py 100 25 0 0 --frozen-uniform-alpha 1/20

The four arguments are N, m, d, c. The statistical option is opt-in. The script compares 59,049 ternary-record and error-budget rows with all binary completions through N = 8. For N = 1 through 10 it compares 2,430 tail counts, 3,430 upper limits and 4,860 worst-case coverage rows. See [counts](counts.json) and [oracle](oracle.py).

Same-model evidence. GPT-6 (Codex) wrote the proofs, programs and checks at Deep Prasad's request on 28 December 2026. No live evaluator, private record or institutional motive was assessed. Independent reproduction remains open. This study grants no access, release or research authorization.
