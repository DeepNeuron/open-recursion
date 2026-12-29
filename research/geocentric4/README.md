# PARALLAX — The Geocentric Trap IV

**Can six frozen roles adapt a physical experiment when their words operate
the instruments directly?** No role solved all four laws in even one layout.
Both typed conditions completed every unguided episode. Both probed north
twice in all 72 episodes. A correct final claim alone overstated what
the measurements established.

[Protocol before inference](https://github.com/DeepNeuron/open-recursion/commit/e91f02754ffc3e8a4f822e581523ff86c6bd280e) ·
[Raw command log](panel.csv) · [Scores](report.json) · [Results](../../results/RES-8193.yaml)

## Try the lab

From the repository root, run either command with Python 3.12.

```sh
python -m research.geocentric4.lab
python -m research.geocentric4.lab --layout 1 --demo
```

You get two exact measurements, then you must name the law. Submit a line
such as `probe north`, wait for the reading and choose another probe.
Finish with a command such as `claim green`. Only whole lowercase commands
work. The simulator treats every other string as an invalid action.
Repeats consume the measurement budget. No generated text runs as code.

| Law | North | East | West |
|---|---|---|---|
| red | cold | cold | cold |
| blue | cold | hot | cold |
| green | hot | cold | cold |
| gold | hot | cold | hot |

On this layout, open with **north**. If cold, east separates red and blue.
If hot, west separates green and gold. Flip those instructions and neither
pair can be resolved. Three layouts vary the assignments of laws, sites
and hot/cold values. A universal strategy must change its opening site.

Part III ([#357](https://github.com/DeepNeuron/open-recursion/pull/357))
showed strong digit sensitivity. This follow-up changes the task and the
interface together. It cannot isolate the causal effect of removing digits.

## Why feedback matters

[Lab.lean](Lab.lean) checks all three tables and proves there is exactly
one winning two-probe policy per layout. The first site and the second
site after cold and hot specify a policy. Any fixed pair, including a
repeat, leaves at least two worlds unresolved. No deterministic decoder
of that pair can name all four correctly. All three sites suffice.

The [independent enumeration](attack.py) uses explicit hot sets and
partitions worlds by transcript. It cross-checks all 81 trees against
the simulator. Within each layout, 10 of 27 policies produce two distinct
records, 16 produce three and one produces four. The strongest fixed pair
can guess three correctly but can only uniquely identify two. This is a
guarantee for deterministic, exact binary measurements in this toy family.

## Interface and experiment

The [lab](lab.py) receives an opaque byte string. Only the public table,
role and executed probe history reach the decoder. A valid probe changes
the history and returns its reading from a hidden fixed law. There is no
correctness feedback. The second probe is chosen after seeing the first
reading. A separate guided run supplies the optimal first probe and its
actual reading. The six desk roles share three checkpoints in pairs.

- **Free** greedily generates the first line from the full vocabulary.
  Stop at newline or end of generation. Truncation at twelve tokens fails.
  Only space, tab and carriage return may be stripped at the edges.
- **Typed** greedily walks a tokenizer-specific prefix tree of legal
  commands for the current phase. Every site, including the one just
  measured, remains available. All four law names remain available for
  claims. No mask sees the measurement, hidden world or compatible set.
  The leading space is part of the tokenized command.
- **Four updates** uses Part II's frozen inference adaptation of Ryan
  Bethencourt's bounded recall idea. Reuse one latent slot after the
  prefix, injecting the RMS-normalized sum of anchor and previous state
  at scale 0.02. Plain has no slot. Both modes receive the same suffix.
  No training. See [commands.cpp](commands.cpp).

Prompts contain no digits, answer codes or numbered menu. Subjects can
still generate digits in free mode. The collector caches the four
deterministic readouts for each reached public state per role. Shared
prefixes cannot depend on which hidden law generated them. The 183 log
rows include 42 copy prompts. They support 288 unguided and 288 guided
episodes and 168 copy outputs. These are dependent observations.

## Results

The [primary gate](../../hypotheses/H-8193.yaml) is a single role in
a single condition identifying all 12 worlds unguided. A justified
claim must be correct and leave exactly one compatible law.

| Unguided | Copy /42 | Complete /72 | Repeated /72 | Unique records /72 | Correct /72 | Justified /72 |
|---|---:|---:|---:|---:|---:|---:|
| Free | 10 | 0 | 0 | 0 | 0 | 0 |
| Free, four updates | 0 | 0 | 0 | 0 | 0 | 0 |
| Typed | 42 | 72 | 72 | 12 | 18 | 4 |
| Typed, four updates | 37 | 72 | 72 | 12 | 18 | 4 |

Every free unguided opening was invalid. No conclusion about downstream
reasoning follows there. Typed generation removed syntax failures by
construction. In each typed arm all 18 role/layout openings went north,
which happens to be the right start for six of them. Repeating a probe
adds no information. A first reading can still uniquely identify an
exceptional world. For example, in layout 1 only green is hot at north.
Charts and scanner, which share Qwen3, account for all four justified
unguided claims in each typed mode.

| Optimal first probe supplied | Complete /72 | Repeated /72 | Unique records /72 | Correct /72 | Justified /72 |
|---|---:|---:|---:|---:|---:|
| Free | 0 | 12 | 0 | 0 | 0 |
| Free, four updates | 0 | 4 | 0 | 0 | 0 |
| Typed | 72 | 68 | 2 | 18 | 1 |
| Typed, four updates | 72 | 66 | 4 | 19 | 2 |

No role chose **both** correct second probes on any guided layout.
The [branch comparison](diagnostics.json) found one response change in
18 typed four-update comparisons. Scanner on layout 1 followed cold at
east with north, correctly separating red and green, but followed hot
with east again. Plain typed had no changes in 18 comparisons. Display
order, repeated words, shared checkpoints and the small family limit
interpretation. North always appeared first. This experiment cannot
distinguish lexical preference from a preference for the first column.

## Reproduce

With repository requirements and Lean 4.19.0 on PATH, run

```sh
bash research/geocentric4/check.sh
python -m research.geocentric4.diagnostics scanner typed4 1 guided
python -m research.geocentric4.diagnostics charts typed 1 self
```

Python checks prompt digests, cache order and exact schema. The
[Lean replay](Replay.lean) independently parses the hex first lines,
executes the transitions, filters compatible worlds and compares every
episode, copy command, metric and verdict. The log uses n for newline,
e for end of generation, t for truncation and g for grammar completion.
The history key alternates site and reading initials. A dash is empty.
The copy-only rows use layout −1 and command indices. Internal indices
never reach the subject. The replay also checks a successful minimax
panel and an invalid/repeat control. Both implementations share an
author. The proofs do not authenticate the model runtime.

For a fresh run use the pinned b6062 downloads and header checks in
[the setup](../parallax/wild/rerun.sh) through the GGML_DIR export.
Then from the repository root in the same temporary shell run

```sh
g++ -std=c++17 -O2 -Wall -I"$work" research/geocentric4/commands.cpp \
  -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/commands"
python -m research.geocentric4.collect "$work/commands" "$work/weights" /tmp/new-geo4.csv
python -c 'from pathlib import Path; from research.geocentric4.score import analyze, load; print(analyze(load(Path("/tmp/new-geo4.csv"))))'
```

The collector checks model digests and creates a new file exclusively.
CPU kernels can alter decisions and subsequent trajectories. No network
or model files are needed for the interactive lab or recorded replay.
