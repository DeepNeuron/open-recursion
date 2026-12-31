# ANABASIS-013 · The Geometry of Ontological Self-Revision

[012](https://github.com/DeepNeuron/open-recursion/pull/462) allowed a
present event to inherit from several earlier events. A reader restricted
to one predecessor gave 69 confident wrong answers. Here the reader starts
with that restriction. Can it derive a useful alternative and reopen the
old cases without receiving corrected labels?

**In this model, yes.** The reader synthesizes a rule for combining event
responses. The rule changes what counts as a possible causal history.
An archive of past verdicts alone can be too lossy to apply the revision.

[Hypothesis](../../hypotheses/H-9329.yaml) · [Plan](../../prereg/PRE-9329.yaml) ·
[Result](../../results/RES-9329.yaml) · [Panel](report.json)

## One old judgment, two different pasts

Suppose an old reader decided that B alone fed the present. Consider two
archives. The rows give all active earlier events and the observed output
when a single event is pulsed. The earlier network can relay a pulse.

| Pulse | Archive I | Archive II |
|---|---|---|
| A | A active, output 0 | A and B active, output 1 |
| B | B active, output 1 | B active, output 1 |
| C | C active, output 0 | C active, output 0 |

The old language contains four response functions. The present can be
silent, copy A, copy B or copy C. Only copying B fits either archive.

Now suppose a separate calibration establishes that either of two inputs
can activate the present. In I the direct contributors can only be B.
In II they can be B alone or A together with B. Silencing B and pulsing A
distinguishes them. In particular, the change of language can legitimately
turn certainty into uncertainty **before** any new evidence about that
particular past arrives. The old label B cannot tell the reader which
of these two revisions is warranted.

## How the reader changes language

A response word lists the output for every clamped input pattern. An
operational self is the set of slots whose isolated activation can change
that output from baseline. This measures direct causal contribution under
the supplied intervention semantics. Personal identity remains open.

1. A calibration device is idle at zero. Pulsing A alone or B alone
   activates it. C alone does nothing. No old response word fits, even
   with an arbitrary unary recoding. Reset and single-source controls
   keep their original language.
2. The [reader](reader.py) tries every binary truth table on every ordered
   pair of old terms, including repetitions. Two tables survive. Their
   operand order is immaterial. Both implement the first three entries
   0, 1, 1 in input order 00, 01, 10, 11. The remaining entry has posterior
   probability 1/2 or 1/4 of being high under the two registered priors.
   The calibration evidence so far cannot choose between them.
3. The cheapest separating clamp turns A and B on together. A high
   answer selects union (OR). A low answer selects cancellation (XOR).
   The selected table has posterior probability one within this family.
   The reader does not receive an operation name. It closes the old words
   under pointwise application of the table until no more words appear.
   For n slots the result has exactly 2^n distinct words in both cases.
4. Re-evaluate the original activation rows, keeping every compatible
   word. When ambiguity remains, ask the singleton clamp minimizing the
   larger remaining branch, breaking ties by mask. The reported supports
   are possibilities, with no uniform weighting of histories assumed.

The experimenter supplies slots, a distinguished present, reliable clamps,
a failure trigger, the ability to search binary tables and the idea of
reusing a rule across events. The program synthesizes the operation inside
this framework. It does not invent the entire framework, change its own
code, infer a biological self or settle whether the operator persisted.

## Frozen transfer

[Registration](https://github.com/DeepNeuron/open-recursion/commit/0f5e6445d6673bc9f07083cab6ea5681096a4887)
preceded [calibration](calibration.py). The [frozen tables, reader and scorer](https://github.com/DeepNeuron/open-recursion/commit/60021052d3a6f5a3076c99b6bfa2b3bb1579881a)
preceded replay. All six pair placements and rule combinations used one
additional joint test each. All four controls avoided revision.

We replay all 200 labelled acyclic networks from 012, then hold earlier
propagation fixed and replace the present response with parity. The
[comparison solver](bench.py) counts active contributors directly over
candidate subsets. It agrees with the synthesized language at every
prefix. Both implementations share an author. The 400 cases are a finite
enumeration, not independent observations or an external replication.

| Measure | Union | Cancellation |
|---|---:|---:|
| Old contradiction | 31 | 100 |
| Old unique but wrong | 69 | 0 |
| Old correct answer retained in support | 100 | 100 |
| Ambiguous after revision, before further tests | 126 | 0 |
| Exact final contributor set | 200/200 | 200/200 |
| Supports matched across replay prefixes | 386/386 | 200/200 |
| Output predictions after resolution | 1,600/1,600 | 1,600/1,600 |
| Four-slot transfer | 256/256 | 256/256 |
| Four-slot errors with the unmodelled three-input exception | 12/256 | 12/256 |

All 69 false certainties became ambiguous before any further test.
The 126 ambiguities also include 57 formerly correct answers. Refusing
to reopen those would require knowing which answers were correct.
Union took zero, one and two further clamps in 74, 66 and 60 networks.
Cancellation took none. Starting at the latest events, parity lets the
reader remove the known contributions of later active slots to recover
each earlier bit. Union can mask that bit. The [Lean proof](History.lean)
works for any well-founded order of later responses.

## Limits and attacks

- **No internal alarm in the 69 cases.** The calibration happens elsewhere.
  The old reader could fit each of those archives. This study does not
  explain why a reader would seek calibration without a reason to doubt.
- **Memory compression.** The same old label B corresponds to four distinct
  revised supports on the union panel. No converter of old labels alone
  gives all the correct supports. Keeping raw intervention records matters.
- **Transfer can fail.** A rival rule reverses its answer only at exactly
  three active contributors. Every calibration here misses that exception.
  Testing all three together separates the rivals on a known three-source
  device. Without assumptions about composition, agreeing through two
  inputs does not license extrapolation to three.
- **Visible effects can hide mediation.** The closure assumes all relevant
  relays are visible and stable. The hidden relay counterexample in 012
  still applies.

## Replay and proof scope

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis013/check.sh
python -m pytest tests/test_anabasis013.py -q
```

For direct comparison with 012, pass the absolute path to its
[trusted source directory](https://github.com/DeepNeuron/open-recursion/tree/88e6900afeb8cbc81fc786382bab28191feee727/research/anabasis012)
as the script's only argument. [compare012.py](compare012.py) checks the
simulator digest before running it. The first comparison used a set
and failed on a repeated observable panel entry. Counting multiplicities
matches all 200 cases, including the repeated ones among 152 distinct
activation-mask and donor pairs. No change to frozen code or scores.

[Discovery.lean](Discovery.lean) proves failure, canonical candidate
classification, separation and the three-input boundary. [History.lean](History.lean)
proves expression, recovery by isolation, parity reconstruction and the
lossy-label obstruction. [Closure.lean](Closure.lean) proves that under
either fitted operation, even nested terms with repetitions are determined
by their singleton responses on finite clamps. [link.py](link.py) binds
the six calibration results and all 48 generated words at widths three
and four to Lean. Python supplies the graph enumeration, posterior
arithmetic, control flow and inputs to those checks.
