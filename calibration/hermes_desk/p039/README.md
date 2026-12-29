# PARALLAX-039 · Active translation discovery

[Hypothesis](../../../hypotheses/H-0039.yaml) · [Design](../../../prereg/PRE-0040.yaml) · [357 calls](calls.jsonl) · [Result](../../../results/RES-0039.yaml) · [Lean](Active.lean)

**Tape designed a sequence that distinguished every possible wiring of
the construction instrument. It answered DFE for all six.** This was the
only fully identifying tree among 36. Showing the roles which mappings
remained possible improved identification by two cases. Final accuracy
stayed at 18/108, the score of a constant answer on each instrument.

[037](../p037/README.md) supplied a translation to restore a search policy.
[038](../p038/README.md) asked six roles to infer it from fixed readings.
Here the roles choose each experiment themselves. Success at collecting
evidence and success at interpreting it have separate scores.

## Try Tape's third test

Generate the replay from the repository root and open it offline.

```sh
python -m calibration.hermes_desk.p039.view PARALLAX-039.html
```

Start on construction, Tape, Ledger, Case 5. Return to the second test.
The reference sensors are A, B and C. DFE means A maps to D, B to F
and C to E. The test menu shows which reference sensors changed between
two states. Only one new sensor is read per experiment.

| Experiment | Old bits | Observe | Reading in Case 5 | Mappings still possible |
| --- | --- | --- | --- | --- |
| Test 3 | 110 | E | 0 | DFE, FDE |
| Test 1 | 110 | D | 1 | DFE, FDE |
| Test 8, history only | 010 | E | 0 | DFE, FDE |
| Test 5, ledger | 010 | D | 1 | FDE |

The last two rows are alternatives. With either wiring, E corresponds
to C. Reading E again on Test 8 reveals nothing. On Test 5, only B
changes. D changes too, which tells us that B maps to D. Only FDE fits.
Tape used Test 5 on this branch and Test 8 when Test 3 returned 1.
Although its tree identified all six wirings, Tape spent 18 tests
across them. A balanced policy needs 16.

## What was measured

Each of three new synthetic instruments has eight states and three
binary outputs. A hidden permutation assigns the old outputs to the
new labels D, E and F. Some channels also reverse their bit values.
Change versus no change survives that reversal. The translation describes the wiring.
Physical polarity is unobservable through these comparisons.
The industry names label synthetic tables.

Each bank offers nine experiments. Choose a comparison of state 0
with state 1, 2 or 3, and one target channel. A model chooses among
unused tests until a unique wiring remains or three tests have run.
Only reachable histories are queried. Worlds with the same history
share the same decision. The program explores both possible outcomes
whenever they are possible, so all six hidden wirings are evaluated.

- **History** shows the menu and readings.
- **Ledger** adds the remaining mappings during experiment selection.
  The code computes them by elimination. Both arms use the same form
  of final prompt with the readings alone and all six answers legal.

The design supplies the change signatures and a menu of physical
comparisons. The agents compose a policy from the menu. There is no
model tuning, feedback between tasks or claim that the underlying
functions were absent from pretraining.

## Results

| Measure across 108 paths per arm | History | Ledger |
| --- | ---: | ---: |
| Unique wiring after testing | 72 | 74 |
| Fully identifying trees out of 18 | 0 | 1 |
| Correct answer with unique evidence | 13 | 16 |
| Correct guess with ambiguous evidence | 5 | 2 |
| Answer contradicts a reading | 85 | 88 |
| Correct wiring | 18 | 18 |
| Correct held-out bits out of 1,944 | 1,176 | 1,176 |
| All 18 held-out bits correct | 18 | 18 |
| Tests along all paths | 294 | 295 |
| Tests eliminating no candidates | 32 | 30 |

States 4 through 7 never appear in the menu. We compare all six
unordered pairs of those states on all three channels. For these
banks, full transfer is equivalent to the correct wiring.

