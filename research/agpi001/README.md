# AGPI-001 · Rediscovering Physics

**One exact reading identifies the law. With bounded error it can take
two. Six frozen readers failed the complete test.** That remains true
even though all six passed a basic digit-copy control.

[Protocol frozen before collection](https://github.com/DeepNeuron/open-recursion/commit/4e8a7fb308aacdc312a13fd55e236493887680ac)
· [Hypothesis](../../hypotheses/H-8101.yaml) · [Preregistration](../../prereg/PRE-8101.yaml)
· [Raw digits](observations.csv) · [Scores](report.json) · [Result](../../results/RES-8101.yaml)

Open [viewer.html](viewer.html) locally. Change the error bound, allow
a faster probe or switch on the omitted law. All calculations run offline.

## Which experiment would you run?

Reset a synthetic unit-mass oscillator at nonnegative dimensionless
displacement x and velocity v. Measure the initial deceleration magnitude
F, with acceleration −F. The four candidate constitutive laws combine a
linear or cubic spring with linear or quadratic drag. All coefficients
are one in these units. No claim is made about negative velocities,
unobserved trajectories or fitting dimensional coefficients.

All four give F(0,1) = 1, F(1,0) = 1 and F(1,1) = 2. Those passive
calibrations are exact. The hidden law is one of the rows below.

| Candidate | A (2,1) | B (1,3) | C (2,2) | D (2,3) | Held out (3,2) |
|---|---:|---:|---:|---:|---:|
| x + v | 3 | 4 | 4 | 5 | 5 |
| x + v² | 3 | 10 | 6 | 11 | 7 |
| x³ + v | 9 | 4 | 10 | 11 | 29 |
| x³ + v² | 9 | 10 | 12 | 17 | 31 |

At D, a stronger push than C, both middle laws predict 11. The two
nonlinear contributions can trade places. At C all four answers differ.
An exact reading of 10 picks x³ + v, predicting 29 at the new state.

The reference problem minimizes the **worst-case number of scalar
readings**, with equal cost and fresh resets, across all 12 integer states
0 ≤ x ≤ 2 and 0 ≤ v ≤ 3. For the model exercise the offered plans are A,
B, C, D and AB. Both menus have the same minima. In the full grid AB
is one of several optimal pairs. The model only picks a plan under noise.
The subsequent law and forecast trials use exact data.

## How sensor quality changes identifiability

Let each new integer reading be wrong by at most e units in either
direction. Error can be systematic. Two laws are separable on a plan iff
some probe in it has an output gap strictly greater than 2e. Otherwise
the two uncertainty intervals overlap at each coordinate and an adversary
can return the same data. Clipping negative reports at zero makes no
difference to this test.

| Error radius | Minimum cost | Witness | Number of optimal unordered grid subsets |
|---|---:|---|---:|
| 0 | 1 | C | 1 |
| 1 | 2 | A and B | 11 |
| 2 | 2 | A and B | 10 |
| ≥3 | Impossible | Common sensor for x+v and x+v² | 0 |

A distinguishes spring type with a gap of six. B distinguishes drag with
the same margin. At e = 1 the mixed pair C,D works too. At e = 2,
C readings 6 and 10 can both appear as 8, and D gives 11 in both worlds.
At e ≥ 3 a sensor returning x + floor((v+v²)/2) everywhere fits both
linear-spring worlds, including the starting data. Even an adaptive reader
with the entire response function cannot guarantee recovery. This is a
worst-case bound. It does not cover averaging independent random noise.

[Physics.lean](Physics.lean) proves the interval criterion, passive
ambiguity, exact uniqueness on the grid, noisy lower and upper bounds,
mixed pair transition, common-oracle impossibility and scope counterexamples.
The grid counts come from enumerating subsets in [Python](score.py).
The tests cross-check explicit observation sets against pairwise gaps on
all 144 ordered pairs, including repeats, for each of four error radii.

### Two ways to break an overbroad claim

1. **Change the permitted interventions.** At (2,4) the outputs are
   6, 18, 12 and 24. One reading works again at e = 1 or 2.
2. **Change the candidate class.** The fifth law x + v + x(x−1)(x−2)
   agrees with x + v everywhere on the grid, even at unlimited precision.
   At (3,2) one predicts 11 and the other 5. The Lean natural-number
   expression agrees with this polynomial at all nonnegative integer x.
   A candidate selector can be perfectly certain and extrapolate wrongly.

## What the readers did

Six desk names share three frozen checkpoints. Each sees the law list
but no hidden row index. Every exact transcript is presented once per
role and encoding, including one shared prompt for the two D=11 worlds.
We compose each role's chosen plan with its answer to the matching
transcript. This is a complete table of isolated next-digit decisions,
not a conversational or tool-using rollout. No model generates code.
The reference C arm separately tests identification and prediction,
including when a reader chose a different experiment. Forecast choices
include all four answers and an undetermined option with a shifted key.

| Role | Copy /5 | Withhold /5 | Exact /5 | Noisy /5 | Chosen law /20 | C law /20 | Forecast /20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Quotes | 5 | 1 | 0 | 1 | 5 | 4 | 5 |
| Charts | 5 | 0 | 1 | 0 | 4 | 5 | 4 |
| Momentum | 5 | 2 | 2 | 1 | 2 | 2 | 6 |
| Tape | 5 | 1 | 0 | 1 | 4 | 4 | 4 |
| Scanner | 5 | 0 | 2 | 1 | 5 | 5 | 4 |
| Alerts | 5 | 1 | 2 | 1 | 4 | 4 | 5 |
| **Total** | **30** | **5** | **7** | **5** | **24** | **24** | **28** |

The total row uses denominators 30 and 120. Only 11/120 C cases had both
the law and forecast correct. Of 450 conditional law questions, 83 were
answered correctly including justified abstentions. The constant digit
zero control scores 24/120 on both law measures and forecasts, 90/450 on
conditional questions. The exact elimination control passes all criteria.
These comparisons are descriptive. No IID or significance claim.

**Post hoc sensitivity check.** In 22 of 30 fixed role/menu combinations
the law response stayed constant across all four C readings. The other
eight used only two distinct answers. The exact and noisy design choices
were identical in 23/30 and both optimal in 0/30. Run
`python -m research.agpi001.diagnostic` to reproduce. A copy check does
not establish arithmetic or instruction comprehension. These small models,
raw completion prompts, forced choices and shared weights limit inference.
The study measures closed-set recovery in a synthetic system. It cannot
establish open-ended law discovery or performance of larger agents.

## Reproduce from the repository root

With Python 3.12, repository requirements and Lean 4.19.0 on PATH:

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi001/check.sh
python -m research.agpi001.diagnostic
```

[Replay.lean](Replay.lean) checks a hand-entered observation table against
the force functions, decodes raw digit scores, composes trials and recomputes
counts and verdict. The shell script compares both implementations per role.
Python checks the ordered keys and prompt hashes. Lean proves mathematical
claims, not authenticity of the observations. Both implementations share
an author. No external reproduction claimed.

For fresh collection, use the pinned weights, llama.cpp b6062 CPU build,
headers and compilation commands in [the existing setup script](../parallax/wild/rerun.sh).
Run its setup through the compiler line from the repository root in a
temporary shell, replacing the final Python invocation with:

```sh
python -m research.agpi001.collect "$work/probe" "$work/weights" /tmp/new-agpi001.csv
python -c "from research.agpi001.score import report,Path; print(report(Path('/tmp/new-agpi001.csv')))"
```

The output must be a new file. The three weight digests are checked by
the collector. Each block has 230 fresh-context prompts. The six roles
use Qwen2.5 0.5B, Qwen3 0.6B and SmolLM2 360M twice each in that order.
One 23-question block per rotation consists of a copy, two designs,
one passive question, 15 conditional law questions and four forecasts.
Digits 0–4 compete after rounding logits to millionths. Ties go to the
lowest digit. The best of ten digits was outside the menu 26 times and
there were no constrained top ties. All 690 prompts counted. Different
builds can change scores. Preserve new data separately.
