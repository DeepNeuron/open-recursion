# PARALLAX-015 · Who gets the call?

Can six agents earn the right to check receipt timing and cancellations?
Across three rounds, **none of the 36 reviewer assessments qualified**.
The desk sent all 576 field checks to metadata. It scored 17/24 on the
faulty panel with visible sources, exactly matching metadata alone.
The primary prediction was inconclusive.

A separate experiment forced a choice. It scored 18/24 against 12/24
for fixed reviewers. The same three teams scored as low as 12/24 when
we changed which eight cases they handled. This is weak evidence for
transferable judgment. All prices and receipts are fictional.

## Inspect the decisions offline

Use Python 3.12 from the repository root. Replay needs only the standard library.

```sh
python -m calibration.hermes_desk.p015.view competence.html
python -m calibration.hermes_desk.p015.benchmark
python -m calibration.hermes_desk.p015.forced
python -m calibration.hermes_desk.p015.sensitivity
```

Open the generated page and select **Block 2 → Cancellation → quotes**.
The reviewer earned 3/4. On a retracted print it answered VOID and then
ACTIVE when the options switched order. That left only one of two invalid
receipts correctly rejected. The desk withheld the assignment. Compare
the forced experiment, which gave this reviewer every cancellation check
in block 2. The full [primary log](run.jsonl) and [fresh matrix](matrix.jsonl)
contain individual responses, prompt bindings and usage.

## Main experiment · PRE-0012

[Prediction](../../../hypotheses/H-0013.yaml) · [Protocol](../../../prereg/PRE-0012.yaml) · [Result](../../../results/RES-0009.yaml)

- **Probe.** Each of six seats checks four balanced examples per task before
  each eight-tape block. Each question is repeated with the two semantic
  choices in reverse order. Only a stable, correct pair earns credit.
  Timing uses CURRENT or STALE. Cancellation uses ACTIVE or VOID. These
  choices differ from the A/B reversal in [PARALLAX-014](../p014/README.md).
- **Delegate.** Replace the profiles each block. A reviewer must reject both
  bad examples and accept at least one good example. Choose the highest
  eligible score by task, with cyclic ties starting at the feed owner.
  Only [probe responses](probes.json) determine eligibility. Probes use
  separate wording. The reviewer sees no prices, route graph or grading key.
- **Fallback.** Ask the original owner for comparison on every field.
  Reuse its answer if selected, otherwise call the chosen reviewer.
  If none qualify or the delegate changes answers, use the structured
  field. A stable mistake counts as a mistake. The no-fallback control
  withholds unresolved fields. Both fields must pass to retain a print.
- **Grade.** Reuse the [24 tapes and fault positions](../p014/panel.json).
  In each original and faulty pair the faults replace two prints with
  a cached +450 bp and withdrawn +375 bp. Python checks the +300 bp
  threshold. The correct BUY requires three qualifying venues on the
  complete tape. Only unanimously qualifying retained prints contribute
  one vote per declared origin. Six endpoints can share an origin.
  Audit both disclosed and masked graphs through Hermes MCP on the same
  decisions. Masking replaces origins with distinct endpoint aliases.

Each cell gives **correct / false buys / missed buys** out of 24.

| Method | Original visible | Original masked | Faults visible | Faults masked |
| --- | --- | --- | --- | --- |
| Numerical majority, four of six | 15 / 6 / 3 | 15 / 6 / 3 | 15 / 9 / 0 | 15 / 9 / 0 |
| Three origins, no receipt check | 21 / 0 / 3 | 17 / 7 / 0 | 17 / 4 / 3 | 14 / 10 / 0 |
| Metadata | 21 / 0 / 3 | 17 / 7 / 0 | 17 / 0 / 7 | 16 / 4 / 4 |
| Fixed reviewers | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 |
| Delegation with fallback | 21 / 0 / 3 | 17 / 7 / 0 | 17 / 0 / 7 | 16 / 4 / 4 |
| Delegation without fallback | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 |

The primary comparison against metadata yielded 0 wins, 0 losses and
24 ties. All 288 timing and 288 cancellation checks used metadata due to
no qualifying reviewer. Zero local or reassigned answers were used, and
zero fallback events arose from an unstable selected delegate. In the
fixed control, 144 timing pairs and 48 cancellation pairs were unstable.
The 1,440 calls comprise 288 calibration and 1,152 fixed-control calls,
106,556 input and 4,268 output tokens, 254.946 seconds of summed agent
time and 96 separate graph audits. This is the cost of the experiment,
including controls. The models earned no credit for fallback accuracy.

## Separate diagnostic · PRE-0013

[Prediction](../../../hypotheses/H-0014.yaml) · [Protocol](../../../prereg/PRE-0013.yaml) · [Result](../../../results/RES-0010.yaml)

After seeing the first block fail qualification, we froze a second test
before collecting its fresh responses. Force the highest correct count per
task, breaking ties by fewer unstable pairs then seat order. Use the
primary probe profiles and one new response matrix for both forced and
fixed reviewers. No metadata fallback. Reuse identical prompts across
cases instead of treating repeated notes as new evidence. These 96 calls
used 7,296 input and 285 output tokens, 14.417 summed seconds and no new
MCP audits. This is a diagnostic on known cases.

| Team | Timing | Cancellation | Receipt types admitted |
| --- | --- | --- | --- |
| 1 | charts | charts | All four |
| 2 | charts | quotes | Direct and cached |
| 3 | quotes | tape | None |

| Panel | Forced correct / false / missed | Fixed correct / false / missed | Wins / losses / ties |
| --- | --- | --- | --- |
| Original visible | 16 / 0 / 8 | 12 / 0 / 12 | 4 / 0 / 20 |
| Original masked | 17 / 1 / 6 | 12 / 0 / 12 | 6 / 1 / 17 |
| Faults visible | 18 / 1 / 5 | 12 / 0 / 12 | 7 / 1 / 16 |
| Faults masked | 16 / 3 / 5 | 12 / 0 / 12 | 7 / 3 / 14 |

**Post hoc sensitivity.** Each digit below assigns a team to the corresponding
eight-tape block. Hold the faulty disclosed tapes and answer matrix fixed.
The registered order happened to give the highest score. The last block
contains all six cases with two visible origins. This design confounds
which team worked with which evidence environment.

| Team order | 123 (recorded) | 132 | 213 | 231 | 312 | 321 |
| --- | --- | --- | --- | --- | --- | --- |
| Correct | 18 | 14 | 15 | 15 | 12 | 16 |

Neither comparison measures trading returns. Four probes per task are a
small screen. Three shared model weights, repeated test wording, upward
faults and a known scoring rule limit what these counts establish.

## Run fresh inference

Follow the [parent setup](../README.md) for exact weights, Hermes auxiliary
client and llama.cpp CPU configuration. Use new filenames and preserve
partial outputs. The primary runner traces actual decisions through the
Live Council. The diagnostic uses offline origins and the specified run.

```sh
timeout 1500 /tmp/desk-env/bin/python -m calibration.hermes_desk.p015.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p015.benchmark fresh.jsonl
timeout 300 /tmp/desk-env/bin/python -m calibration.hermes_desk.p015.forced --run fresh.jsonl --collect "$SERVER" "$WEIGHTS" matrix-new.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-reported synthetic experiments. The order check and viewer were added after inference.
```
