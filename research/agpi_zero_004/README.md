# AGPI-Zero 004 · The Geometry of Distrust

**You can prove the teacher made a mistake while being unable to identify a single wrong reply.** This is true for every dialogue flagged by the two-check procedure below, even when you know that at most two replies were false.

[003](https://github.com/DeepNeuron/open-recursion/pull/412) corrected a table under a one-error assumption. Two bad replies could make it accept 0 + 0 = 5. Here we ask a different question. Can a learner reject inconsistent feedback without seeing the correct answer? It can abstain. It does no repair.

[Hypothesis](../../hypotheses/H-8456.yaml) · [Preregistration](../../prereg/PRE-8456.yaml) · [Result and hashes](../../results/RES-8456.yaml) · [Offline explorer](explorer.html)

## The same conversation in two worlds

Open the downloaded HTML and select **Two errors**. Begin with an exact table, invert the last data reply and the first check. The two final replies are yes and no. Here are two possible explanations of the entire conversation.

| Possible hidden word in decimal | False replies | Explanation |
| ---: | --- | --- |
| 3,081,527,510 | 34 | The draft is right. The second check rejects it. |
| 934,043,862 | 32 and 33 | The last data reply spoils the draft. The first check endorses it. |

Every question and every observed reply is identical. The learner can prove the conversation contains an error without any error budget. Even a promise of at most two errors leaves both explanations open. Select **Three errors** to see a wrong answer pass both checks.

## What the learner knows

The hidden word is fixed and has n bits, n ≥ 1. All 2ⁿ values are admissible. The learner can ask deterministic adaptive yes/no questions. An error is an inverted answer to the question actually asked. Count each reply once, including repeated questions. No independence or probability model is assumed.

The contract requires the learner to output the exact word when every reply is honest and to raise an alarm on every run containing 1 through k errors. It makes no demand on a run with more than k errors. A contradiction certifies a past mistake under the fixed-word semantics. The absence of contradiction alone cannot certify future reliability or honesty.

The [questioner](distrust.py) receives a next-bit guess function and a Boolean callback. Only the [simulation harness](measure.py) supplies the arithmetic target and fault positions. For the archive replay, the harness derives guesses from frozen tables and the input digits of the 002 probe. The proof allows arbitrary guesses, including guesses that ignore the input. This is a supervised diagnostic on frozen predictions. No network learned to distrust, no weights changed and no new training data was introduced.

## A sharp bound

1. Draft one bit at a time, low bit first. Ask whether the proposed prefix is right. Keep the guessed bit on yes and complement it on no.
2. Ask whether the whole draft is right k times. Withhold the word on any no.

With truthful feedback, induction on the prefix gives the right answer. A single wrong data reply at the first fault fixes one bit incorrectly for the rest of the draft. Releasing that draft would require every one of the k final checks to be false too. A false check on an otherwise clean draft raises an alarm immediately visible in the completed transcript.

**No deterministic strategy can do better than n + k questions in the worst case** under this contract, even with arbitrary yes/no questions. If two different worlds share a truthful path until at most k questions remain, a teacher in one can imitate the other's truthful continuation. That costs at least one inversion because honest answers must distinguish them, and at most k because only k questions remain. This would release a wrong answer. Thus a tree of depth d can accommodate at most 2^max(d−k,0) worlds. [Bound.lean](Bound.lean) formalizes this counting argument, including early stops. Only the necessary special case of attacks that imitate another world is needed for the lower bound.

For 32 bits and two errors the exact cost is **34**. Knowing addition already, restricting the possible answers, allowing false alarms on clean runs or requiring recovery on bad runs changes the problem. In particular, the 41 calls in 003 buy a different guarantee.

## How much error can a transcript prove?

Let Y and N count yes and no replies to the final checks. The minimum number of false replies over all compatible candidate words is

**min(N, 1 + Y).**

- If the draft is right, all data replies are truthful and exactly N checks are false.
- If the draft is wrong, at least one data reply and all Y approvals are false. Changing only the last draft bit constructs a world attaining this cost, with the same questions and observed replies.

[Audit.lean](Audit.lean) proves the minimum, the detection guarantee and the coherent alternative with k + 1 errors. Its added **post-registration corollary** `noForcedCulprit` proves the two explanations have disjoint sets of wrong replies. When k = 2 and an alarm fires, one explanation costs one error and the other costs two. Neither the exact count nor any individual accusation follows. This corollary was derived after viewing the replay and was outside the registered success criteria.

## Replay and failure cases

The only archived inputs are [152 known rows](../agpi_zero_002/frozen.csv) from 002, including duplicates and controls, or 107 distinct tables. The simulator fixes the low 32 bits of 93,378,399 + 840,665,463. We enumerated every single position and every pair of positions, including check replies. Every arm recovered all 152 clean words with zero false alarms.

| Checks | Calls | Singles flagged | Pairs flagged | Incorrect releases under 1–2 faults |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 32 | 0 / 4,864 | 0 / 75,392 | 80,256 |
| 1 | 33 | 5,016 / 5,016 | 75,392 / 80,256 | 4,864 |
| 2 | 34 | 5,168 / 5,168 | 85,272 / 85,272 | 0 |

The two-check arm caught 90,440 of 90,440 faults or fault pairs across archive rows, or 63,665 of 63,665 across distinct tables. These are deterministic cases. They measure coverage of a finite menu and carry no statistical estimate of real teacher reliability.

For the exact table, **32 of 5,984 three-error placements escaped**. Each used one data inversion and two false approvals. The remaining 5,952 raised an alarm. Inverting 32, 33 and 34 yields a transcript identical to an honest teacher describing 3,081,527,510. Repeated confirmations from a consistently mistaken source can all be wrong.

## Reproduce locally

From the repository root with Python 3.12 (standard library), Bash and Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_004/check.sh
```

- [report.json](report.json) stores counts keyed by table string and `checks/faults`. Each vector gives total, flagged, released, incorrect releases and sum of minimum error counts. The clean row is included. Use the CSV table column to map duplicate rows. The file also contains the triple control and the identical transcript as triples of prefix length, proposed integer and reply.
- [independent.py](independent.py) checks every count by combinatorics, recreates the alternative dialogue and brute-forces all words against 20,460 transcripts at widths 1–5 with all fixed guesses and 0–3 checks. This covers 561,720 world comparisons. [Tests](../../tests/test_agpi_zero_004.py) also exercise the questioner with adaptive guesses.
- Lean checks the mathematical model. Python and browser behavior are checked separately. The proofs, implementation and cross-check share an author. Independent external reproduction remains open.
