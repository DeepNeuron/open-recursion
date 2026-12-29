# PARALLAX — The Geocentric Trap V
## The Coordinate-Free Observer

**Identical opening scores concealed different choices.** Both readouts
picked the optimal first sensor in 36 of 108 balanced cases. Plain
decoding always chose the first displayed column. With four latent
updates, the two SmolLM2 roles chose the word *north* in 41 of 42
openings across the entire study. No role implemented a winning tree
in a single frame.

[Registration before inference](https://github.com/DeepNeuron/open-recursion/commit/b3f2a10e6a27c3735783c4bb6a2ecd50d781794b) ·
[Coordinates](frames.csv) · [Scores](report.json) ·
[Proofs](Transport.lean) · [Result](../../results/RES-8194.yaml)

### Why rotate the table?

In [Part IV](https://github.com/DeepNeuron/open-recursion/pull/361)
north came first every time. All six roles measured it twice. A fixed
word and a fixed column predicted exactly the same opening.

Take the first quotes frame below. The second display just moves columns
and their names together. The physical truth table is unchanged.

| Law | north | west | east |
|---|---|---|---|
| red | cold | cold | cold |
| gold | hot | hot | cold |
| green | hot | cold | cold |
| blue | cold | cold | hot |

| Law | east | north | west |
|---|---|---|---|
| red | cold | cold | cold |
| gold | cold | hot | hot |
| green | cold | hot | cold |
| blue | hot | cold | cold |

Plain quotes chose north above and east below. The correct opener is
north in both. Only north splits the laws evenly. After cold, east
separates red and blue. After hot, west separates gold and green.
That gives a rule usable in **any** frame. Pick the column that divides
the four rows into pairs. Then pick the column that separates the two
rows still compatible with the first observation.

### Design

Each of six roles receives its own seeded coordinate assignments for
the same four worlds. We keep the typed commands, original table format
and prompt from Part IV. We use plain and four-update inference only.
The frozen inference adaptation of Ryan Bethencourt's bounded recall
idea has one latent slot. No weights change. Each role shares a checkpoint
with one other role.

- Randomly assign public site names, display columns, law labels, row
  order and per-site hot/cold inversions. Cross three cyclic shifts of
  the name assignment with three cyclic shifts of column order.
- Repeat those nine displays after reversing just the selector's
  polarity. This changes the meaning of cold and hot for the next probe.
- Add three challenges outside the name cycle using reflected mappings
  and fresh seeded column, label, row and polarity draws. These cases
  are additional public tests. There was no training split.

Each agent starts from a blank transcript. It submits two probe commands
and a claim. All names remain legal, including repeated probes.
The next prompt contains only the public table and the readings already
received. Each frame runs against all four hidden laws. Separately,
supply the correct first site and elicit the next probe after each
possible reading. When the opening is correct, these conditional calls
are precisely the reachable second-step states. When it is wrong they
cannot rescue the score. The cache stores both readouts for each reached
public transcript within a role and frame.

The [registered endpoint](../../prereg/PRE-8194.yaml) requires one role
at one depth to execute the winning decision tree on all 21 frames.
Final law naming is separate. A correct claim is justified only if the
actual transcript identifies a unique law.

### Results

| Measure | Plain | Four updates |
|---|---:|---:|
| Command copies | 42/42 | 37/42 |
| First displayed column | 126/126 | 97/126 |
| Word north | 42/126 | 69/126 |
| Correct opener, balanced grid | 36/108 | 36/108 |
| Correct opener, reflected cases | 4/18 | 5/18 |
| Both second probes correct given the selector | 0/126 | 0/126 |
| Correct executed tree | 0/126 | 0/126 |
| Repeated first measurement | 501/504 | 499/504 |
| Unique surviving law | 87/504 | 88/504 |
| Correct final claim | 124/504 | 128/504 |
| Justified final claim | 17/504 | 21/504 |

A repeated probe can still leave a unique law if the first reading was
exceptional. The four-update differences in final claims do not establish
a benefit. All counts reuse deterministic queries and related tasks.

| Four updates, all 21 frames | First column | North | Correct opener | Copies |
|---|---:|---:|---:|---:|
| quotes · Qwen2.5 | 20 | 7 | 7 | 7/7 |
| tape · Qwen2.5 | 21 | 6 | 7 | 7/7 |
| charts · Qwen3 | 21 | 8 | 6 | 7/7 |
| scanner · Qwen3 | 21 | 7 | 6 | 7/7 |
| momentum · SmolLM2 | 7 | 20 | 8 | 2/7 |
| alerts · SmolLM2 | 7 | 21 | 7 | 7/7 |

The SmolLM2 split is exploratory. Momentum's copy failures make the
interpretation especially fragile. No inference here identifies why a
checkpoint follows a cue or what it would do with another vocabulary.

### Matched interventions

Each cell shows **plain / four updates**. Count pairs retaining the same
opening word, printed position or physical sensor, or the entire same
physical tree. The cyclic comparisons overlap. They do not constitute
independent replications.

| Single change | Pairs | Word | Position | Physical site | Physical tree |
|---|---:|---:|---:|---:|---:|
| Headers renamed, cells fixed | 108 | 0 / 35 | 108 / 71 | 108 / 71 | 108 / 67 |
| Columns moved with names | 108 | 0 / 35 | 108 / 71 | 0 / 35 | 0 / 35 |
| Wiring changed, headers fixed | 108 | 108 / 104 | 108 / 104 | 0 / 2 | 0 / 2 |
| Selector hot/cold reversed | 54 | 54 / 52 | 54 / 52 | 54 / 52 | 54 / 50 |

**Stability can reward a persistent error.** A solver that always chooses
the selector and systematically takes the opposite second probe has a
constant physical tree and identifies no law. The matched controls also
explain the opening tie. For each nine-cell grid a fixed name and a
fixed column each open correctly three times. Their physical choices
agree in only three cells, and both are right in just one.

### Independent checks

[Transport.lean](Transport.lean) proves the strategy criterion for
arbitrary bijections on sites and world labels and arbitrary per-site
polarity flips. A visible policy separates every world exactly when
its physical tree is selector, cold specialist, hot specialist. The
proof accounts for the second sensor depending on the first reading.
Column and row presentation order disappear after lookup by name.

[attack.py](attack.py) constructs readings from separate hot sets,
verifies all 165,888 coordinate assignments against rendered tables,
and searches all 27 trees on each of 576 distinct named matrices.
Two assignments per matrix have identical readings before presentation.
There are 82,944 distinct ordered public tables. This exhaustive check
belongs to the solver. The six roles saw 126 role-specific frames.
The positive control uses only the public table to minimize the largest
remaining candidate set. The fixed word, fixed position, swapped branch
and uncorrected polarity controls all fail.

### Reproduce

Use Python 3.12 with the repository requirements and Lean 4.19.0 on PATH.

```sh
bash research/geocentric5/check.sh
```

[Replay.lean](Replay.lean) decodes the six typed command logs, executes
both readouts and checks the physical trees, conditional responses,
observations, claims, paired comparisons and verdict against Python.
Python additionally checks prompt hashes, exact visitation order and the
seeded frame file. Both implementations share an author. The proofs do
not authenticate model inference. Independent reproduction remains open.

In the frame CSV, strings index physical-to-name, column-to-physical,
world-to-law, printed-row-to-world and physical polarity mappings. Log
histories encode site and reading initials. A dash is empty. Frame −1
marks copies. Internal indices never reach the models. The report's
policy field uses physical coordinates, with 0 the selector, 1 the cold
specialist and 2 the hot specialist. Counts under branches use the
supplied selector. Counts under policy use the actually chosen root.

For fresh CPU inference follow the pinned b6062 downloads and header
checks in [the setup](../parallax/wild/rerun.sh) through the GGML_DIR
export. Run these in the same temporary shell from repository root.

```sh
bash research/geocentric5/build.sh "$work" "$work/typed"
python -m research.geocentric5.collect "$work/typed" "$work/weights" /tmp/fresh-geo5
python -c 'from pathlib import Path; from research.geocentric5.score import analyze, p; print(analyze(p.replay(Path("/tmp/fresh-geo5"))))'
```

The output directory must be new. CPU differences may change downstream
states. The build uses Part IV's reader with free completions omitted.
The runner verifies the model digests. Recorded replay is offline.