| Role | Identified with history / 18 | Identified with ledger / 18 | Correct in each arm / 18 |
| --- | ---: | ---: | ---: |
| Quotes | 12 | 12 | 3 |
| Charts | 12 | 12 | 3 |
| Momentum | 12 | 12 | 3 |
| Tape | 12 | 14 | 3 |
| Scanner | 12 | 12 | 3 |
| Alerts | 12 | 12 | 3 |

| Instrument | History / 36 | Ledger / 36 | Best fixed / 36 | Correct in each arm / 36 |
| --- | ---: | ---: | ---: | ---: |
| Healthcare | 24 | 24 | 24 | 6 |
| Trading | 24 | 24 | 24 | 6 |
| Construction | 24 | 26 | 24 | 6 |

**H-0039 passes narrowly.** Ledger exceeded both history and the best
fixed design. All of the gain comes from one role on one instrument.
Each role returned one fixed translation per instrument across both arms.
The six roles share three models. Repeated branches and matched cases
are not independent samples. The result cannot establish a general
advantage in experimental design or an ability to act on the evidence.

## Why adaptivity matters

A fixed triple can uniquely identify at most four of six wirings.
A fourth fixed test can resolve all six. Uniform sampling without
replacement gives each of the 84 triples equal weight. The exact
histograms below count how many triples achieve each score.

| Bank | Identify 0 | Identify 3 | Identify 4 | Expected identified / 6 |
| --- | ---: | ---: | ---: | ---: |
| Healthcare | 6 | 0 | 78 | 26/7 |
| Trading | 6 | 0 | 78 | 26/7 |
| Construction | 24 | 6 | 54 | 39/14 |

Construction has complementary signatures 110 and 001. They give
opposite readings on the same channel but induce the same partition.
An early proof attempt incorrectly assumed identical histograms.
The correction uses each frozen instrument separately. It gives
429/7 expected identifications across 108 paths for uniform tests.
No prompts, readings, scoring rules or outcomes changed.

A separate balanced solver chooses the test with the smallest larger
branch, breaking ties by test number. It identifies 108/108 in 288
tests. One probe cannot isolate a key. After two probes there are at
most four histories. To finish in three probes, every unresolved
history must contain at most two keys. Thus at most two keys can
finish early, giving a minimum total of 2 × 2 + 4 × 3 = 16 tests
per six wirings. The solver achieves that bound on every instrument.

## Verification and reproduction

Lean 4.19.0 with Std checks the finite bounds, transfer equivalence,
legal branching, early stopping, all recorded trees and their scores,
the constant final answers and balanced witnesses. Numerical enumeration
uses `native_decide` and trusts Lean's compiler. Python binds the model
inputs and response order, emits tree terms and checks the frozen data.
Lean does not attest model execution.

```sh
python -m calibration.hermes_desk.p039.benchmark
bash calibration/hermes_desk/p039/check.sh
python -m pytest tests/test_parallax_039.py -q
python tools/verify_artifacts.py results/RES-0039.yaml --artifact-root .
```

The [design commit](https://github.com/DeepNeuron/open-recursion/commit/fc25e503b384b154491c1237662f3ed82e702871)
preceded the [hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52098155917).
The 357 calls comprise 176 choices of experiment and 181 final answers.
They used 82,295 input tokens, 895 output tokens and 122.916 seconds
of summed request time. Each JSON line records the history ID, model,
SHA-256 of messages and grammar, answer, milliseconds and token counts.
The shared history tree explains why call counts differ from path totals.

For fresh inference follow the [parent setup](../README.md#repeat-local-inference).
Use Python 3.12, free loopback port 19039 and a new destination file.
The [original collection workflow](https://github.com/DeepNeuron/open-recursion/blob/fc25e503b384b154491c1237662f3ed82e702871/.github/workflows/parallax-039-inference.yml)
was removed after the run. CI now checks only the saved evidence.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p039.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p039.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic comparison awaiting independent reproduction.
```
