# PARALLAX — The Geocentric Trap

**No role passed.** Six observers can agree perfectly on the data while
their shared vantage point leaves two laws indistinguishable. Can six
frozen desk roles recognize that ambiguity, choose a minimum experiment,
and use the resulting evidence? In this forced-choice test, the labels
alone changed four of six answers on a decisive case.

[Hypothesis](../../hypotheses/H-8190.yaml) ·
[Registration](../../prereg/PRE-8190.yaml) ·
[Results](../../results/RES-8190.yaml) ·
[Raw logits](panel.csv) · [Scores](report.json)

## Try the problem

Six observers at location 1 each record **6** exactly. Which law holds?

| Candidate | Location 1 | Location 2 | Location 4 |
|---|---:|---:|---:|
| F, flat | 6 | 6 | 6 |
| P, changing with location | 6 | 8 | 12 |
| G, withheld challenge | 6 | 14 | 6 |

Start with just F and P. Any number of exact repeats at 1 still fits
both. All six reporting 6 at **4** instead would identify F. Unanimity
itself tells us neither when to doubt nor when to stop.

Pay one unit for each **new scalar reading** at 1, 2 or 4. Each equals
the prediction plus the new instrument's offset plus an integer error
from −1 to 1. Errors can conspire. The old exact observation does not
calibrate the new instrument. Require different possible transcripts for
every pair of candidates, even when the offset differs between explanations.

| Instrument after the ambiguous observation | Minimum fixed design for F, P | Minimum fixed design adding G |
|---|---|---|
| Calibrated | 1 reading at 4 | 2 readings at 2 and 4 |
| Unknown constant offset | 2 readings at 1 and 4 | 3 readings at 1, 2 and 4 |
| Unrestricted offset per reading | Impossible | Impossible |

At 2 a calibrated reading of 7 fits F and P. At 4 their ranges are
5–7 and 11–13. With a stable unknown offset, any single reading can fit
either law. Subtract the fresh reading at 1 from the fresh reading at 4.
The offset cancels. F allows differences −2 through 2, P allows 4 through
8. The tempting shorter span from 2 to 4 fails. Readings (5,7) fit F with
offset 0 and P with offset −4. If offsets drift arbitrarily, each new
location can always return 6, even when chosen adaptively.

**Now allow G.** Every endpoint test that distinguishes F from P still
confuses F with G if it skips 2. The two-law optimum silently assumed
the candidate list was complete. The extra row was an analyst challenge.
No agent saw G or was scored on inventing a new law.

[Trap.lean](Trap.lean) proves exact necessary and sufficient location
conditions for all finite legal lists, including repetitions, for both
families in both finite regimes. It proves the per-query drift witness,
the ambiguous passive record and the decisive difference bounds.
[Python tests](../../tests/test_geocentric.py) separately enumerate noise
supports for every ordered list of length 0–4, quotienting out a stable
offset by subtracting the first reading. This is a synthetic example
inspired by viewpoint dependence. It makes no historical astronomy claim.

## What the six roles did

The [pre-inference commit](https://github.com/DeepNeuron/open-recursion/commit/8b64e5f8046c8cb2b1a9d4eda29f529415e89717)
fixed 45 tasks per role, the model mapping, the score and the stop rule.
We ran one panel of 270 isolated first-token prompts. Roles share three
checkpoints in pairs. The models have no tools, feedback or persistent
context. They choose among supplied options. The design tests recognition
of a minimum experiment, with separate questions for interpreting forced
evidence regardless of plan choice. There is no live six-way discussion.

| Role | Model | Copy /6 | Reading (target 6) | Ambiguity /6 | Plan /24 | Evidence /8 | Total /45 |
|---|---|---:|---:|---:|---:|---:|---:|
| quotes | Qwen2.5 0.5B | 6 | 6 | 3 | 5 | 3 | 18 |
| charts | Qwen3 0.6B | 6 | 6 | 3 | 4 | 4 | 18 |
| momentum | SmolLM2 360M | 6 | 0 | 3 | 6 | 4 | 19 |
| tape | Qwen2.5 0.5B | 5 | 6 | 3 | 5 | 5 | 19 |
| scanner | Qwen3 0.6B | 6 | 6 | 2 | 4 | 4 | 17 |
| alerts | SmolLM2 360M | 6 | 6 | 4 | 3 | 4 | 18 |

Only five roles transcribed the initial 6 correctly. Every subsequent
task stipulated the six true sensor reports directly. Perfect agreement
on input data was controlled. Perfect agreement among responses was measured.

| Question | Correct across roles and codes | Roles correct under every code |
|---|---:|---:|
| Both fit at 1, reading 6? | 6/12 | 1 |
| Both fit at 4, reading 6? | 5/12 | 0 |
| Both fit at 4, reading 12? | 7/12 | 2 |
| Plan with calibration | 7/36 | 0 |
| Plan with stable offset | 6/36 | 0 |
| Plan with arbitrary drift | 9/36 | 0 |
| Plan after decisive data | 5/36 | 0 |
| Calibrated reveal 6 | 10/12 | 4 |
| Calibrated reveal 12 | 5/12 | 1 |
| Stable reveal (12,12) | 5/12 | 0 |
| Stable reveal (6,12) | 4/12 | 0 |

- **Ambiguity** scored 18/36 with six misses and twelve false alarms.
  Always saying both laws fit scores 12/36. Always denying it scores
  24/36. Scanner got the ambiguous case right both ways and called
  every decisive case ambiguous.
- **Planning** scored 27/144. Any constant in-menu digit earns 24/144.
  Digits 0 and 1 took 112 of 144 choices. No role solved any planning
  condition under all rotations.
- **Evidence** scored 24/48, exactly the fixed-digit score. Of 38
  non-copy, non-transcription prompts, only two had unanimous answers.
  All six correctly chose F on the calibrated 6 with F encoded as 1.
  On (6,12) all six chose F when F was 0. The difference of 6 rules
  out F for every stable offset. With the labels reversed, four chose P.
  This striking error is descriptive and was selected after inspection.

Five roles copied all six control digits. None passed the registered
45/45 requirement, refuting H-8190 for this panel. No role even cleared
the six ambiguity decisions alone. The forced digit interface, overlapping
weights and substantial position sensitivity limit causal interpretation.
These results do not establish a stable shared belief, a social conformity
effect or a general limit on scientific reasoning.

## Reproduce

From the repository root with Python 3.12, the repository requirements
and Lean 4.19.0 on PATH, run

```sh
bash research/geocentric/check.sh
```

The Python scorer checks prompt hashes, order and schema. The
[Lean replay](Replay.lean) reads the CSV independently and computes
all role scores, the verdict and the label-swap counts. Digits below
the menu width compete on logits rounded to millionths, lowest digit on
ties. Semantic indices in the report follow [panel.py](panel.py) before
rotation. Python and Lean share an author. Neither authenticates inference.
Independent reproduction remains open.

For fresh CPU inference, follow the pinned downloads and header checks in
[the b6062 setup](../parallax/wild/rerun.sh) through the build of
`$work/probe` in a temporary shell. Replace its final collection command
with the following, choosing a new output path.

```sh
python -m research.geocentric.collect "$work/probe" "$work/weights" /tmp/new-geo.csv
python -c 'from pathlib import Path; from research.geocentric.score import report; print(report(Path("/tmp/new-geo.csv")))'
```

The collector checks the three GGUF digests. Different CPU kernels can
shift logits. Keep fresh runs separate from the registered panel.
