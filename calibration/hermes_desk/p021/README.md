# PARALLAX-021 · Active ontological expansion

[Hypothesis](../../../hypotheses/H-0021.yaml) · [Preregistration](../../../prereg/PRE-0020.yaml) · [Result](../../../results/RES-0017.yaml) · [Local calls](calls.jsonl)

**One agent found a genuinely useful conditional plan. It lost the
advantage when both menus were reversed.** In the linked case, tape
(Qwen2.5 0.5B) distinguished all six possible laws. No fixed pair of
experiments can distinguish more than four. With the menus reversed
it distinguished four. None of the 36 role–case pairs beat the best
fixed design in both presentations.

The [registered prediction](../../../hypotheses/H-0021.yaml) was refuted.
With the tool's predictions visible, agents identified 114 of 258 laws
in forward order and 99 of 258 in reverse. Exact uniform sampling averages
102.27 per order. The hypothesis required both orders to exceed that
baseline and one repeatable strict win. Neither condition held.

### Reconstruct the winning decision

In the offline replay, open sample 01, select **Formulas + predictions**
and load **tape**. Its first setting was (+1, −1, −1). A gap of −1
prompted (0, +1, 0) and +1 prompted (−1, 0, 0). Either extreme reading
already identified a single law. Reverse the order and load tape again.
The new first setting (+1, −1, 0) gives exactly the same first split.
This time the agent picked (+1, 0, 0) for both ambiguous readings.
The difference arose in the follow-up.

## Try two experiments

From the repository root with Python 3.12, build the offline lab and replay
the recorded decisions. These commands need only the standard library.

```sh
python -m calibration.hermes_desk.p021.view experiments.html
python -m calibration.hermes_desk.p021.benchmark > scores.json
python -m calibration.hermes_desk.p021.diagnostics
```

Open `experiments.html`. In the first sample, choose run A in forward order.
It sets the three preparations to (−1, +1, +1). The sensor reads a gap
S = Y − X. Initially the first two channels were always equal and the
observed gap matched both. Out of 588 distinct candidate functions, these
six survived every observation.

| First gap | Remaining explanations | Next preparation | Predictions in listed order |
| ---: | --- | --- | --- |
| −3 | 2A − B | Stop | — |
| −1 | A, AB² | C at (−1, 0, −1) | −1, 0 |
| +1 | B, A²B | E at (0, +1, 0) | +1, 0 |
| +3 | 2B − A | Stop | — |

Try swapping C and E. Now both surviving laws in each ambiguous branch
predict zero. Exactly the same set of follow-up settings goes from
**6/6 to 2/6** depending on which reading triggers which experiment.
The best fixed pair identifies four. Select any role to load and edit
its actual choices. The human interface also shows group sizes for
teaching. Agents received only the prompts in [protocol.py](protocol.py).

The fastest start is a trap. Run C resolves three laws immediately,
but even the best follow-up can only bring that total to four. Every
setting with three immediate hits has this limitation. Run A resolves
only two immediately and still allows perfect identification.

## Who does what?

