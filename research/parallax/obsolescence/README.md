# PARALLAX XX — The Obsolescence of Wisdom

A town inherits two instructions. Open the gate in one situation. Keep it closed in the other. Centuries later, the custodian gives **the same answer in both situations**. Independent checks say both answers work. The archive preserves the comparison and the scores, but the action labels are missing.

Did the river change, or did the town lose its ability to read the old instructions?

**Both, under the assumptions below.** The two cases now require the same action, so the old rule is wrong somewhere. No translation of a single identical answer can reproduce the old distinction. Yet the archive permits “open both” and “close both.” Restoring the old instructions verbatim would introduce an error.

[Registration](../../../prereg/PRE-6840.yaml) · [Report](../../../results/RES-6840.yaml) · [Worked proof](Attacks.lean) · [Counts](counts.json) · [Replay](check.sh)

[PARALLAX XVIII](../prevented_futures/) asked whether a past protection worked. [XIX](../invisible_victories/) asked whether future custodians could maintain the tests needed to decide again. XX asks what those custodians can infer when the capability to interpret the rule is itself in doubt.

## What can expire?

A past fact remains a past fact. What can expire is the applicability of a rule. Fix matched cases, a stable loss criterion, two actions, and a unique correct action per case. Assume the known founding rule **H** was correct then, used both labels and was once readable. Evaluate two separate claims.

- **Obsolescence.** Today's required action table **W** differs from H somewhere. This does not imply the entire rule is useless.
- **Loss.** Today's surviving reader signal **R** cannot reproduce H using any single translation key. The key may use the signal alone. Giving it the case identity, the original table at lookup time or a second sensor would change the question.

The current convention applies R directly as the action. If the world is unchanged, a complete label reversal makes every action wrong while preserving every old distinction. Loss concerns information in the specified channel. It does not establish cognitive decline, intention, or the cause of a representation change. A deliberate simplification can pass the same test for loss.

The outside auditor gets the historical table, a trusted **per-case** mismatch log and specified comparison reports. Neither R nor W is directly visible. A true mismatch bit means the installed action differs from the unique current requirement. If either full table is available, the binary log immediately gives the other. A noisy scoreboard or incomparable cases would require a different model.

## Why a failure log cannot assign blame

Use the two-case founding rule 01. Each string lists answers in case order.

| Reader R | Required W | Mismatches | What happened |
| --- | --- | --- | --- |
| 01 | 00 | 01 | Only applicability changed |
| 00 | 01 | 01 | Only readability was lost |
| 01 | 01 | 00 | Neither |
| 00 | 00 | 00 | Both |
| 11 | 11 | 00 | Both, with the opposite present action |
| 10 | 10 | 00 | Applicability changed, old labels recoverable by inversion |

Even a perfect log fits three diagnoses. The opening example adds one comparative fact that separates them. The proofs of equal failures, successful cancellation and the cost of restoration are in [Attacks.lean](Attacks.lean).

## Three explanations to exclude

Write D for the reader's deviations from H, and M for the mismatch log. Each is a bit per case. With ⊕ denoting exclusive or,

    D = H ⊕ R       M = R ⊕ W       W = H ⊕ D ⊕ M

Each candidate D therefore specifies one reader and one world. For an arbitrary signal alphabet, a translation key exists exactly when cases receiving the same signal never require different founding actions. With a binary signal and both historical labels in use, the only successful keys are identity and reversal.

Consequently, both changes are forced exactly when some candidate survives and the evidence excludes all three rows below. They can coincide.

| Candidate D | Why it prevents a finding of both changes |
| --- | --- |
| M | Today's rule is still H |
| All zeroes | The reader reproduces H |
| All ones | A single label swap recovers H |

[Wisdom.lean](Wisdom.lean) proves this criterion for arbitrary case sets. With a third signal a reader can split an old class while retaining all distinctions, so the binary shortcut has a real boundary. A mistaken founder is another limit. If H was already wrong, present disagreement cannot by itself date the change.

