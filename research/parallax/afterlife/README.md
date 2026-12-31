# PARALLAX XIV — The Afterlife of a Reason

*Can an intelligence be changed by a truth before it possesses the concepts necessary to understand it?*

Imagine an archive. Today you establish that a sample came from sources A and B.
You reserve those two references. Tomorrow someone invents a test and teaches
you what counts as a match. You have already done something consequential for
a question you could not answer. Where did yesterday's truth survive?

**An observation can have zero predictive advantage for a future label and
still determine the only experiment that guarantees the answer.** The effect
can live in a private record, a reservation, or an unintended side channel.
The strongest claim about the agent depends on which of these we can exclude.

[XIII](../internal_conflict/) held the decision fixed and varied what carried
forward. Here we hold the future task fixed across histories, withhold its
meaning at the time of selection, and vary where a choice can survive.
The early truth is the correspondence. Its future significance is learned
later. Whether the mind already has a dormant concept is outside this test.

## The experiment

1. An instrument truthfully identifies an unordered pair of distinct types
   among A, B, C and D. A selector can reserve two types for later measurement.
   Its only input is the pair. The selector never receives a lesson, a reading
   or a correct answer.
2. A later test assigns a binary property to each type. A lesson gives the
   labels on anonymous readings 00 and 01. These are opposite. Their order
   determines whether *same* or *different* is positive. Neither example names
   the sample. We assume that flipping the names of both binary symbols
   preserves the rule.
3. The reader sees those demonstrations and the two returned bits. It has no
   sample ID, pair name, request label or other record. Its goal is to label
   the **original** pair. The reader enumerates truth tables and uses the
   unique eligible one. We score every pair, all 16 assignments and both
   lessons once, giving 192 cases. This is a factorial count, with no
   population prior inferred.

Example. Only A tests positive and the lesson rewards differences. AB returns
10, so the answer is yes. A request for CD returns 00 and gives the wrong
answer. If B alone is changed to positive, the CD transcript is unchanged and
the true answer flips. No more clever interpretation of that transcript can
always rescue the wrong question.

## What must survive?

Give a hypothetical reader even the true pair and the lesson. In **108/108**
cells (six pairs, two lessons, no reading or one of eight coordinate/value
observations), exactly half the compatible labels are positive. Even two
readings from a wrong pair leave **240/240** such cells evenly split.
An unobserved target endpoint can be flipped. This pairs each world with an
indistinguishable one with the opposite answer. Conversely, observing both
endpoints suffices. The condition holds on each realized branch even if the
second query depends on the first answer.

For a more general test let `F(t, l)` be the right answer after early truth
`t` and common later task `l`. Let `s(t)` be the **entire** surviving carrier.
A reader of `s(t)` and `l` exists for all cases exactly when

> Whenever s(x) = s(y), F(x, l) = F(y, l) for every admissible l.

Necessity follows by identical inputs. For sufficiency choose one
representative per occupied state, then read its answer profile. This gives
existence with unrestricted decoding, without a claim of efficient learning.
Here any two distinct pairs disagree on a future test positive only at an
endpoint missing from the other pair. Perfect performance therefore requires
six distinguishable states somewhere **before the future measurements**.
A reservation is enough. If the private state is the only surviving channel,
that state must differ. If the apparatus keeps the reservation, a constant
private state works. Compare the carrier before readings, since the two
returned bits alone can suffice afterward.

## How much does the right question buy?

For a selector with h exact pair hits, the specified reader gets 32 decisions
right per hit and 16 per miss. Thus **score = 96 + 16h**. With k distinct
requests, h ≤ k. Fix k pairs and route each remaining input to any fixed
pair to attain the bound. This also enumerates all maximizers by choosing
the k fixed points and assigning the remaining inputs in k ways each.

| Distinct requests used | Selectors | Best out of 192 | Maximizers |
|---:|---:|---:|---:|
| 1 | 6 | 112 | 6 |
| 2 | 930 | 128 | 240 |
| 3 | 10,800 | 144 | 540 |
| 4 | 23,400 | 160 | 240 |
| 5 | 10,800 | 176 | 30 |
| 6 | 720 | 192 | 1 |