The previous [PARALLAX-020 experiment](https://github.com/DeepNeuron/open-recursion/pull/214)
tested direct synthesis. Here the simulator supplies a bounded symbolic
assistant. This changes the task. A comparison of headline scores across
experiments cannot estimate the causal effect of giving agents a tool.

1. **Search** enumerates 8,116 expressions over A, B, C and zero with
   addition, subtraction or multiplication to depth two. It collapses
   equivalent expressions on the 27 settings and filters the 588 functions
   by initial exact readings. All six cases have multiple survivors.
2. **The agent** chooses a preparation from ten accessible, unmeasured
   settings. In one arm it sees surviving formulas. In the other it also
   sees each law's numerical prediction for each setting. Neither prompt
   ranks the settings. Reversing both menus changes the letter-to-setting
   map and order of formulas together.
3. **The simulator** branches over every possible first reading. A unique
   survivor stops automatically. Otherwise a fresh call sees the chosen
   setting, observed gap and updated candidates, and selects one of nine
   unused settings. All worlds with identical history share that decision.
   The number of calls therefore differs from the number of paths.
4. **Scoring** gives one point per true law ending alone in a leaf. A
   two-law tie earns zero. Each candidate is the truth once within its
   case. Scores pool paths, so large candidate sets have more weight.
   The tool predicts sealed gaps only where all surviving laws agree.
   The true function is always included, so these forecasts measure
   coverage. Correctness on the covered subset is guaranteed by design.

### What two measurements can buy

| Case | Initial readings | Laws | Sealed settings | Uniform mean | Best fixed | Best adaptive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| linked | 9 | 6 | 8 | 3.67 | 4 | 6 |
| gated | 9 | 8 | 8 | 3.96 | 6 | 8 |
| product | 9 | 4 | 8 | 1.38 | 2 | 4 |
| squared | 9 | 4 | 8 | 1.13 | 2 | 4 |
| balance | 7 | 12 | 10 | 4.16 | 7 | 8 |
| curve | 9 | 9 | 8 | 2.76 | 5 | 6 |

With no measurement, none of the 43 paths is unique. The uniform baseline
averages all 45 unordered pairs without replacement. Fixed optimization
selects the best pair separately for each case before any outcome.
Adaptive optimization tries each first setting, maximizes the number of
singleton leaves separately for each possible reading and sums those
maxima. All plans have the same two-measurement cap. The test suite
independently enumerates complete contingent strategies.

Cases and accessible pools were selected to give adaptation a strict
advantage. Sealed settings distinguish the candidates and are never
available for acquisition. The two hardest cases cannot always be solved
within budget. The fixed and adaptive optima are 26 and 36 out of 43
per role. Uniform expectation is 767/45 per role.

## Recorded choices

One pass made 387 fresh calls. The 144 first choices led to 243 unresolved branches. The local clients counted 119,762 prompt and 774 completion tokens. Summed request time was 406.059 seconds under concurrent load.

Each row pools 258 possible paths from 36 policies. The same starting decision is shared by all possible truths in one policy. The six roles share three model files.

| Search output | Order | Unique after one | Unique by two | Runs | Mean survivors | Sealed gaps predicted | Abstained |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| formulas | forward | 40 | 111 | 476 | 2.50 | 1624 | 584 |
| formulas | reverse | 45 | 92 | 471 | 2.55 | 1443 | 765 |
| predictions | forward | 45 | 114 | 471 | 1.98 | 1630 | 578 |
| predictions | reverse | 47 | 99 | 469 | 2.55 | 1463 | 745 |

### Did using the reading help?

A policy can react to a changed reading only if at least two readings need a second run. “Changed” counts distinct follow-ups within such a policy. “Gain” requires strict improvement over the best constant second setting given the same first choice. The final column compares against the best fixed pair with either setting free.

| Arm | Order | Eligible | Changed | Gain | Beat any fixed pair |
| --- | --- | ---: | ---: | ---: | ---: |
| formulas | forward | 27 | 2 | 0 | 0 |
| formulas | reverse | 16 | 2 | 0 | 0 |
| predictions | forward | 27 | 4 | 1 | 1 |
| predictions | reverse | 16 | 6 | 0 | 0 |

### Role breakdown

Each cell counts exact identifications out of 43. F and R denote forward and reverse.

| Role | Model | Formulas F | Formulas R | Predictions F | Predictions R |
| --- | --- | ---: | ---: | ---: | ---: |
| quotes | qwen | 18 | 13 | 18 | 15 |
| charts | qwen3 | 18 | 18 | 18 | 18 |
| momentum | smol | 17 | 13 | 19 | 17 |
| tape | qwen | 20 | 13 | 21 | 13 |
| scanner | qwen3 | 20 | 18 | 19 | 18 |
| alerts | smol | 18 | 17 | 19 | 18 |

### Descriptive diagnostics added after registration

Permute the chosen follow-ups among unresolved first readings within each tree, keeping the same settings. Average over every permutation, including the original. This breaks the action-to-reading link wherever choices differ. The last two columns count first-choice agreement across reversed menus out of 36.

| Arm | Shuffled F | Shuffled R | Same letter | Same physical setting |
| --- | ---: | ---: | ---: | ---: |
| formulas | 111.00 | 91.83 | 29 | 0 |
| predictions | 110.50 | 100.00 | 29 | 0 |

Different settings can divide the laws into the same groups. Ignoring
the labels of the readings, only 4/36 first partitions were preserved
with formulas alone and 5/36 with predicted readings. Thus the frequent
reuse of a letter did little to preserve which laws could be distinguished.
Reversing settings and formulas together prevents attribution to either
change alone. Shuffling follow-ups reduced the forward prediction score
by 3.5 in expectation and increased the reverse score by one. A single
successful policy is weak evidence of reliable experimental design.

## Repeat the live run

Use the [Hermes setup](../README.md#repeat-local-inference) with its three
pinned GGUF files, the Python 3.12 environment, llama.cpp b6062 on CPU
and free loopback ports 17401–17403. The local models are Qwen2.5 0.5B
Q4_K_M (qwen), Qwen3 0.6B Q8_0 (qwen3) and SmolLM2 360M Q8_0 (smol).
The collector uses the Hermes 0.19.0 auxiliary client, greedy decoding,
seed 73 and a grammar allowing only legal experiment letters. Run once
to a new path. Preserve any partial log.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p021.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p021.benchmark fresh.jsonl
python -m pytest tests/test_parallax_021.py -q
```

The log records task, model, message and grammar digest, answer and usage.
Replay reconstructs each outcome branch from the earlier choice. The
result manifest pins the original bytes. Timings depend on local load.
This is an author-run test of six bounded selection policies, with no
claim of independent replication. The agents can choose settings. They
cannot change the sensor vocabulary, algebra or measurement budget.

## A proof question for the next experiment

A policy maps a candidate law to its observed transcript. Two laws are
equivalent if they produce the same transcript. A sealed prediction is
justified exactly when its value is constant on that equivalence class.
For a whole target observable, this asks whether it factors through the
map from laws to **reachable** transcripts.

A future Lean exercise could prove that criterion, then search for maps
that also preserve a specified physical operation, such as composing two
preparations. A quotient of sets alone does not give that stronger
property. It needs a well-defined operation on equivalence classes.
The swapped follow-ups above give a finite counterexample to assuming
that using the same instruments preserves distinguishability. No formal
proof or mechanism discovery is claimed here.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run finite study. Shuffle, interface and proof question are descriptive follow-ups.
```
