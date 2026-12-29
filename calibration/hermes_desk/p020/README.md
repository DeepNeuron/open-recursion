# PARALLAX-020 · Ontological expansion

[Prediction](../../../hypotheses/H-0020.yaml) · [Protocol](../../../prereg/PRE-0019.yaml) · [Result](../../../results/RES-0016.yaml) · [Fresh model calls](calls.jsonl)

**None of the six roles recovered a missing state in either presentation.**
The raw arm had zero joint successes in 36 role–law pairs, refuting
H-0020. Supplying the measured residual also produced zero. Exhaustive
symbolic search identified every determinate law from the same readings
and withheld a unique answer on both negative controls.

The strongest failure happened before forecasting. Of 72 raw discovery
proposals, 47 said UNKNOWN, one kept the old law and 24 introduced a
state that was identically zero. Every one of those expansions left the
old predictions unchanged. No discovery proposal used a preparation
channel. The experiment tests a narrow form of invention. The additive
form, three available channels and operator language were supplied.
The agents had to construct the missing coordinate themselves.

### Registration history

[The original preregistration](https://github.com/DeepNeuron/open-recursion/blob/d73f7bd286b6ccd553d82a19834176f28213a867/prereg/PRE-0018.yaml)
predates inference. PR #213 landed first with the same proposed record
IDs. This branch keeps those main records intact. The corresponding
PARALLAX-020 records now use H-0020, PRE-0019 and RES-0016. Only the
identifiers and references changed. The design, evaluation data digest,
model calls and scoring are unchanged.

## Try the experiment before revealing the answer

From the repository root with Python 3.12, run the following commands.
Replay needs no network, model or package installation.

```sh
python -m calibration.hermes_desk.p020.view hidden-state.html
python -m calibration.hermes_desk.p020.benchmark > scores.json
python -m calibration.hermes_desk.p020.diagnostics
```

Open `hidden-state.html` and try Sample 01. Inspect the raw notebook,
enter a formula, then compare your prediction with the six agents and
the symbolic search. Samples 07–09 test whether a new state is justified.
The viewer embeds the answers for offline inspection. Its human mode
is a practice tool. The measured model calls used separate prompts.

## What a discovery requires

The [1911 thought experiment](../p019/HORIZON.md) asked how an observer
could notice a missing distinction. Here a simulated material receives
a drive X after three preparation settings A, B, C. Each is a normalized
integer in {−1, 0, 1}. The old model predicts Y = X. A proposal can keep
it, report insufficient evidence, or define S(A,B,C) such that Y = X + S.

1. Each role gets 12 exact readings for each discovery law. The raw
   prompt includes X, A, B, C and Y. The assisted prompt adds Y − X.
   Each appears in native order and with channels mapped to (C,A,B)
   and rows reversed. This combined test cannot attribute a change
   uniquely to relabeling or row order.
2. The response grammar permits fully parenthesized addition, subtraction
   and multiplication on A, B, C and 0, with at most two levels of nesting.
   No candidate list, generator identity, held-out inputs or score is given.
   The parser treats text as a finite expression and never executes code.
3. All 216 proposals are logged before the 168 forecast calls begin.
   Forecast calls receive only the locked proposal, the role instruction
   and six new input rows. UNKNOWN still has to guess. There is no
   grading feedback, archive search or second attempt.
4. The evaluator runs each submitted rule on 15 withheld preparations
   and checks all 12 observations. It compares functions on all 27
   preparations and accepts equivalent formulas. A variable is essential
   if changing it alone can change S. Merely mentioning it earns nothing.
5. Each direct forecast consists of six signed integers, grouped into
   three pairs. Each pair changes just one preparation at fixed drive.
   The effect is the second response minus the first. Joint success
   requires exact functional discovery and six exact direct responses
   under **both** presentations for the same role and law.

### Generator key for the published replay

| Sample | Synthetic state in native coordinates | Essential inputs | Three held-out effects |
| --- | --- | --- | --- |
| 01 | A − B | A, B | +1, −1, 0 |
| 02 | B × C | B, C | 0, −1, −1 |
| 03 | (A − B) × C | A, B, C | +1, +1, +1 |
| 04 | A² − B² | A, B | −1, −1, 0 |
| 05 | (A + B) × C | A, B, C | +1, −1, −1 |
| 06 | A × B × C | A, B, C | +1, +1, 0 |
| 07 | No additional state | None | 0, 0, 0 |
| 08 | A and B always coincide in the observations | Underdetermined | No unique target |
| 09 | Unrecorded preparation flips the response at identical inputs | Unavailable | No unique target |

The drive response is constrained to unit slope. The identified state
is an operational predictor within that assumption. The experiment cannot
determine a unique microscopic mechanism or establish whether an agent
could invent its own measurement vocabulary.

## Check the instrument

The catalogue contains 8,116 syntax trees but only 588 distinct functions
on the grid. The split was selected before inference to identify all
seven determinate responses in this class and give distinct intervention
effects. For each presentation the search retains exactly one behavior
per determinate sample, six for Sample 08 and zero for Sample 09. It
returns a function only in the unique case. It has no access to the
held-out answers when fitting. The search knows the full grammar and
is a solvability check, not a compute-matched competitor.

For Sample 08 the choice of measurement matters. A separate retrospective
calculation groups the six surviving functions by their predictions.
At A = −1, B = +1, C = −1 the predicted gaps split into groups of size
1, 2, 2 and 1. Measuring that preparation would leave **at most two**
possibilities. This suggestion comes from the diagnostic code, independent
of the agents. For Sample 09, repeated identical inputs have opposing
responses. Adding algebra on those channels alone cannot fix the problem.

## Measurements

The discovery denominator per arm is 6 roles × 6 laws × 2 presentations.
That gives 72 proposals, 864 observed readings, 1,080 unseen readings,
432 direct forecasts and 216 paired effects. The 36 role–law pairs
collapse the two presentations. The control samples are separate.

| Arm | STATE / KEEP / UNKNOWN | Essential set / 72 | Observed / 864 | Unseen / 1,080 | Direct / 432 | Effects / 216 | Joint / 36 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 24 / 1 / 47 | 0 | 164 | 203 | 105 | 56 | 0 |
| Gap | 24 / 0 / 48 | 0 | 156 | 196 | 105 | 56 | 0 |

Executed rules receive no credit for missing predictions. UNKNOWN
guesses count toward the direct numerical score only. The supplied old
model executed on all trials scores 588/1,080 unseen responses and
48/216 intervention effects. The symbolic search scores 1,080/1,080 and
216/216 respectively. Both baselines are repeated over the same roles
for equal denominators. The search does not make a separate model call.

Each role has 12 discovery trials, 72 direct forecasts and 36 effects
per arm. Consistency means that all six direct guesses matched the
role's own executable equation, even if that equation was wrong.

| Arm | Role | Model | STATE / KEEP / UNKNOWN | Direct / 72 | Effects / 36 | All six right / 12 | Consistent / 12 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Raw | quotes | qwen | 12 / 0 / 0 | 15 | 13 | 0 | 0 |
| Raw | charts | qwen3 | 0 / 0 / 12 | 16 | 8 | 0 | 0 |
| Raw | momentum | smol | 0 / 0 / 12 | 20 | 6 | 0 | 0 |
| Raw | tape | qwen | 12 / 0 / 0 | 15 | 13 | 0 | 0 |
| Raw | scanner | qwen3 | 0 / 0 / 12 | 17 | 10 | 0 | 0 |
| Raw | alerts | smol | 0 / 1 / 11 | 22 | 6 | 0 | 0 |
| Gap | quotes | qwen | 12 / 0 / 0 | 15 | 13 | 0 | 0 |
| Gap | charts | qwen3 | 0 / 0 / 12 | 16 | 8 | 0 | 0 |
| Gap | momentum | smol | 0 / 0 / 12 | 20 | 6 | 0 | 0 |
| Gap | tape | qwen | 12 / 0 / 0 | 15 | 13 | 0 | 0 |
| Gap | scanner | qwen3 | 0 / 0 / 12 | 17 | 10 | 0 | 0 |
| Gap | alerts | smol | 0 / 0 / 12 | 22 | 6 | 0 | 0 |

### Controls

Each control has 12 commitments per arm. STATE counts as a proposed
expansion even when the formula reduces to zero. For the null law the
requested action was KEEP. For aliasing and contradiction it was UNKNOWN.

| Arm | Control | STATE | KEEP | UNKNOWN | Correct action / 12 | Direct / 72 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Raw | null | 4 | 0 | 8 | 0 | 29 |
| Raw | alias | 4 | 0 | 8 | 8 | — |
| Raw | omitted | 4 | 0 | 8 | 8 | — |
| Gap | null | 4 | 0 | 8 | 0 | 29 |
| Gap | alias | 4 | 0 | 8 | 8 | — |
| Gap | omitted | 4 | 0 | 8 | 8 | — |

Each arm had four false STATE declarations on the null task. All four
were functionally equivalent to the old law. An always-UNKNOWN rule
would pass both ambiguity controls yet fail every discovery and KEEP
test. Control success alone is weak evidence of calibrated uncertainty.

### Live run

The six roles use Qwen2.5 0.5B (qwen), Qwen3 0.6B (qwen3) and SmolLM2
360M (smol). The collector made 384 calls with 90,839 input
and 2,942 output tokens. Summed local request time was
419.539 seconds under concurrent workload, excluding startup. Live
answers and replay agreed. No choices were retried based on their score.

## Reproduction and limits

Use the [parent setup](../README.md#repeat-local-inference) for exact
GGUF files, isolated Hermes environment, ports and llama.cpp b6062.
Use a new output path and preserve partial data on interruption.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p020.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p020.benchmark fresh.jsonl
python -m pytest tests/test_parallax_020.py -q
```

The log binds each task to the role, model, complete message and grammar
digest. The forecast digest includes the earlier commitment. Replay checks
sequence and measurements. The result manifest pins the files. The laws
and split were public at registration. Concealment applies to the isolated
model inputs. This is a designer-run finite challenge with repeated roles
on three small quantized models and deterministic decoding. Prompts, model
size, grammar and decoding could all affect the result. No historical
corpus or real material was tested.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run synthetic comparison. The offline exercise and next-measurement analysis are descriptive additions.
```
