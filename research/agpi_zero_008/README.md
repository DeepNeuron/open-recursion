# AGPI-Zero 008 · The Geometry of Anticipatory Memory

Can a learner decide what to forget before it knows the question? **Yes, if it knows what the question can be about and what it can still observe.** In this finite problem, six memory states preserve the ability to answer every yes/no question about 16 possible camera configurations. One reliable observation after the question arrives is essential to that result.

[Hypothesis](../../hypotheses/H-8464.yaml) · [Preregistration](../../prereg/PRE-8464.yaml) · [Results and hashes](../../results/RES-8464.yaml) · [Replay data](report.json)

## Why give a memory a temporary life?

A field study of [food-caching mountain chickadees](https://pubmed.ncbi.nlm.nih.gov/30744977/) found better spatial learning among juveniles that survived to a second winter. The engineering question it suggests is which distinctions remain valuable when carrying information forward has a cost. The study does not specify a storage algorithm.

In humans, [Wilhelm et al. (2011)](https://pubmed.ncbi.nlm.nih.gov/21289163/) reported that expectations set after learning influenced sleep-related retention. [Ashton and Cairney (2021)](https://doi.org/10.1371/journal.pone.0258110) found overnight benefits but no additional effect of expecting a test in two experiments. We use the idea of a delay between encoding and consolidation to vary when a relevance cue arrives. No claim about sleep mechanisms, evolutionary optimality or neural memory follows from this simulation.

## Three moments

1. **Capture.** Start after [007](https://github.com/DeepNeuron/open-recursion/pull/438) has recovered four bits a, b, c, d. Each says whether camera 1, 2, 3 or 4 is mirrored relative to camera 0. Store the old two bits (parity of a, b, c and the value d) plus a temporary flag that says whether a and b are both zero.
2. **Consolidate.** A cue says only whether routine alignment suffices or the system should prepare for a wider scope. It carries no configuration information. For alignment, discard the flag and retain the old four-state code. For broad use, keep the original label on unflagged profiles and give flagged profiles two new labels, grouped by d. Once the flag expires, only the old code remains. No other side channel is allowed.
3. **Decide.** The learner receives a complete Boolean function on the 16 configurations. It may choose one of the four coordinates to recheck, based on the function and stored label. It must answer correctly for every possible configuration. The function states what to compute, without telling the learner which row is real.

These are hand-designed encoders with exhaustive decision tests. No network was trained. Success measures the set of answerable questions, without a prior over which questions will be popular.

## An unexpected question

Ask whether all cameras agree. The old label for 0000 also admits 0110, 1010 and 1100. Each single reading either stays constant or divides this group two against two. None can separate 0000 from the other three. Replaying the same label cannot recover the missing distinction.

A timely cue lets us group 0000 with 0010. Camera 3 now resolves the question. More generally the new code has two pairs and four triples. Within each triple, cameras 1, 2 and 3 each isolate a different member. A yes/no question on three members is constant or singles out one member, possibly with yes and no reversed. A pair needs at most one distinguishing coordinate. This supports every Boolean goal with the same stored code.

## Capacity, timing and limits

| Persistent states | Maximum questions guaranteed while retaining all ten alignments | Fraction of all questions |
| ---: | ---: | ---: |
| 4 | 4,096 | 6.25% |
| 5 | 32,768 | 50% |
| 6 | 65,536 | 100% |

A memory state groups configurations that must use the same program for a given goal. There are ten effective programs, the two constants and four readings with either polarity. Four configurations would need 16 answer patterns, so no universally sufficient state can contain four. Six states are necessary for 16 configurations. The construction above attains six. This lower bound does not require the alignment constraint.

For the intermediate frontier, fix one group and let each camera give a column of answers on it. Normalize columns by making the first answer zero. Include the constant zero column. Covering all pair alignments requires closure under pairwise differences modulo two. At most five columns are available, so a closed family has at most four members (its size is a power of two). There are at most eight local patterns counting both polarities. Hence k groups admit at most min(8^k, 65,536) goals. [experiment.py](experiment.py) maximizes the product of local pattern counts over partitions by dynamic programming. [independent.py](independent.py) checks the upper bound and every witness. The five-state optimizer may regroup profiles freely.

| When can we obtain a fresh observation? | Minimum initial states for all goals | Fixed-length bits |
| --- | ---: | ---: |
| Never | 16 | 4 |
| Only before seeing the question | 8 | 3 |
| After seeing the question | 6 | 3 |

If the last observation precedes the goal, the label and that bit together must identify the configuration. Otherwise the question singling out one of two merged profiles defeats the system. Storing three coordinates and reading the fourth suffices. Six versus eight states saves labels, with the same fixed bit width.

### What the cue buys

- **Timely broad cue.** All 1,048,576 question/profile decisions passed. The temporary flag plus old label initially has eight possible states. If the old label must stay recoverable, each of its four groups must be split at least once, so eight joint states are necessary during that stage.
- **Missing, late or falsely narrow cue.** Under the declared default to routine alignment, 4,096 questions remain guaranteed. The ten alignments survive and every singleton question fails. A late replay can relabel the old state but cannot split it. The old code remains useful for its original purpose.
- **False broad cue.** Alignment still works but storage stays at three bits rather than two. Storing the six-state code immediately is also universal and requires no cue. It can be used for routine alignment with a fresh check even though its label alone cannot reconstruct the old label.
- **Cost sensitivity.** As an illustrative accounting choice, charge one unit per bit per time interval. If a temporary trace lasts D intervals out of T and a correct cue allows narrowing thereafter on fraction q of cases, staging saves q(T−D) units on average against always storing three bits. This excludes switching costs and assumes fully reusable storage. It is not a measured evolutionary benefit.
- **Broken observation.** Inverting every nonconstant fresh reading makes 720,896 of the broad policy's decisions wrong. With no reliable reading, arbitrary singleton questions force all 16 profiles to stay distinct.
- **A question outside the state space.** A clean archive and one with a false 0–1 report can both decode to 0000. All four fresh observations agree. Even remembering all 16 profiles perfectly cannot answer whether that old report was wrong. Keep the historical evidence if auditing may matter.

## Verify locally

With Python 3.12 (standard library), Bash and Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_008/check.sh
python -m pytest tests/test_agpi_zero_008.py -q
```

[consolidate.py](consolidate.py) separates capture, consolidation, program selection and live reading. In the report, bit i of a cell mask selects profile i in lexicographic order. A goal mask uses bit i for that profile's answer. All 65,535 nonempty candidate groups were screened. The separate structural checker derives coverage using unordered splits and verifies the optimum certificates, timing and reversed-read counts. [Regression tests](../../tests/test_agpi_zero_008.py) include misleading cues and the outside-scope history collision.

[Anticipation.lean](Anticipation.lean) proves the lower bound, constructs a six-state universal policy, rules out recovery by replay of the expired summary, gives the early-read and no-read bounds and proves the outside-scope obstruction. The first Lean draft incorrectly handled constant questions on triples. The corrected construction uses a constant output, as the Python replay already did. Lean verifies the abstract construction. The two implementations may select different valid reads. All checks share an author. External reproduction is pending.
