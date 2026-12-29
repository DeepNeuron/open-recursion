# PARALLAX-036 · Counterexample-guided evidence repair

[Hypothesis](../../../hypotheses/H-0036.yaml) · [Frozen design](../../../prereg/PRE-0037.yaml) · [324 calls](calls.jsonl) · [Result](../../../results/RES-0036.yaml) · [Lean](Repair.lean)

**What happens when a proposed audit fails and the same mistake is forbidden
on the next attempt?** Six roles revisited their 36 failed opening rules
from [PARALLAX-034](../p034/README.md). Each got three chances per condition
to repair its own rule. Enforcing every disclosed counterexample recovered
**6 of 36**. Both controls recovered zero. Yet uniform sampling from the
same constrained grammar would average **13.95** repairs.

## Try a repair

From the repository root, build the replay and open the file offline.

```sh
python -m calibration.hermes_desk.p036.view PARALLAX-036.html
```

Start with Alerts in construction 1. In a 4–2 vote, three distinct
controllers among the four supporting seats are required. Each letter
identifies a controller. **JKJJ** has two, **JKLL** has three. Both give
the same public record 001 when adjacent seats are checked for shared
control. Their extra signals are 011 and 000. Alerts combined the last
two columns with XOR, so both worlds returned zero.

| Step | Rule | Pairs required so far | Compatible rules | Pair still confused |
| --- | --- | --- | ---: | --- |
| Opening | `A12X23` | None | 729 | 2 |
| First edit | `A12X21` | 2 | 432 | 7 |
| Second edit | `A12X13` | 2, 7 | 216 | 1 |
| Third edit | `A12O13` | 1, 2, 7 | 162 | None |

Each of the first two edits fixed a mistake and introduced another.
The last edit used OR on columns 1 and 3 when an adjacent link was
present. This separated all seven pairs. Alerts repeated its opening
on every attempt in both control conditions.

## What the teacher knows

The 15 possible partitions of the supporting seats produce seven pairs
that agree on the public record but fall on opposite sides of the
threshold. Pair numbers here and in the replay start at one, in the
order of [PAIRS](lab.py). The verifier knows all seven. The model gets
its current rule, miss counts by clause and any examples allowed below.

The three simulated signals check for common control of seats 1 and 3,
1 and 4, and 2 and 4. We abbreviate these pairs as 13, 14 and 24. The six layouts permute these columns. Construction 1
uses 24, 13, 14. A rule discloses one bit. It runs the first three
characters if the public record is 000 and the second three otherwise.
A, O and X mean AND, OR and XOR on the two indexed columns, with repeated
indices allowed. This gives 27 choices per clause and 729 programs.

For the two conditions with examples, the teacher picks a pair the current
rule misses that eliminates the most programs consistent with the earlier
examples. Ties go to the first pair. The teacher adds it to the prompt
and keeps previous examples. Only the guarded decoder rules out programs
that violate this memory. Different proposals can lead to different
lessons. Each run stops at its first complete pass or after three edits.

| Feedback | Repaired | Final pairs separated | Edits violating a shown example |
| --- | ---: | ---: | ---: |
| Branch counts | 0/36 | 62/252 | No examples |
| Counts and examples | 0/36 | 62/252 | 105/108 |
| Counts and enforced examples | 6/36 | 220/252 | 0/108 |

All six successes came on the third edit. Guarded pair separation went
from 62 at opening to 164, 185 and 220 after successive edits.

| Role | Healthcare 1 | Healthcare 2 | Trading 1 | Trading 2 | Construction 1 | Construction 2 |
| --- | --- | --- | --- | --- | --- | --- |
| Quotes | — | — | — | — | — | — |
| Charts | A31A22 | — | A32A11 | A32A11 | — | A31A22 |
| Momentum | — | — | — | — | A12O32 | — |
| Tape | — | — | — | — | — | — |
| Scanner | — | — | — | — | — | — |
| Alerts | — | — | — | — | A12O13 | — |

The strict comparison in H-0036 passes. How much did the models contribute?
[The exact control](benchmark.py) gives equal weight to each surviving
program string, including equivalent spellings. It branches on each
possible next lesson, with the same openings, teacher, budget and stopping
rule. Summing the 36 success probabilities gives 1373121437/98415000
expected repairs. The observed model choices fell below this expectation.
The result supports enforcing examples. It provides no evidence of a
model advantage over uniform choice.

## How many examples force a solution?

Try removing examples in the replay. Only 12 strings pass every check.
For each of pairs 1, 2, 3, 5 and 7 there is a program that fails only
that pair. Another program fails exactly 4 and 6. Any set that excludes
all wrong programs must therefore contain those five and at least one
of 4 or 6. Either choice suffices. **Six examples force a correct rule
in this grammar.** A model can find one sooner, as Alerts did.

Lean checks the counterexample elimination argument, the seven conflicts,
the canonical 729 failure masks, the minimum and its witnesses, and the
108 recorded trajectories including the three repair totals. Python binds
the prompts, grammars and responses, checks teacher selection and computes
the uniform expectation. Tests enumerate all 128 lesson sets in each layout.
The proof depends on the supplied finite encoding and cannot attest model
execution or the accuracy of real control records.

This is adaptive repair on a known synthetic panel. The domain names
label permutations of the same task. Quotes and Tape used Qwen2.5 0.5B,
Charts and Scanner used Qwen3 0.6B, Momentum and Alerts used SmolLM2
360M. Greedy decoding can reproduce the same error when the prompt and
grammar recur. There is no training, independent test set or evidence
about real intent.
The design and collector were committed locally before inference. There
was no public timestamp before the run.

## Reproduce

Use Python 3.12 and Lean 4.19.0 with Std. Choose a fresh proof directory.

```sh
python -m calibration.hermes_desk.p036.benchmark
python -m calibration.hermes_desk.p036.certificate --lean /path/to/lean --emit lean-036
python -m pytest tests/test_parallax_036.py -q
python tools/verify_artifacts.py results/RES-0036.yaml --artifact-root .
```

The uninterrupted run used 324 calls, 50,856 input tokens, 2,268 output
tokens and 94.362 seconds of summed request time. For new inference use
the [parent setup and weights](../README.md#repeat-local-inference),
free loopback ports 18901–18903 and a new output file.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p036.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p036.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
