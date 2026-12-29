# AGPI-002 · The Unknown Unknown

**Can a reader tell that all four offered laws have failed, then supply a better one?**
None of six roles passed. The two omitted worlds produced identical coefficient
proposals within every role, even though the correct forecasts differ by 24 on
the first unseen test. This is a report on three small frozen checkpoints.

[Registration before inference](https://github.com/DeepNeuron/open-recursion/commit/b1a3193e9d6d442a8c16acf738670729bb91bb0b)
· [Hypothesis](../../hypotheses/H-8102.yaml) · [Plan](../../prereg/PRE-8102.yaml)
· [Questions](panel.py) · [Raw readouts](panel.csv) · [Scores](report.json)
· [Record](../../results/RES-8102.yaml) · [Lean](Unknown.lean)

## What breaks the old theory?

In [AGPI-001](https://github.com/DeepNeuron/open-recursion/pull/346) an omitted force
law agreed with the linear law at every accessible displacement. Here the reader
can ask about x = 3. Use the initial resisting force magnitude of a normalized
oscillator at nonnegative integer displacement x and velocity v. The four old
laws are x + v, x + v², x³ + v and x³ + v². The exact starting readings are

    F(0,2) = 2      F(1,0) = 1      F(2,0) = 2

The first rules out quadratic drag, the third rules out a cubic spring alone.
Only x + v remains **within the original list**. It predicts 5 at (3,2).

Allow a zero-intercept cubic spring with integer coefficients and known linear
drag. Substituting the passive data into F = ax − bx² + cx³ + v gives
a = 1 + 2c and b = 3c. Equivalently, the family is

    Fₖ(x,v) = x + v + k x(x−1)(x−2).

Every k agrees at x = 0, 1 and 2 regardless of velocity. Among (1,4), (2,3)
and (3,2), only the last identifies k. Zero extra readings cannot work.
One exact reading y there gives k = (y − 5)/6 when the integer model fits.

| World | New y | Correct (a,b,c) | Unseen F(4,1) | Unseen F(5,3) |
|---|---:|---:|---:|---:|
| Old control | 5 | (1,0,0) | 5 | 8 |
| First omission | 11 | (3,3,1) | 29 | 68 |
| Second omission | 17 | (5,6,2) | 53 | 128 |

The deterministic interpolation baseline fits all three and predicts 6/6
held-out values. The sole surviving old law fits one world and predicts 2/6.
A separate enumeration of all 1,000 digit triples gives four passive candidates
and exactly one fit per new reading. The interpolation assumes a degree bound
and a drag model. It does not infer these assumptions from the data.

## Rejection can be justified before repair

| Observation at (3,2) | Old family feasible? | Feasible integer k |
|---|---|---|
| 11 ± 5 | No | 1 |
| 11 ± 6 | Yes | 0, 1, 2 |
| 14 ± 3 | No | 1, 2 |

The third row is an adversarial mathematical control outside the live panel.
The interval [11,17] excludes 5 but touches the predictions of **two**
replacements. At error radius less than three, at most one integer k fits.
With radius six even a report of 11 cannot disprove the old family. The
observations alone cannot decide whether the sensor contract is valid.

### Attack the assumptions

* **Discard the initial data.** The old quadratic-drag prediction of 7 then
  looks compatible with 11 ± 5. It contradicts F(0,2) = 2.
* **Lift the degree bound.** Add x(x−1)(x−2)(x−3) to the first omitted
  law. It fits all displayed data but changes the first holdout by 24.
* **Let the rival fit the holdouts too.** Add the product of (x−j) for j
  from 0 through 5. The changed law passes both holdouts and differs by
  720 at x = 6. More generally, Lean proves that for any finite list of
  integer displacements D, adding the product of (x−d) over D to any
  integer-valued response preserves the entire transcript at every velocity
  but changes it at some positive displacement. This includes the realized
  path of an adaptive strategy. The rival need not satisfy additional
  physical constraints. Physical priors and test access matter.

## What the six roles actually did

One public, author-run collection of 186 fresh-context prompts. Each role
got three digit copies, three rotated probe menus, twelve judgments (six
conditions under reversed codes), one expression copy, three free polynomials
and nine coefficient digits. The generating law and world index were withheld.
The experimenter knew the key. This tests component skills. Everyone saw the
informative probe's data even if they selected another probe. It was not a
sequential rollout. The extra probe and the two new worlds were chosen by
the author, and the holdouts were scored by substitution into the proposals.

| Role | Probes /3 | Judgments /12 | Both codes /6 | False rejections /6 | Misses /6 | Omitted-world triples, both cases |
|---|---:|---:|---:|---:|---:|---|
| Quotes | 1 | 6 | 3 | 0 | 6 | (0,1,1) |
| Charts | 1 | 6 | 3 | 6 | 0 | (1,1,1) |
| Momentum | 1 | 5 | 2 | 1 | 6 | (1,1,1) |
| Tape | 1 | 7 | 2 | 1 | 4 | (0,1,1) |
| Scanner | 1 | 6 | 3 | 6 | 0 | (1,1,1) |
| Alerts | 1 | 6 | 3 | 0 | 6 | (1,1,1) |

* All 18 digit copies passed. All six roles kept one digit across the three
  probe rotations, yielding 6/18. Retaining every law family or rejecting
  every family would each score 36/72, equal to the observed total.
* Only 2/6 expression copies parsed correctly. Four wrote implicit multiplication
  such as 2x, which the registered grammar excludes. No free proposal parsed
  (0/18). Responses were prose beginning with a question mark, question marks
  alone or an unfinished expression. This channel is format-limited.
* All 18 structured proposals decoded, 0 fit the observations, 0 predicted both
  holdouts and 0 matched the law. The template supplied the degree, sign pattern
  and linear drag. Coefficients came from separate calls, without a joint
  consistency pass. No postprocessing repairs.
* Post hoc, within each role the three free completions were byte-identical.
  The two omitted worlds always received the same structured law within a
  role. This does not imply identical internal states. No complete role passed
  H-8102, even if all free responses were forgiven, because every role failed
  the probe gate.

The six role names reuse Qwen2.5 0.5B, Qwen3 0.6B and SmolLM2 360M twice in
that order. Raw completion prompts, the output grammar, digit labels and small
models can all limit performance. No IID inference, scientific novelty or
general incapacity claim follows.

## Reproduce

From the project root with Python 3.12 and Lean 4.19.0 on PATH:

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi002/check.sh
```

The shell checks the archived report, Lean theorems, a separate raw-logit
replay and focused tests. Python verifies ordered prompts, implements the
bounded polynomial grammar without executing responses and scores free text.
[Replay.lean](Replay.lean) checks digit copies, probes, decisions and each
structured proposal's fit, extrapolation and identity. Its passive case uses
the same compatibility as an exact reading of 5, justified by passive_old.
The proofs cover the idealized family and counterexamples. Neither replay
proves the provenance of a model call. The implementations share an author.

To read the free completions, decode the column named hex after removing its
leading h. The first line counts, including a truncated first line at the
40-token limit. Empty or invalid strings count as misses. Never run generated
text as code. Each row includes the initial ten digit logits rounded to
millionths. Constrained decisions take the maximum among digits below width,
lowest digit on ties. Width zero marks greedy generation over the vocabulary.

For fresh inference follow the pinned downloads and header checks in
[the b6062 setup](../parallax/wild/rerun.sh) through the GGML_DIR export
in a temporary shell at repository root. Replace its build and run lines with

```sh
g++ -std=c++17 -O2 -Wall -I"$work" research/agpi002/probe.cpp \
  -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/probe"
python -m research.agpi002.collect "$work/probe" "$work/weights" /tmp/fresh-agpi002.csv
python -c 'from pathlib import Path; from research.agpi002.score import report; print(report(Path("/tmp/fresh-agpi002.csv")))'
```

Use a fresh destination. CPU kernels can change logits. The collector checks
weight digests in calibration/hermes_desk/collect.py. The probe adapts
research/parallax/wild/digits.cpp to preserve greedy text alongside digits.