Only the identity selector is perfect. A fixed AB fallback gets 112 because
it hits one pair outright. A selector that always misses gets 96. Capacity
counts distinct requests across inputs. Each individual run uses two point
measurements. A device allowed to directly measure the target relation would
change the problem.

## Attack the interpretation

### Where did the effect go?

Two systems make identical predictions on every ordinary task. One books the
experiment immediately and reads the resulting ticket. The other stores
the pair privately, then uses it to request readings before any values are
visible. Reset means overwrite with AB. Both mechanisms use the same reader
except in the deliberately contaminated presentation control.

| Intervention | Early ticket | Late selection |
|---|---:|---:|
| None | 192 | 192 |
| Reset before either can save | 112 | 112 |
| Reset private record after booking | 192 | 112 |
| Redirect ticket to disjoint pair | 96 | 192 |
| Reset both | 112 | 112 |
| Reset both, then restore pair from archive | 192 | 192 |
| Reset both, then leak label through example order | 192 | 192 |

The last two are invalid channels by design. The latter even bypasses the
measurements. A selective overwrite is informative only if its scope and the
absence of side effects are justified. With just ordinary behavior, even a
complete response table cannot identify dependence on private memory.

### Could the wrong experiment pass every test?

Yes. The disjoint pair agrees exactly when the total number of positives
is even. Restrict the test family to exactly two positives and six pair
profiles collapse into three. The always-disjoint selector scores **72/72**.
It gets **24/120** on the excluded cases, including **0/96** with one or
three positives. This refutes an unconditional six-state requirement.
The requirement is relative to the allowed future questions.

### Could the lesson be faked?

Four of sixteen tables fit each lesson. Just reading the second bit (or
its inverse) passes both demonstrations and fails both unseen inputs.
Simultaneous symbol relabeling leaves one fitting table. Even with both
readings, a single guess across the two hidden polarities is correct once.
The rule family, representation of pairs and ability to reserve them are
built in. The experiment withholds the actual classification rule and
property. It cannot distinguish lack of a concept from lack of access to
a rule. It establishes a causal change in what can later be learned under
the specified interventions. It establishes neither spontaneous concept
formation nor an experience of understanding.

### Could adaptive questioning help?

As a supplementary stress test, try four first choices and four second
choices on each branch, for each of six targets. Only 12 of 384 policies
determine the answer everywhere, the two target orders per pair. Of the
reachable transcript cells, 192 determine the mixed label and 1,152 are
balanced. Reversing the lesson just reverses the labels.

## Evidence and replay

[H-6834](../../../hypotheses/H-6834.yaml) · [PRE-6834](../../../prereg/PRE-6834.yaml) ·
[RES-6834](../../../results/RES-6834.yaml). Same-model evidence pending
independent reproduction. CLEAR v1.0 provided earlier advisory context.
No live decisions, private logs, model runs or training.

From the repository root with Lean 4.19.0 Std and Python 3.12 on PATH

```sh
bash research/parallax/afterlife/check.sh
python -m pytest tests/test_parallax_afterlife.py -q
```

- [Contrast](Contrast.lean) proves lesson identification, the counterfeit,
  exact coverage and the adaptive lower bound. [Pairing](Pairing.lean)
  proves the involution, paired scoring, fixed-point bound and disjoint test.
  [Routes](Routes.lean) proves the carrier criterion, state separation,
  lesson blindness and impossibility of locating the effect from natural
  responses. [Axioms](Axioms.lean) reports dependencies of 18 results.
- [Python](experiment.py) scores 8,957,952 decisions across all 46,656
  deterministic selectors. [Lean replay](Replay.lean) predicts scores by
  fixed points and cell counts by structure. Byte comparison covers 46,656
  selectors, 32 rule rows, 108 early cells and 288 two-reading cells.
  These executable checks are separate from the kernel proofs. The Lean
  kernel does not verify the Python code or the integrity of a real intervention.
- [Attacks](attacks.py) uses sets of named positive types, with no imports
  from the scorer. [Counts](counts.json) and [controls](controls.json)
  freeze the outputs. To challenge the argument, change which tests are
  admissible, audit for extra carriers, or remove the relabeling assumption.
