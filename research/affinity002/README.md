# Affinity II — The Geometry of Lived Experience

**Can an observer tell who operated a machine from the way they investigate its first failure?**

Sometimes, in this model. Operators chose checks that filled gaps in their knowledge. A watcher or reader got the same checks, which sometimes duplicated what they knew. On the ring, an observer given only the ordered pattern of diagnostic checks could separate operators from either group with **74%** accuracy under equal prior odds. Make the demonstration equally useful to the other groups and that falls to **50%**. This held even with completely different starting facts.

This is a synthetic follow-up to [Affinity I](https://github.com/DeepNeuron/open-recursion/pull/448). There are no human or language model outcomes. A trace records selected actions. It omits private reasoning, effort, motor feedback, words and timing. Here “doing” means controlling the selection of checks. Watching and reading are two lossless encodings of the same demonstration. Their equivalence is a control built into the model.

## The machine

Six channels A through F have unknown binary values at idle. Before the first failure, each participant knows two randomly selected values. The operator draws two more channels uniformly from the four unknown ones. The watcher sees two indicator frames, the reader gets two sentences. Both show exactly the operator's checks and values. All three use the same diagnostic policy.

Under load one uniformly selected channel now inverts. The location was never shown. A loaded probe returns the parity of one to three consecutive channels with known normal values. In the ring F neighbors A. On the line it does not. A mismatch with expected parity puts the fault inside the group, a match puts it outside. Idle calibration of one unknown channel also costs a check.

The solver maximizes the product of the remaining candidate counts inside and outside a loaded group. Ties favor the smaller group and then the earliest start. When no informative split is available, it calibrates the first unknown candidate. It stops at certainty or four checks. An unresolved set is recorded without guessing.

For example, let every normal reading be zero and E fail. An operator who knows A B and chooses C D tests ABC, tests D, calibrates E and tests E. A watcher who already knew C D tests CD, calibrates A, tests A and calibrates B. The operator identifies E. The watcher retains B E F. Both saw the same values during the demonstration.

## What remains after erasing names?

Turn each trace into a binary matrix with a row per probe and a column per channel. A one means the channel was in the probe. Sort the six columns, including unused channels. The resulting signature is equal exactly when one consistent renaming carries one sequence of sets to the other. It retains order and shared membership. Neither mode nor output bits are included. For the unordered version, also minimize over row permutations.

At each visible signature, choose the class giving that signature more probability. Sum the larger masses and halve the result. These are exact optimal accuracies on finite laws, not held-out estimates. Each column compares doing with watching, or equivalently doing with reading.

| Observed feature | Ring | Line |
| --- | ---: | ---: |
| Number of checks | 55.33% | 55.74% |
| Sorted group sizes | 70.00% | 67.48% |
| Anonymous overlap without order | 71.33% | 70.56% |
| Anonymous overlap with order | **74.00%** | **72.33%** |
| Named probes with mode | 74.00% | 73.26% |

The ring lookup rule, frozen before scoring the line, reaches **17/24 (70.83%)** on the line, with half credit for unseen patterns and ties. The layouts share the same task and policy. With all three labels equally likely the best ring score is **37/75 (49.33%)**. Watching and reading have identical laws, so the binary numerator is divided by three instead of two. With matching, the three-way result is one third.

| Diagnosis within four checks | Ring | Line |
| --- | ---: | ---: |
| Operator | 540/540 | 504/540 |
| Independent watcher or reader | 1,053/1,350 | 1,005/1,350 |
| Matched watcher or reader | 540/540 | 504/540 |

## Where the apparent signature comes from

The prior and demonstration each have 15 possible pairs. There are six disjoint priors for each demonstration. Drawing the prior first and then a disjoint demo gives exactly the same uniform 90 combinations as drawing them in reverse. Each combination has six possible faults. The independent observer population instead has 15 × 15 × 6 = 1,350 rows. This counts equally weighted cases, not subjects.

**A sharp ceiling.** Filtering those rows to disjoint priors produces the operator distribution. Thus 2/5 of observer mass is a copy of operator mass. Every equal-prior classifier on shared variables makes at least (2/5)/2 errors. Even a perfect diagnostic transcript cannot exceed 80%. Seeing the prior and demonstration achieves the bound by declaring “operator” for disjoint pairs. It still cannot establish who actually chose.

**A matched control without clones.** Assign the watcher exactly the two channels left over after removing the operator's prior and demo. This exchanges the six compatible priors in pairs, leaving the uniform distribution unchanged. Yet the two reasoning shapes differ in **502/540** paired ring cases and **522/540** line cases. Population-level indistinguishability allows substantial differences within pairs. Matching here means that both learn two new values. It does not require them to learn the same four values overall.

**A better intervention.** To distinguish a chooser that always fills gaps from a single fixed demonstration, change the starting facts. Any two precommitted prior pairs leave at least two channels untouched, so the same demonstration can fit both. Three disjoint pairs cover all six and force a change. Adaptively, just two trials suffice. Use the first demonstration as the second prior. A gap-filling chooser must switch. This measures responsiveness to preparation. A live tutor who sees the new prior could switch too. This experiment observes calibration choices and therefore uses a different channel from the diagnostic trace.

## Attempts to break the interpretation

These analyses are supplementary. [challenge.py](challenge.py) constructs a separate decision tree over bit masks, minimizing the larger branch. It imports neither the solver nor its grouping code. It reproduced every ordered cell and both resolution totals.

- **Selection changes the bound.** Restrict the ring to traces of exactly four checks and rebalance. Only 180 operator rows and 558 observer rows remain. The common fraction becomes 180/558. The resulting bound 1 − 180/(2 × 558) = 26/31 (83.87%) is attained. Comparing this to 80% without changing the denominator would falsely suggest a contradiction.
- **How much does structure add?** The ordered group sizes alone give 70% on the ring. Including overlap gives four additional percentage points. Keeping only two initial probes among cases lasting at least two checks gives about 69.58%, with changed denominators. The strictly ordered advantage over unordered overlap in the full sample is 2.67 points.
- **Tie sensitivity.** Prefer larger groups on equal splits. On the ring, ordered sizes alone now reach 74%, as does the full anonymous pattern. This defeats a claim that overlap is universally necessary.
- **Same state and response rule.** Even adaptive testing can fail. If related states select identical probes and remain related after each answer, induction gives identical transcripts. A label or extra feedback channel can violate this assumption. The model does not justify extrapolation to human memory.

## What was verified?

[Registration](../../prereg/PRE-9471.yaml) · [Results](../../results/RES-9471.yaml) · [Lean](Lived.lean) · [Main counts](audit.json) · [Stress tests](challenge.json)

Lean 4.19.0 with Std proves parity cancellation for a single inverted channel in a duplicate-free probe, preservation of the true candidate, adaptive transcript equality under an explicit relation, classification bounds, complementary pairing, the intervention counts and optimal scoring conditional on the two histograms. Python enumerates the histograms. The replay script compares both Lean tables to the computed cells and checks axiom reports. Python also checks 64 normal vectors for each of 50 possible knowledge sets and six faults per layout, plus 34,560 format checks per layout. No discrepancies were found. Both implementations and all proofs are same-author.

```sh
bash research/affinity002/check.sh
python -m pytest tests/test_affinity002.py -q
```

## The human experiment still to run

An observer can acquire task-relevant information from watching someone else, as illustrated in [Mattar and Gribble's motor learning experiment](https://doi.org/10.1016/j.neuron.2005.02.009). Work on [active and passive hypothesis testing](https://gureckislab.org/publications/MarkantGureckisJEPGEN2013.pdf) motivates controlling for which evidence is selected. Neither study validates these synthetic rates.

A prospective test could randomly allocate consenting participants to choose, watch a replay, read a faithful transcript or receive a tutor-selected demonstration tailored to their own gaps. Cross preparation overlap with presentation where feasible. Keep the exposure sequence, duration, prior facts, opportunity to predict, feedback and failure distribution on record. Use an additional forced-action arm to separate pressing the controls from choosing what to inspect. For a physical claim include a real manipulation with feedback matched or explicitly measured.

Before collection, freeze task families, power analysis, stopping rule, exclusions and the incremental comparison against length and group sizes. Hold out both participants and machine families. Keep demonstration partners together across splits and resample whole demonstration groups for uncertainty. Score abstentions, unresolved cases and the full sample. Collect explanations separately from probe choices and blind the taggers. Report the comparison with the tailored observer even if it removes the apparent signal. No individual history or credibility judgment follows from this study.
