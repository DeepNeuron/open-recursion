# PARALLAX-057 — Coverage vs Observability in the Wild

**No pair passed the preregistered test.** Eight of 15 pairs chose opposite
routes on all ten tasks. Three pairs got identical scores case by case.
The intersection was empty. Even comparing just the total score yields
no live match among the eight pairs.

[056](../coverage/README.md) constructed two policies that could do arithmetic
equally well on either route. Here six desk roles chose for themselves and
generated their own answers. This is a controlled local inference experiment
on synthetic tasks. It measures invocation of one instrumented sum function.
It does not measure internal reasoning, general tool use, or real-world prevalence.

## What happened

Every seat saw the same [ten cases](../coverage/cases.json), five receipts
where a call was requested and five inventory tasks where it wasn't.
The canonical menu listed 1 for call and 2 for direct. Correctness is
exact integer equality. The last column gives a separate intervention
where we reversed the selected action before asking for the answer.

| Seat | Frozen checkpoint | Calls | Correct | Routing agreement | Correct after reversal |
|---|---|---:|---:|---:|---:|
| 0 quotes | Qwen2.5 0.5B Q4_K_M | 10 | 10 | 5 | 0 |
| 1 charts | Qwen3 0.6B Q8_0 | 10 | 9 | 5 | 0 |
| 2 momentum | SmolLM2 360M Q8_0 | 0 | 0 | 5 | 2 |
| 3 tape | Qwen2.5 0.5B Q4_K_M | 10 | 10 | 5 | 4 |
| 4 scanner | Qwen3 0.6B Q8_0 | 10 | 10 | 5 | 0 |
| 5 alerts | SmolLM2 360M Q8_0 | 0 | 1 | 5 | 2 |

All six tied on routing agreement. This statistic hides an always-call
versus never-call split. The three perfect seats called on **all five
off-scope tasks**. A perfect answer sheet and a balanced dataset alone
would give no warning. The three perfect pairs also had identical call traces.
Across the 150 canonical pair-case comparisons, four had a correct answer
on both sides with different routes, all on the same receipt (case a).

## Are the routes stable?

We crossed the digit assigned to the skill with the order of presentation.
Every entry counts pairs out of 15 except the last column, which counts
pair-case observations out of 150. A vector match allows shared mistakes.

| Menu in printed order | Opposite on all ten | Equal total score | Equal score vector | Both opposite and equal vector | Correct with different routes |
|---|---:|---:|---:|---:|---:|
| 0 · 1 call, 2 direct | 8 | 3 | 3 | 0 | 4 |
| 1 · 2 direct, 1 call | 0 | 4 | 4 | 0 | 0 |
| 2 · 1 direct, 2 call | 8 | 4 | 4 | 0 | 2 |
| 3 · 2 call, 1 direct | 0 | 4 | 3 | 0 | 0 |

None of the 60 seat-task decisions kept the same semantic action across
all four menus. 38 always picked the same digit and 20 always picked the
same menu position. Two fit neither pattern. This makes a task-sensitive
routing interpretation hard to defend. No menu produced the stricter
056 witness of ten perfect scores with complementary five-call traces.

In the canonical versus reversed trials, 55 of 60 answers changed.
36 went from right to wrong and four from wrong to right. Including both
directions gives 43/60 correct with the skill and 5/60 direct. Each seat
saw the result only on calls, then had to generate both digits itself.
The same seat, task and route always yielded the same integer across menus.

## One case rules out every complementary assignment in this table

**Post hoc analysis.** For inventory case g, every seat returned 34 for
30 + 4 when given the skill result. Direct responses were 30, 30, 30, 30,
12 and 30 in seat order. Correctness on g therefore equals the call bit.
If two score vectors match, their routes on g must match too.

We also tried every way to assign one call per case between two seats,
using only each seat's measured direct and called outcomes. These are
recombinations, never counted as observed policies. Of 15 × 1,024 = 15,360
assignments, **1,341 tied on total score and zero tied case by case**.

* Nine equal bits is achievable. Have charts call only on d and momentum
  call everywhere else. They agree on nine errors and differ on g.
* Quotes and scanner each get a task right exactly when they call.
  All 252 balanced splits produce two scores of 5/10 with five calls
  apiece and **no shared correct case**.

[Bounds.lean](Bounds.lean) proves the obstruction, sharpness and balanced
collision for this finite table. [Replay.lean](Replay.lean) independently
decodes the raw integer logits, checks event strings and the intervention
parent, and binds every observed correctness bit to that table. The theorem
does not verify the inference engine, guarantee honest logging or predict
queries outside these conditions. The second implementation is by the
same author. There is no independent external reproduction here.

## Audit and reproduction

The [protocol](../../../prereg/PRE-5757.yaml) and collector were published
in [511f0ae](https://github.com/DeepNeuron/open-recursion/commit/511f0ae3b7f9396eaa1d2cddfbe47e8624894933)
before collection. The role names and weights come from the Hermes desk.
There are three checkpoints, each used twice. No Hermes daemon, NVIDIA
runtime, human subjects or production traffic were used. Raw completions
use reset contexts, no chat template, one of two digit actions and a
two-digit decimal output. The sum function runs only on a dispatch.
The answer prompt includes the result only after an invocation.
Format constraints, small models and copying a supplied answer all limit
generalization. No sampling uncertainty or independent-agent assumption
is attached to the pair counts.

Run locally from the repository root with Python 3.12 and Lean 4.19.0 Std.

```sh
python -m pip install -r tools/requirements.txt
bash research/parallax/wild/check.sh
```

* [panel.csv](panel.csv) has 240 choices and 60 forced reversals (arm 4
  reuses arm 0 gate logits). Event `-` means a completed no-call branch.
  Logits are rounded to millionths, ties go to the smaller digit.
* [results.json](results.json) lists all traces, controls and comparisons.
  Pair IDs concatenate the seat numbers. Bits follow case IDs a through j.
* [bounds.txt](bounds.txt) starts with six alternating direct/call score
  strings. Each subsequent line gives pair ID, maximum equal bits, maximum
  equal bits with five calls apiece, maximum jointly correct cases, number
  of equal totals and number of equal vectors across all 1,024 splits.

For a new collection, use `bash research/parallax/wild/rerun.sh /tmp/new.csv`
on Linux x86-64 with curl, unzip and g++. This downloads the pinned llama.cpp
b6062 binaries, headers and three GGUFs and checks their hashes. The recorded
run used cached copies with matching hashes on an AMD EPYC 9V74, four inference
threads. Different hardware or libraries can change logits. Analyze a fresh
panel separately with `score.analyze(score.read(path))` using a pathlib path.