## How much evidence is enough?

A relative report says whether the deviations at two cases agree. This can be derived from whether the reader distinguishes them and whether H did. An absolute report pins one deviation. Group reports by shared possible failure. A permitted deletion removes every claim in the selected groups together.

For each remaining archive, create an edge between compared cases and use a fixed zero reference for absolute reports. A contradictory cycle rules out that remainder. Otherwise one solution generates every other solution by flipping the labels on any components disconnected from the reference. A given action is fixed within that remainder exactly when its case connects to the reference. Across repairs the fixed values must also agree. See [Comparisons.lean](Comparisons.lean).

**Without absolute reports, no individual action can be fixed.** Complementing all deviations preserves every comparison and reverses all required actions at once. Yet a joint diagnosis is possible. With nonempty support, every allowed deletion must leave a report contradicting constant deviations and a report contradicting M. These can be the same report. With a budget of *k* arbitrary source groups, each kind of contradiction must come from more than *k* distinct groups. Copies from one source cannot substitute. See [Relative.lean](Relative.lean).

In particular, a single reliable pair with equal mismatch bits and unequal deviations suffices. This works for equal failures as well as equal successes. To prescribe an action, recover an absolute reference or obtain a direct present-day outcome comparison.

## Exhaustive attack

The founding table is 0011. Four pair slots compare cases 01, 12, 23, 30. Two absolute slots pin deviations at 0 and 2. Each slot is missing or reports one of two bits from one of three groups. We cross 117,649 archives with all 16 mismatch logs at three deletion budgets.

| Budget | Neither | Obsolete only | Loss only | Both | Ambiguous | Inconsistent |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 6,318 | 97,416 | 44,226 | 735,792 | 34,408 | 964,224 |
| 1 | 96 | 4,632 | 672 | 691,452 | 1,185,532 | 0 |
| 2 | 0 | 0 | 0 | 41,496 | 1,840,888 | 0 |

At budget one, **446,400** archive/log pairs force both changes while leaving every present action unresolved. **40,674** of those have perfect scores. The corresponding pairs of counts at budgets zero and two are (20,562, 1,497) and (41,496, 8,280). This subset can grow when a larger budget admits additional action assignments or repairs contradictions. No individual feasible set shrank. The grid deliberately includes impossible archives and assigns no probabilities.

[Lean](Replay.lean) merges signed components, checks conflicts, unions solutions across allowed deletions and derives diagnoses from the three exceptional words. [Python](worlds.py) enumerates all 256 reader and world tables, checks recoverability by same-signal pairs and counts groups whose reports conflict. Both agree on joint diagnosis support and per-case action possibilities in all **5,647,152** comparisons. These are same-author cross-checks. The kernel verifies the stated mathematical results and examples. The enumeration and totals are computational evidence pending independent reproduction.

## Reproduce

Use Lean 4.19.0 with Std and Python 3.12 from the repository root.

```sh
bash research/parallax/obsolescence/check.sh
python -m pytest tests/test_parallax_obsolescence.py -q
python research/parallax/obsolescence/explain.py 020000 0000 0
```

The inspector prints the eight compatible worlds for the opening comparison on cases 1 and 2, plus their contradicted sources. Try `020010 0000 0` to pin case 0, or `240000 0000 1` to allow a failed group. The three arguments are the six archive digits, four mismatch bits in case order, and the budget. Digit 0 is missing. Digit pairs 1/2, 3/4 and 5/6 identify groups A, B and C. Odd digits report equal deviations or an absolute zero, even digits report different deviations or an absolute one.

Each replay line starts with the six archive digits followed by three blocks of 16 integers in ascending log-mask order, with case 0 the low bit. The low four bits encode possible diagnoses in table order, the next four mark cases permitting action 0 and the top four cases permitting action 1. Zero means no admissible world.
