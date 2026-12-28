# PARALLAX-052B · The Conjunction Problem

[Hypothesis](../../../hypotheses/H-7752.yaml) · [Preregistration](../../../prereg/PRE-7752.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Repair.lean)

In [051B](../p051b/README.md), reviewers accepted 22 of 24 lists with
one explicit No. Can a reviewer read a changed label correctly and still
leave the failed input in place?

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
