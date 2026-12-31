# PARALLAX XIX — The Inheritance of Invisible Victories

Two towns inherit a flood barrier. Both needed it when it was built. Every generation renewed it. Neither town has flooded. In one town the threat persists. In the other the river has changed course.

**Chesterton’s fence at civilizational scale** poses two questions. Why did the builders put the barrier there? What would happen if we left it on standby today? A perfect answer to the first can leave the second open.

[Registration](../../../prereg/PRE-6839.yaml) · [Report](../../../results/RES-6839.yaml) · [Proofs](Inheritance.lean) · [Counts](counts.json) · [Replay](check.sh)

[PARALLAX XVIII](https://github.com/DeepNeuron/open-recursion/pull/449) asked when the evidence forces a verdict about a past rescue. Here a generation must also leave its successor enough information to repeat the inquiry. These are synthetic comparisons. No actual protection is withdrawn.

## When the evidence goes quiet

[Quiet.lean](Quiet.lean) separates two mechanisms. Successful protection suppresses observed damage. A rolling archive can then overwrite an older diagnostic with a succession of zeroes. In this example a founding mark records whether the hazard will persist. After *k* protected years the last *k* entries are identical in both towns. A reviewer with that record and the date cannot give the correct verdict in both. Preserve the original mark and this particular ambiguity disappears. Silence alone does not destroy an intact archive. The mark helps only because its interpretation remains valid.

Suppose renewal costs 1. Standby costs 0 without a hazard and 3 with one. If both towns are possible, renewal uniquely minimizes worst-case loss among the two actions. In the town where the threat has expired, it still costs one more than necessary. **A reason to renew under uncertainty is different from evidence that the hazard persists.** Change these losses and the recommendation can change.

## A bit that outlasts any fixed window of verdicts

Now let the hazard change. Every year a new custodian inherits one bit, runs one of two harmless tests, issues a verdict, then passes one bit onward. Both tests work while the barrier is in place. The custodian never sees the hidden regime.

| Regime | Lower-loss action | Possible next regimes |
| --- | --- | --- |
| A | Stand by | A, B |
| B | Stand by | A, C |
| C | Renew | A, D |
| D | Renew | B, C |

Start with A or C and bit 0. The rulebook is common knowledge and its storage is free. Only the changing message is charged.

| Inherited bit | Still possible | Test | If yes | If no |
| --- | --- | --- | --- | --- |
| 0 | A, B, C | Is it C? | Renew, send 1 | Stand by, send 0 |
| 1 | A, D | Is it A? | Stand by, send 0 | Renew, send 0 |

After a renewal in C the next regime is A or D. After a renewal in D it is B or C. The same verdict leads to different tests.

**Why even a very long verdict archive can fail.** Consider two equally long histories before the next transition.

- A, A, B, C ends in C. Tomorrow’s A or D requires the A test.
- C, D, C, D ends in D. Tomorrow’s B or C requires the C test.

Continue both histories along the C–D cycle for as many renewals as desired. They stay out of phase. The date and any fixed-length suffix of verdicts can agree, yet the required tests are opposite. Even if the person interpreting the reply subsequently sees the entire verdict history, a wrongly chosen test gives the same answer for two regimes requiring opposite actions within that history.

[Fence.lean](Fence.lean) proves the one-bit rule correct on every path and the window obstruction for every finite length. It also proves that **every** correct protocol must sometimes associate A with different messages. If A always had one code, the initial pair A,C and the successors A,B and A,D would all share it. Neither test separates B from D. The code records uncertainty about the situation. It need not identify the physical state.

The fixed-window result is a follow-up to the registered single-verdict comparison. It leaves open the use of unbounded histories, other tests and additional channels.

## What must survive each generation?

Associate each message with a set of possible regimes. There is an exact protocol with the given alphabet and transmission rule if and only if there is a family of sets satisfying three conditions.

1. One designated set contains every initial regime.
2. Each set has a test whose replies separate regimes needing different verdicts.
3. For each reply, one permitted outgoing message covers every successor of every compatible regime.

Overlaps and unused messages are allowed. To prove necessity, collect the states actually reached with each message. For sufficiency, choose the test, verdict and next message certified by the family, then induct on the number of handoffs. The transmission rule can require copying the verdict or leave the code unconstrained. See `protocol_iff_cover` in [Inheritance.lean](Inheritance.lean).

**A test can be right today and wrong for tomorrow.** In a separate example only C and D remain and both require renewal. C can lead to C or D, while D leads to A or B. The A test says no in both cases, leaving all four regimes possible next year. Neither available test can then separate B and D. The C test distinguishes two cases with the same current verdict and leaves a unanimous choice next year. See `Trap.today`, `wrong_audit` and `right_audit` in [Quiet.lean](Quiet.lean).

For unrestricted memory, start with all sets of regimes. Retain a set if some test separates today's verdicts and every reply leads to a set retained in the previous round. Its first elimination gives the first impossible review under optimal play. A stable family supplies a permanent protocol. For two tests, `forever_iff` proves that feasibility at every finite depth implies a permanent protocol, even for an infinite regime space. If neither test could support arbitrarily long reviews, the larger of their two finite failure depths would contradict feasibility at every depth.

## Exhaustive attack

For each regime choose any two distinct successors among four, independently of action and testing. Cross all 6⁴ tables with 21 unordered pairs of nonconstant binary tests up to complementation. Start in A or C. Each review uses exactly one test. The deterministic controller has no clock, separate first-round flag, uncharged transcript or direct access to the regime. A single incorrect verdict on any reachable path disqualifies it.

| Guarantee over 27,216 panels | Panels |
| --- | ---: |
| One symbol, no inherited information | 9,648 |
| Copy the last verdict, either initial bit | 10,658 |
| One unrestricted bit | 12,430 |
| One bit with disjoint sets of regimes | 9,756 |
| Unrestricted memory | 17,240 |

One bit succeeds where copying fails in **1,772** panels. In **2,674** panels a one-bit solution requires overlapping sets. Another **4,810** support indefinite review but need more than one bit. With unrestricted memory the numbers first failing at reviews 1 through 5 are 3,888, 3,564, 2,082, 412 and 30. The remaining 17,240 survive. These counts reflect the synthetic design alone.

[Replay.lean](Replay.lean) enumerates possible message sets and checks closure. [controllers.py](controllers.py) searches actual test choices and message updates, propagating reachable (message, regime) pairs until a conflicting verdict is required or no new pair appears. It infers outputs from these constraints. For unlimited memory the two methods use all supports versus a graph of reachable supports. They agreed on every row. The abstract results and named examples are kernel-checked. The enumeration, encoding and totals are computational cross-checks by the same author, pending independent reproduction.

## Reproduce

With Lean 4.19.0, Std and Python 3.12, from the repository root run

```sh
bash research/parallax/invisible_victories/check.sh
python -m pytest tests/test_parallax_invisible_victories.py -q
```

A replay row contains four successor masks, two test masks, success flags for one symbol, copying, two symbols and disjoint cells, then the first impossible review (zero for sustainable). Bits 0–3 represent A–D. The worked example has successor masks 3, 5, 9, 6 and test masks 1, 4.

## What the result leaves open

The protocol assumes an intact rulebook, faithful transmission, accurate nondestructive tests, stable dynamics and a specified loss ordering. It does not learn them, price the tests, model irreversible dismantling or settle which losses society should accept. In an actual archive, preserve the original threat model, the comparator including backups, the test procedure and its validity conditions, and what would count as evidence for retirement. A history of successful renewals alone cannot do all four jobs.
