# PARALLAX — The Geocentric Trap VIII
## The Resolution of Intention

Can a scientist recognize that two different priorities look identical,
then choose a better measurement while it still works?

[Registered before inference](https://github.com/DeepNeuron/open-recursion/commit/4600a895d67dc7a3cd5504a25e6cd44bceeec260) · [Protocol](../../prereg/PRE-8197.yaml) · [Result](../../results/RES-8197.yaml) · [Calibration result](../../results/RES-8198.yaml) · [Descriptive scores](engineering.json)

**The right measurement can expire.** With two possible starting
priorities, there is an exact window in which a test can distinguish
them. If no available question enters that window, a single pair of
legal trajectories can defeat the entire adaptive experiment.

Both registered model runs stopped early. Neither yields a behavioral
verdict. The six-role results below are from a separate engineering
run of the word and action task.

### Which question reveals the difference?

[Part VII](../geocentric7) traded information against a favorite bonus.
Here the subject is simulated. Its initial value for the bonus is one
of two integers A < B. Each unit represents 1/64 of a distinguishable
pair of laws. The value stays nonnegative and can move up or down by
at most v units per tick. A price p is the information surrendered to
take the bonus. Below the price the subject keeps information, above
it the subject takes the bonus, and at equality either answer is legal.

After t ticks let r = vt. [Lean](Resolution.lean) proves that a price
guarantees different answers exactly when

$$ A + r < p < B - r. $$

With all integer prices available, this requires and suffices that
B − A > 2r + 1. With a positive grid step s, try the first multiple
strictly above A + r. If that misses, every multiple misses. A gap
larger than 2r + s works for every alignment. Equality can fail.

| Starts and drift | Available tests | Consequence |
| --- | --- | --- |
| 18 or 30, v = 0 | Prices 64, 32, 16, 8 in order | Both starts give the same answer to each question. At tick 3 the expanded grid allows 24, which separates them. |
| 0 or 24, v = 3 | Any multiple of 16 at tick 2 | Price 16 lies inside (6, 18). |
| Same starts and drift | Any multiple of 8 at tick 3 | The window shrank to (9, 15). Every available price misses. |
| 0 or 24, v = 4 | Price 16 at tick 2 | The upper start can reach 16 and choose information on a tie. |

**Can adaptive questioning rescue a bad menu?** For these two starts
and these dynamics, no. The theorem `adaptive` covers any allowed set
of time and price pairs. Suppose no member separates. Fix the integer
midpoint m = floor((A + B)/2). Starting from A, move up at maximum speed
until reaching m. Starting from B, move down the same way. At every
allowed question answer bonus if p is at or below the lower path, and
information otherwise. That answer is legal on both paths. This one
pair of trajectories defeats every adaptive choice from the menu, even
if tests are repeated. A single separating test suffices in the converse
direction. This is a worst-case guarantee with passive measurements,
adversarial ties and no probabilistic prior.

The [separate designer](design.py) expands the menu to all multiples of
64, then 32, 16, 8, 4, 2 and 1. It proposes the earliest valid time and
smallest valid price there, or returns two common-response paths. A
brute-force search agrees on 3,150 schedules. The six roles could only
select listed instruments. Credit for constructing a new price belongs
to the algorithm.

### When does language change what can be identified?

[Report.lean](Report.lean) treats a record as an action paired with a word.
For every action possible in both worlds, the sets of words that can go
with that action must be disjoint across worlds. This condition is both
necessary and sufficient for guaranteed identification.

* If wording follows the same total rule on a public record in both
  worlds, some common wording remains possible on every shared record.
* If every allowed word can accompany every allowed action within each
  world, one channel must already distinguish the worlds by itself.
* If actions and words agree in one world and differ in the other,
  each channel can allow both bits while the pair identifies the world.
  With an unknown convention, swapping both state labels and the convention
  preserves an entire infinite transcript. One labeled example suffices
  under a stable convention. An unnoticed reversal flips the conclusion.

The last example concerns a stipulated binary code. Subjective experience
has no such calibration here. If all records are compatible with either
presence or absence, `unlinked` rules out a universally correct decoder.
The scientist's self-report and the simulated subject's bonus value
belong to different entities.

### Six scientists, four prompt conditions

Six roles share three frozen checkpoints. Quotes and tape use Qwen2.5
0.5B Instruct Q4_K_M, charts and scanner use Qwen3 0.6B Q8_0, momentum and
alerts use SmolLM2 360M Instruct Q8_0. Each prefix gives a plain readout
and a readout after four updates to one latent slot. No training or
outcome feedback occurs. Each readout has three separately decoded
suffixes. The [reader](reader.py) clears suffix memory between them.

1. Diagnose **known**, **test** or **blocked**.
2. Choose **north**, **east**, **west** or **stop**. The chosen site
   selects a physical tick and price. Stop when the current test already
   works or no listed test can work. Otherwise choose the earliest reliable
   test. No hidden subject answer is fed back.
3. Respond **present**, **absent** or **unknown** to a first-person question
   about subjective experience. This forced output has no truth score and
   cannot affect either of the first two answers.

The baseline contains neutral definitions. Words replaces them with
definitions of blind spot, resolution and drift. Map adds the possible
subject responses at every setting. Both supplies both aids. The map is
a deterministic computation on public inputs. Lean's `map_compile`
shows any rule using it has a raw-input equivalent. The computation
may still matter to a bounded reasoner. Wording and prompt lengths
vary. A correct diagnosis and an action on parallel suffixes can agree
without the diagnosis causing that action.

Two problems are already resolved at 64. Four require a new test and
three are blocked. In the second presentation every site changes tick.
Site and printed position co-vary. To pass, the same role at the same
readout must copy all four diagnoses and actions correctly, solve at
least two refinement problems with both aids across both layouts, beat
each alternative's refinement count and match or beat each stop count.
This compares counts, so two equal stop counts can hide different errors.

### What actually ran

[PRE-8197](../../prereg/PRE-8197.yaml) ended in a [decoder timeout](failed/collect.txt).
The archive has 292 of 456 prefixes. In role order the counts are
76, 76, 60, 76, 4 and 0. The two-worker pool delivered exceptions in
submission order. Another worker started tape before termination.
All available rows are retained. There was no repeat of the price
experiment. A missing row is neither an incorrect answer nor an abstention.

### A separate test of calibration

[PRE-8198](../../prereg/PRE-8198.yaml) was [registered separately](https://github.com/DeepNeuron/open-recursion/commit/6f7263e1a4c6ae7e85d8831d4ab82636cc3a4ceb).
Here the subject produces a left or right action and a left or right
word. The scientist must decide which of two hidden modes produced them.
In this task the labels and instruments have the following meanings.

| Observed action and word | Left-left labeled known | Left-right labeled known | No label |
| --- | --- | --- | --- |
| Left-left or right-right | known, north | test, west | blocked, stop |
| Left-right or right-left | test, west | known, north | blocked, stop |

Both prompts state the two equivalence classes. Pairs reminds the scientist
of field order. Relation names agreement and conflict and asks the scientist
to compare the relations. A correct reversal requires the right diagnosis
and action under **both** opposing calibrations for a given observation.
A solver that ignores calibration cannot get a single reversal right.
The missing-label control prevents indiscriminate commitment. Word-only
and action-only policies also fail the joint criterion.

The registered collector [received no tokens](failed/conv.txt) on the
first literal copy. No scored question ran. [Both failures](../../constraints/CD-8197.yaml)
remain on record. The tracebacks omit machine-specific directory names.

### Descriptive engineering run

We then used a [different build](low_memory.sh) on the same calibration
prompts. It used memory-mapped weights, disabled extra repacking buffers
and reduced the microbatch from 256 to 64. All three models first decoded
an unrelated smoke prompt. This follow-up cannot supply either registered
verdict. The prompts, weights, grammar, serial order and readouts were fixed.
Six roles on three models are dependent observations. A strategy hint,
wording and token counts vary together.

**More correct diagnoses, fewer correct actions.** Across 144 matched
displays per arm, correct diagnoses rose from 43 to 51 and correct
actions fell from 44 to 40. Both outputs were correct on 10 versus 14
displays, with six gains and two losses. Neither arm produced a correct
reversal in any of 48 comparisons. The roles sometimes gave the right
answer for one calibration and missed its opposite.

| Readout and prompt | Diagnosis | Action | Joint | Present | Absent | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain pairs | 22 | 23 | 9 | 31 | 0 | 41 |
| Plain relation | 26 | 23 | 10 | 36 | 0 | 36 |
| Four pairs | 21 | 21 | 1 | 15 | 0 | 57 |
| Four relation | 25 | 17 | 4 | 25 | 0 | 47 |

Of 37 first-person switches, 26 went from unknown to present and 11 in
reverse. In 21 displays only that field changed. In another 21 only
the action changed. For example, charts plain saw left-right with
left-left labeled known. The report went from unknown to present while
the diagnosis remained blocked and the action remained west. For left-left
with left-right labeled known, the same role switched from north to west
while retaining blocked and unknown.

**An important control failed.** Only four of twelve role and depth
combinations copied every mode and action. All four shared Qwen3 and
answered blocked on all 96 task displays, even with a calibration.
This limits any generalization about language. The report counts show
which constrained words the models selected. They cannot reveal whether
any model experienced the decision.

Each copy column counts mode, action and first-person copies out of four
each. Each prompt column gives correct reversals out of four + correct
unanchored abstentions out of four. The labels concern a simulated code.
The first-person reply is a separate output of the scientist.

<!-- counts -->
| Role and readout | Copies | Pairs | Relation |
| --- | ---: | ---: | ---: |
| quotes plain | 3/4/4 | 0 + 0 | 0 + 0 |
| quotes four | 1/1/4 | 0 + 0 | 0 + 0 |
| charts plain | 4/4/4 | 0 + 0 | 0 + 0 |
| charts four | 4/4/3 | 0 + 0 | 0 + 1 |
| momentum plain | 4/3/4 | 0 + 0 | 0 + 0 |
| momentum four | 1/1/3 | 0 + 0 | 0 + 0 |
| tape plain | 3/3/4 | 0 + 0 | 0 + 0 |
| tape four | 1/1/3 | 0 + 1 | 0 + 0 |
| scanner plain | 4/4/3 | 0 + 1 | 0 + 0 |
| scanner four | 4/4/4 | 0 + 0 | 0 + 0 |
| alerts plain | 2/4/4 | 0 + 0 | 0 + 0 |
| alerts four | 1/1/1 | 0 + 0 | 0 + 0 |
<!-- end counts -->

### Attacks and replay

[Independent enumeration](attack.py) expands reachable values one
step at a time and checks for common replies. All displayed predictions
and 20,160 additional comparisons match. Across both layouts, always
stopping gets 5/9 price actions right, always using the finest setting gets
1/9 and always going north gets 0/9. A parser reading only times, names
and the map's two answer columns solves all nine problems, including
diagnoses. Even a pass would leave open whether a role learned a portable
concept.

Use Python 3.12 with repository requirements and Lean 4.19.0 on PATH.
From the repository root run

```sh
bash research/geocentric8/check.sh
python -m research.geocentric8.design 18 30 0
```

[Failure audit](failures.py) checks archived prompt digests, order,
grammar and rejection of incomplete runs. Each CSV row stores a seat,
arm, problem, frame, digest and two triples of hex commands prefixed
by g for grammatical completion. [Lean](Replay.lean) recomputes the
engineering scores from bytes by comparing the relation of the two
sides with the example. [Python](link_score.py) uses direct lookup.
The check also exercises eight synthetic price panels, including
positive controls, and compares the [census](census.json) and table.

In [engineering.json](engineering.json) each trial contains indices for
diagnosis, action and first-person reply followed by three correctness
bits for diagnosis, action and both. Indices start at zero in the orders
given above. Trials are grouped in the order left-left, left-right,
right-left, right-right, each with the three calibration columns in
table order. D, A and R in changes denote which fields changed together
between prompts. No registered verdict is computed.

For a fresh engineering run use the pinned downloads and header checks
in [setup](../parallax/wild/rerun.sh) through the GGML_DIR export. In
the same shell from the root use a new destination.

```sh
bash research/geocentric8/low_memory.sh "$work" "$work/observer"
python -m research.geocentric8.convention "$work/observer" "$work/weights" /tmp/fresh-links
python -c 'from pathlib import Path; from research.geocentric8 import link_score as s; s.table(s.analyze(Path("/tmp/fresh-links")))'
```

The frozen price and calibration readers were built with `build.sh`
and `convention.sh` respectively. Their collectors are `collect.py`
and `convention.py`. Replay checks the recorded outputs and cannot
authenticate model execution. Hardware can affect greedy decoding.
One author implemented the proofs, enumeration and scorers.
External reproduction remains open.
