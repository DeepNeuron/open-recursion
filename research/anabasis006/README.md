# ANABASIS-006 · The Geometry of Experimental Imagination

**Which experiments are indispensable when a theory fits every observation?**
ANABASIS-005 already gave us one separating word, BAAABC. We treated it as
prior knowledge. It eliminates only one of the 79 explicit opponents below.
This time the target is *every* distinct behavior implementable with at most
five deterministic states, including machines we never constructed.

[Hypothesis](../../hypotheses/H-9322.yaml) · [Plan](../../prereg/PRE-9322.yaml) · [Result](../../results/RES-9322.yaml) · [Lean](Imagination.lean) · [Data](observed.txt)

## Result

Each trial starts from reset and reveals one bit after each of at most six
commands. A trial costs one, regardless of its length. All counts below are
per fixed device. The objective is a worst-case guarantee. An early surprise
can refute the reference sooner.

| Old evidence in addition to every length-five word | Minimum new trials | Experiment already settled |
|---|---:|---|
| None | 81 | — |
| Left, BC followed by As and C | 80 | BCAAAC |
| Right, CB followed by As and C | 80 | BAAAAC |
| Exchanged | **79** | Both |

The observers know the same reference and have different records. Each
can remove one experiment. Intersecting the remaining sets gives exactly
the pooled design. Sharing saves one fresh trial relative to either
observer. A single pooled solver does as well. This is a result about
complementary information, with two methods written by the same author.

## How to design the experiment

The inherited model starts at bit 0. A emits 0 and holds the bit. B emits
1 and flips it. C reports the bit and clears it. We distinguish behaviors
by their output traces from reset, leaving different implementations of
the same behavior in one class.

1. **Choose where to start.** Reset and B reach different states because
   C distinguishes them. Starting from these two known states, every
   reachable state in a five-state machine lies within three more steps.
   Each expansion either closes the reachable set or adds a state.
2. **Test the update.** At each state test all three commands and append C
   to read the destination's bit. Every shorter experiment was observed as
   a prefix of a length-five trace. The only remaining words have the form
   B followed by four freely chosen symbols and C. There are 3⁴ = 81.
3. **Reuse what the other observer knows.** The left observer saw BCAAAC
   directly. The right saw CBAAAAC. If initial C returns to reset, that
   already determines BAAAAC. If it reaches a new state, its C reply is
   0 so that state differs from B's. Starting with three states leaves only
   two further steps. Then length five alone covers all required checks.

This argument guarantees correct outputs and transitions of the observable
bit everywhere reachable. Induction extends agreement to words of any length.

## How to attack the proposed design

For each possible BpqrdC build a machine with states 0 through 4. B from
reset enters state 1. The three specified letters p, q, r advance along
a chain to state 4. Each state carries the reference bit for that prefix.
Ordinary transitions go to state 0 or 1 according to the next reference
bit. Only command d from state 4 goes to a representative of the **opposite**
bit. Outputs always read the old bit by the usual rule.

Reaching state 4 takes at least four commands. At that depth only Bpqr
can reach it. Only the sixth command C can expose the incorrect transition.
Thus each rival has a unique witness among all 1,092 nonempty words of
length at most six. The Python challenger compares every concrete table
against every affordable word and checks the old records. Lean proves that
each required rival also passes its observer's delayed tests. Dropping even
one required word leaves a surviving alternative. Feedback cannot beat this
bound in the worst case. Follow the run that keeps receiving reference
answers. Until its particular witness is sent, the rival follows that run.

The count is a minimum number of reset trials, **not** a count of all
possible rival implementations. The difference between one model and a
class matters. Without the six-command cap, separate probes might share a
longer trial. With a sixth state, the tested counterexample in
[test_anabasis006.py](../../tests/test_anabasis006.py) passes the old panel
and every length-six word, yet diverges on BAAAABC.

## Measurements and verification

We committed the design and forecast locally before collecting the new readings.
Its digest is pinned in [audit.py](audit.py). This local ordering provides
no independent timestamp. The numeric instrument was already understood.
This is an experiment in designing tests under a specified model class.

We reused [the original meter](../anabasis005/meter.c). A, B and C add
one, three and two quarters of the initial floating-point spacing. Each
step rounds to the target precision. The first batch ran the 79 new words
at each combination of binary64 and binary32 with starts 2⁻⁶⁰, 1 and 2⁶⁰.
In each setting all 474 moves agreed with the frozen rule and a separate
integer reference. All 79 witness machines failed their own probes. Across
settings there were 474 trials and 2,844 bits, including BAAABC → 100010.
The repeated settings exercise the same mechanism. They are not independent
replications. All measured paths remain in a region of constant spacing.

The unbounded theorem is conditional on the deterministic five-state model.
Finite-precision hardware need not implement that model on arbitrary inputs.
It is possible for all candidates to be wrong outside the tested region.

### Replay from the repository root

Use Python 3.12, Lean 4.19.0 with Std, and pytest for the tests.

```sh
bash research/anabasis006/check.sh
python -m pytest tests/test_anabasis006.py -q
```

The script regenerates both designs, checks the frozen bytes and replays
the raw data. It asks Lean to compare the exact ordered list and predicted
bits against the definitions used in the proofs. The theorem `optimal`
handles the four evidence conditions. The lower bound uses `isolate`,
`survives` and `necessary`. The coverage argument uses `explore` and
`sufficient`. The C execution, archive extraction and arithmetic hardware
are outside Lean. For an optional separate measurement with GCC and a
fresh directory, run

```sh
python research/anabasis006/collect.py "$PWD/new-006"
cmp research/anabasis006/observed.txt new-006/observed.txt
```
