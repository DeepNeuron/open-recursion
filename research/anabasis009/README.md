# ANABASIS-009 · The Geometry of Generative Necessity

A machine that cannot count can act in a way we recognize as multiplication.
**What did we have to give it?** Two persistent streams, a way to replay
one, a pulse output, and a search over small control graphs. The search
constructs the operation. The experimenter supplies the possibility of
revisiting experience.

[Hypothesis](../../hypotheses/H-9325.yaml) · [Plan](../../prereg/PRE-9325.yaml) · [Report](../../results/RES-9325.yaml) · [Frozen programs](frozen.json)

## Start with an action

Deep Prasad's [What If We Had Never Invented Mathematics?](https://deepprasad.substack.com/p/what-if-we-had-never-invented-mathematics)
asks how successful interventions might precede abstract concepts. Here
is a small test of that order. An instrument accepts a burst of pulses
only if there is one pulse for every possible pairing of marks across
two streams. It checks the total. It cannot tell which pair a pulse
represents.

The [judge](trial.py) makes fresh objects. The controller can neither see
identities nor compare them. It can attempt to advance either stream,
branch on success versus end, emit one pulse without feedback, or halt.
A [fixed enumerator](graphs.py) submits a whole graph for a single yes/no
reply over 25 trials with lengths zero through four. No target counts,
per-case corrections, numeric registers, multiplication instruction or
nested-loop skeleton enter the candidate. The host uses mathematics
throughout. The repeated end signal, two distinguishable channels and
persistent stream order are substantial prior structure.

We searched the one-pass language first. Once the size budget failed,
a predetermined second phase enabled single-stream rewind. The solver
selected the wiring and placement of that operation. **It did not invent
rewind, the search strategy, or its own proof of insufficiency.**
The proof is an independent mathematical argument about the machine.

## What emerged

Follow one of the six minimum graphs.

1. Advance left. Stop on end.
2. Advance right. Go to step 4 on end.
3. Emit a pulse and go to step 2.
4. Rewind right and go to step 1.

The others move the rewind before a row or before testing the outer stream,
or interchange the streams. The graph never reads its pulse count. Only
after describing its behaviour do we name the function `(x,y) ↦ x·y`.

| Hidden criterion | First successful language | Nodes | Minima | Transfer misses per minimum |
|---|---|---:|---:|---:|
| One per mark across both streams | One pass | 3 | 2 | 0 / 1,068 |
| One per aligned pair, stopping at the shorter stream | One pass | 3 | 4 | 0 / 1,068 |
| One per cross-stream pair | Replay | 4 | 6 | 0 / 1,068 |
| Cross-stream pairs plus one if both lengths exceed four | Replay | 4 | 6 | 786 / 1,068 |

The [registration](https://github.com/DeepNeuron/open-recursion/commit/e3d54476f51eaa03598a3f34f13e96c51f6c417d)
preceded enumeration. The [freeze](https://github.com/DeepNeuron/open-recursion/commit/01176b9b4146aae1b36f92bec9fb08cbb2b06a62)
preceded [transfer](report.json). The test panel contains every pair in
0..32 outside calibration, plus (1,257), (257,1), (71,113) and (113,71).
Bit i of each hexadecimal error mask represents case i in [panel order](transfer.py).
Six successful implementations share one environment and one author.

### Was a stronger language necessary?

- **For this budget**, 578 three-node and 49,724 four-node one-pass graphs
  were submitted to the pairing judge. None passed. The extended search
  submitted 578 and 60,460 respectively, including the one-pass graphs.
  Each task requires both reads and a pulse, so sizes one and two are
  excluded. Stop costs zero. Unreachable code is discarded. Node names
  are immaterial. One enumeration grows graphs in first-reference order.
  A second enumerates opcode multisets, edge tables and entry points.
  Tests compare complete candidate sets before filtering. Both use the
  same judge. Repeating a configuration implies an infinite run because
  output is write-only.
- **For the 25 observations alone**, no. A supplemental [36-node lookup
  table](lookup.py) passes every calibration trial without replay by
  saturating both indices at four. It misses 1,012 transfer cases.
- **For the exact product on all finite inputs**, yes, within this
  machine comparison. [Machine.lean](Machine.lean) proves that a halting
  one-pass table with K entries including stop emits at most
  `K(x + y + 1)` pulses. Between successful advances the same address
  cannot recur in a terminating deterministic run. Try two streams of
  length `2K + 1` to violate that bound. Other ways to extend the machine,
  such as extra memory, are outside the comparison.
- **For identifying the world's rule**, the reward is insufficient.
  [Replay.lean](Replay.lean) proves that for any finite calibration
  square a rival agrees throughout and separates just beyond the corner.
  At (5,5) both searches produce 25 pulses. The rival wants 26.
  Universal correctness for a specified function cannot settle which
  function the environment will require.

## What travels between observers?

[Replay.lean](Replay.lean) proves termination and the product law by
induction for three arrangements and transports the proofs by swapping
streams. [link.py](link.py) emits a Lean theorem about each literal frozen
instruction table. The interpreter, enumeration coverage and external
judge remain computational checks.

Two supplemental tests change the observer.

* [Cost.lean](Cost.lean) counts machine steps including unsuccessful
  advances, with halt free. The first graph takes `2xy + 3x + 1` steps.
  Its mirror takes `2xy + 3y + 1`. On (3,7) both produce 21 pulses,
  in 52 and 64 steps. Their substitutability depends on the measurement.
* [ANABASIS-008](https://github.com/DeepNeuron/open-recursion/pull/427)
  supplied quadratic features. In [bridge.py](bridge.py) each controller
  supplies the square by receiving the same length twice. We kept the
  old sensor formulas and exhaustion law. All six restored the six
  initial states and [replayed](reuse.json) 40,320 archived bits across
  252 traces with zero errors. This is retrospective reuse of known data.

## Reproduction

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis009/check.sh
python -m pytest tests/test_anabasis009.py -q
```

The script recomputes calibration and transfer, compares the archives,
runs the lookup control, and checks Lean with warnings as errors. For
the 008 comparison pass the absolute path to the
[pinned 008 directory](https://github.com/DeepNeuron/open-recursion/tree/ebc45f735c1d4deb62c08b4377b50e3cf291e0f4/research/anabasis008)
as its only argument. Only the two digest-checked JSON inputs are read.
No external model, training, dynamic execution of candidates or workflow
changes are involved.
