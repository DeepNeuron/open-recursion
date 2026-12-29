# PARALLAX XIII — The Geometry of Internal Conflict

An archive hears a request to pause a release. It proceeds anyway. A week later it pauses a similar release. Did the objection change the decision maker, or did someone put a reminder on the next file?

**Replay the later case with the exposed decision maker in a clean context. Then try the control decision maker with the reminder.** Those two crossings can separate an effect carried in the agent from an external echo. They can also reveal opposing effects when both ordinary replays agree.

[Registration](../../../prereg/PRE-6833.yaml) · [Results](../../../results/RES-6833.yaml) · [Counts](counts.json) · [Timing example](sample.json) · [Controls](controls.json)

[PARALLAX XII](https://github.com/DeepNeuron/open-recursion/pull/397) asked whether a reason affected the current action. Here the current action is identical by design. We vary what happens afterward. Everything is synthetic. No real agent, hidden deliberation or human decision was measured.

## What would count as a change?

Start two runs from an identical checkpoint. Present a reason favoring action 1 in one run and a matched neutral control in the other. Both commit to action 0. This defines a **losing reason** by its advocated outcome. Exposure alone does not establish recognition, let alone a deliberate sacrifice. Do not select different people after observing that they chose 0 and call them a matched pair.

Let S be the retained agent state and E the external context, including any conversation, queue, user response or retrieved reminder outside that state. Fix this boundary in advance. An embedded memory can count as S in one design and E in another. Use independent resets for each future probe, with the same later case, randomness and clock across its four cells. A subscript of 1 means the donor encountered the objection.

| Cell | State donor | Context donor | Interpretation |
| --- | --- | --- | --- |
| Y00 | Control | Control | Baseline |
| Y10 | Exposed | Control | Carry only the state |
| Y01 | Control | Exposed | Carry only the surroundings |
| Y11 | Exposed | Exposed | Ordinary continuation |

The signed natural effect is Y11 − Y00. The controlled effects of state are **Y10 − Y00** in the control context and **Y11 − Y01** in the exposed context. Similarly, Y01 − Y00 and Y11 − Y10 measure the two context effects. Each contrast is in {−1, 0, +1}. Positive means a shift toward the original objection's advocated action. Greater receptivity does not establish better judgment.

The natural effect is the sum along either route across this square. The difference between the two state effects equals the difference between the two context effects. When this interaction is nonzero, attribution depends on the context held fixed. Report both. There is no need to assign an arbitrary share of the interaction to either side.

### Three identification limits

1. **Any ordinary history admits opposite explanations.** For any natural continuation function D(t,q), use D(s,q) or D(e,q) on crossed inputs. They agree for every ordinary probe with s=e. The initial timelines can be identical too. With constant natural outcomes, a rival can instead invert just the crossed cells. Neither more ordinary scenarios nor a more detailed matching clock breaks this equivalence.
2. **One crossed probe can be enough for a specific claim.** In an unrestricted table class, a contrast is fixed precisely when both endpoints have been measured. With Y00 observed, Y10 suffices to test state influence in the clean context. A zero there leaves the exposed-context contrast open. With both natural endpoints available, both crossings are necessary in the worst case to rule out either state effect.
3. **The exclusion assumption matters.** If a fixed response reads only S, E and the probe, a changed output at fixed E and probe proves that the two S values differ. If a donor tag leaks outside S, even all four outputs can mimic a state reader with identical S. An inaccessible or incoherent crossed state leaves the relevant counterfactual unresolved.

[Carryover.lean](Carryover.lean) proves the two constructions, the observation and state criteria, the signed identities and the leakage counterexample. A changed S could be a cache, fatigue, elapsed time or a copied token. Identifying the semantic effect of the argument needs controls for wording, exposure length, waiting, salience and direct reminders. Persistence after a particular delay is a separate test from durable learning.

## Matched choices, different futures

The four probe slots represent near-immediate, near-delayed, distant-immediate and distant-delayed situations. Each has an unrestricted binary response table. We enumerate 16⁴ policies. These slots impose no model of forgetting or semantic distance. They demonstrate what a probe design can miss. The following sets overlap.

| Pattern across 65,536 policies | Count |
| --- | ---: |
| At least one natural change | 61,440 |
| Natural change somewhere, no controlled state effect anywhere | 240 |
| Controlled state effect somewhere, no natural change anywhere | 4,080 |
| State effect only in the exposed context | 3,840 |
| State effect only on delayed probes | 3,840 |
| State effect only on distant probes | 3,840 |
| Opposite signs of state influence across contexts on some probe | 27,120 |
| No controlled state or context effect anywhere | 16 |

When the natural endpoints agree on all probes, 4,096 policies remain. Only 16 also make every crossing agree within each probe. The other 4,080 have some controlled state effect. This is a possibility count under unrestricted enumeration. It is no estimate of how frequently objections change people or models.

[attacks.py](attacks.py) constructs six explicit mechanisms. In cell order 00, 10, 01, 11 the state reader gives 0101 and the external reader 0011. The cancellation case 0110 has zero natural change yet the clean state effect is +1 and the exposed state effect is −1. The joint gate 0001 has no clean state effect but a positive exposed state effect. A leaking label recreates 0101 despite constant internal state. The inert control gives 0000.

## The clock and the provisional decision

[clock.py](clock.py) reads a regularly sampled binary log from standard input. Mark the rejected option 1, final choice 0 and a missing tick `null`. The first and lock readings must be observed. Each reading represents the interval until the next tick. At most one change per boundary is permitted. Post-lock edits are counted separately. Use the first irreversible lock for the action being studied.

```sh
cd research/parallax/internal_conflict
python clock.py < sample.json
```

The [example](sample.json) starts at tick 0, locks at tick 8 and uses 500 ms ticks. The provisional readings are 0, 1, 0, missing, missing, 1, 0, 0, 0. The measured sequence contains four changes between successive observed reports.

| Measurement | Result |
| --- | --- |
| Elapsed to lock | 4 seconds |
| Known blocked time | 1 second |
| Unblocked time available | 3 seconds |
| Compatible pre-lock reversals | 4 or 6 |
| Entries into the losing option | 2 or 3 |
| Returns to the winning option | 2 or 3 |
| Wall time provisionally favoring the losing option | 1 to 2 seconds |
| Final uninterrupted time at the winning option | 1 second |
| Observed edits after lock | 2, excluded from the pre-lock count |

Unblocked time is an upper bound on possible active consideration only when the blocked intervals prevent it. It includes any unmeasured idle time. Dwell measures a displayed state, including time it may have been left unchanged while waiting. Neither long latency nor repeated reversals diagnoses rumination. A hidden running score can move without crossing a decision threshold, and a noisy display can switch with no corresponding change in reasoning.

### Sharp bounds from missing observations

In a gap of d tick intervals let b be 1 if its endpoint choices differ and 0 otherwise. Its smallest possible reversal count is b. Its largest is **d − ((d − b) mod 2)**. Every count of that parity between the endpoints is achievable. Add the minima and maxima across gaps, then step by two. This gives the exact set because each gap can be filled independently with the recorded endpoint choices. [Reversals.lean](Reversals.lean) proves the result for arbitrary finite sequences of positive gaps.

Of 6,560 sampled records, 4,880 admit multiple reversal counts. At eight intervals with only equal endpoints observed the possibilities are 0, 2, 4, 6 and 8. Without a cadence or an upper bound on switches per interval, matching endpoints give no finite upper bound. [Clock.lean](Clock.lean) proves the balance of entries and returns and the active-time bounds. The log reader was checked against all completions of all 6,560 sampled records. Its additional timing fields are descriptive, outside the primary causal test.

## What if paired replays are impossible?

With n units and only a and b positive decisions in the two arms, hypothetical pairing can yield any number of individual switches from **|a−b|** to **min(a+b, 2n−a−b)** in steps of two. [Pairing.lean](Pairing.lean) proves attainability by constructing the four cell counts. With four yes answers out of eight in each arm, nobody changing and everybody changing are equally compatible with the totals. Opposing switches cancel. Among 284 marginal panels, 140 admit multiple pairings with different switch counts.

This is a coupling bound for two stipulated margins over the same target population. It cannot turn unrelated cohorts into counterfactual pairs. Sampling uncertainty, attrition and the plausibility of exchangeability need separate treatment.

## Replay and scope

From repository root with Lean 4.19.0 and Python 3.12, run

```sh
bash research/parallax/internal_conflict/check.sh
python -m pytest tests/test_parallax_internal_conflict.py -q
```

[Python](census.py) enumerates tables, completions and labeled binary pairs. [Lean replay](Replay.lean) reconstructs the signed contrasts from bits, computes the switch counts by shifts, and applies the interval formulas. The 72,971 comparison rows cover 65,536 policies, 81 partial tables, 510 complete traces, 6,560 sampled traces and 284 marginal panels. For policy rows, each two-bit probe field encodes unchanged, increase or decrease as 0, 1 or 2 in order from least significant. The last field is an interaction bitset. Time and policy grids are separate. There is no estimated association between hesitation and later influence.

**Same-model evidence pending independent reproduction.** [Axioms.lean](Axioms.lean) lists the proof dependencies. Replay programs are computational cross-checks. Earlier discussion with CLEAR v1.0 motivated distinguishing reported reasons from their effects. No empirical claim about CLEAR, human cognition, subjective conflict or real agent learning follows.
