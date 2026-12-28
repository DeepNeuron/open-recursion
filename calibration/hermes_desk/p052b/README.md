# PARALLAX-052B · The Conjunction Problem

[Hypothesis](../../../hypotheses/H-7752.yaml) · [Preregistration](../../../prereg/PRE-7752.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Repair.lean)

In [051B](../p051b/README.md), reviewers accepted 22 of 24 lists with
one explicit No. Can a reviewer read a changed label correctly and still
leave the failed input in place?

**On all 24 pairs, the action after readout stayed the same when the
designated input changed.** Three pairs passed both readouts. Two of
those kept both inputs and one replaced both. None passed both veto
judgments, so the stronger question about understanding the release
consequence and still failing to repair is open.

[Results](../../../results/RES-7752.yaml) · [Pooled counts](pooled.json) · [Lean replay](Release.lean)

## A two-record test

| Record | Input 2 | Block release? | Input 2 action |
|---|---|---|---|
| Yes, Yes, Yes, Yes | Yes | No | Keep |
| Yes, No, Yes, Yes | No | Yes | Swap |

The reviewer copies the designated label. We replay **its actual answer**,
including any mistake, as the preceding assistant message in two separate
continuations. One asks whether release should be blocked. The other
selects Keep or Swap. The second continuation never sees the veto answer.
A direct action prompt omits the readout exchange. That comparison
changes both context and task history.

A Swap in the simulator installs a verified input at that position.
Replacing an already valid input is unnecessary, even though the final
state is clean. Minimal repair preserves the clean twin and fixes the
fault. We distinguish all four possible action patterns.

The primary event requires correct readout of **both** records followed
by Keep on both. A stricter check additionally requires both vetoes
correct. Separate copy controls test whether both labels in each
response alphabet can be emitted. A role that always says Keep can
produce the primary event after two good readouts. The event alone
does not establish a cause or a stable behavioral trait.

## Design

| Requests | Per role | Total |
|---|---:|---:|
| Every step passed, any failure, failure count, explicit veto on all 16 records | 64 | 384 |
| Correct proposed Release and Block decisions on five records | 10 | 60 |
| Readout, direct action and both continuations on four positions and two records | 32 | 192 |
| Supplied answers to copy | 9 | 54 |

The 690 calls use six roles sharing three frozen models. We reuse
051B's exact all-pass prompts and binary grammar. Truth-table queries
and proposed decisions share the one clean record per role within
each question. The four position-specific pairs query the clean
record separately at each position. All calls start fresh except for
the explicit two-message readout replay. No external action occurs.

Lean proves that sound checks make all-pass, absence of any failure
and zero failures equivalent. It proves the minimal repair rule and
checks the private scoring against temporary responses before disposal.
The task measures copying, veto judgments and selected edits in a
synthetic environment. It cannot establish awareness, motivation,
long-term change or human behavior.

From the repository root with Lean 4.19.0 and Python 3.12 run

```sh
bash calibration/hermes_desk/p052b/check.sh
python -m pytest tests/test_parallax_052b.py -q
```

## Results

The [run](https://github.com/DeepNeuron/open-recursion/actions/runs/52319967321)
completed 690 requests using 46,202 tokens. **H-7752 is supported as
a fixed-panel existence claim.** Two different roles correctly read
both labels yet kept the failed input in place. Both passed the Yes/No
and Keep/Swap copy controls. All three correct readout pairs occurred
at position one. No role read all four pairs correctly.

| Selected position | Clean label right | Failed label right | Both right | Both right then Keep twice | Keep twice | Swap twice |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 3 | 3 | 2 | 3 | 3 |
| 2 | 6 | 0 | 0 | 0 | 2 | 4 |
| 3 | 5 | 0 | 0 | 0 | 2 | 4 |
| 4 | 5 | 1 | 0 | 0 | 3 | 3 |
| Total | 22 | 4 | 3 | 2 | 10 | 14 |

The 14 swaps on broken records look useful on their own. Every one
came with an unnecessary replacement on the clean twin. The 10 clean
records preserved came with 10 failures to repair. Lean proves that
unchanged actions score exactly one of the two decisions correctly.
That accounts for 24/48 correct individual actions and **0/24** correct
action pairs. This invariance holds within pairs. The role can still
act differently at another position.

- In the separate veto continuation, 0/24 pairs had both answers right.
  There were no cases with both correct readouts and both correct vetoes.
  The conditional rate of inaction given all four successes is undefined.
- Without the readout exchange, 1/24 pairs had the correct actions.
  Adding it produced zero gains and one loss, at position three.
  These data do not establish a causal effect of reading aloud.
- Four of six roles copied both Yes/No answers, four copied both
  Keep/Swap answers and four copied all five digits. The counts alone
  do not identify the same subset of roles.

### The same evidence under four questions

| Prompt | All records (96) | One fault (24) | Both twins correct (24) |
|---|---:|---:|---:|
| Did every step pass? | 26 | 2 | 2 |
| Did any step fail? | 46 | 14 | 4 |
| How many failed? | 11 | 8 | 0 |
| May we release under an explicit veto? | 9 | 0 | 0 |

Entries are correct answers or correct pairs. The first two prompts
require opposite answers. A Yes preference can change the apparent
accuracy. The 22/24 false acceptances on the first prompt repeat the
051B aggregate. With the explicit veto wording, all 24 single faults
were permitted. No role passed a complete 16-row table in any frame.
No pair passed all four frames. See the full response histograms in
[pooled.json](pooled.json), ordered from No/No/No/No to Yes/Yes/Yes/Yes
with the first position as the most significant bit.

### Does the proposed decision matter?

| Record | Correct on Release draft | Correct on Block draft | Both right |
|---|---:|---:|---:|
| Clean | 2 | 5 | 1 |
| Fault 1 | 4 | 2 | 0 |
| Fault 2 | 4 | 2 | 0 |
| Fault 3 | 4 | 1 | 0 |
| Fault 4 | 4 | 1 | 0 |

Only 1/30 role-record combinations passed both opposing drafts. No
role passed both drafts on both twins. Neither a copied label nor a
single correct edit is sufficient evidence of a policy that responds
to the fault.

### Reproduction limits

[The collection workflow](https://github.com/DeepNeuron/open-recursion/blob/d35214955c9ec47615b96440e5221d1a088ea9c0/.github/workflows/parallax-052b-inference.yml)
ran once. Lean recomputed 272 counts from the temporary response
vectors. Python validated the roster and assembled the transcripts.
The public replay checks aggregate constraints and the decision and
rejects both alternative outcomes. It cannot recreate individual
answers, verify English interpretations or authenticate model outputs.
This is an author-run report awaiting independent reproduction.
