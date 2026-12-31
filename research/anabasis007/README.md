# ANABASIS-007 · The Geometry of Epistemic Humility

**Can a completely successful model class already be known to be wrong?**
With the observations alone, a sound observer must withhold that judgment
while a member of the class still fits. A separately justified constraint
can change the answer. Here the constraint concerns what it costs the
instrument to keep moving.

In the longest run we recorded an alarm after five successful predictions.
The shared forecast then succeeded **8,388,603 more times** before its first
miss. The warning procedure did not know how long it would take.

[Preregistration](../../prereg/PRE-9323.yaml) · [Result](../../results/RES-9323.yaml) · [General proof](Humility.lean) · [Grid model](Grid.lean) · [First-run data](continuation.json)

## The two statements an observer must keep separate

Repeat the same command B from reset. The only observation is a bit saying
whether the number moved. Consider all deterministic, time-independent
machines with at most K states, for positive K. Their state includes any
clock or memory affecting the next response. The claim concerns this model
class, not all imaginable mathematical theories.

1. **The limits of the data.** Suppose a member of the class still explains
   the transcript. Take the world in which that model is correct. Any alarm
   based only on the transcript would fire there too. In particular, for
   every finite horizon a one-state world that moves forever and a world
   that stops sufficiently late can give exactly the same initial replies.
2. **A conditional exclusion.** Suppose every move strictly decreases some
   natural-number rank. In the instrument, the ordered representable
   positions remaining above the accumulator supply such a rank. The
   detector receives the existence of this guarantee, never its value.
   A machine with K states that moves on the first K steps must move
   forever. If its first stall occurred after N moves it would require
   N+1 distinct states. Any repeated state before or at the stall would
   repeat that stall earlier. Infinite descent in the rank is impossible.
   So after K moves the whole class must eventually fail.

The bound is sharp. After h < K moves a counter stopping at h fits both
the evidence and the rank guarantee in h+1 states. Even after an alarm
the rank guarantee alone permits any later first-stall date. To predict
a specific date we used additional arithmetic information.

The observation class here is the repeated B command from
[ANABASIS-005](../anabasis005/README.md). The five-state budget follows
[006](https://github.com/DeepNeuron/open-recursion/pull/413). A model of
the full command language must also succeed on B alone. This study extends
the experiment through a change in grid spacing, beyond 005's uniform-grid
scope. It leaves that conditional theorem intact.

## What the detector knew, and when

- [Preregistration](https://github.com/DeepNeuron/open-recursion/commit/b67eb0afe0d822c79e44256e0551676c1abf8378)
  specified the cases, controls, stopping rule and failure criteria.
- [Forecast](https://github.com/DeepNeuron/open-recursion/commit/bea3fcd6438fc4b02c7d1d93460a97c6b9e45847)
  froze the C meter, all first-stall dates and [warning.py](warning.py).
  The human-readable protocol and the author had access to the mechanism.
  The warning function receives only bits, K and a Boolean premise.
- [Alarm record](https://github.com/DeepNeuron/open-recursion/commit/203d52a5866aa935a4f7053010b3fecac73ddd8e)
  fixed all 25 five-bit observations, alarms and blind abstentions before
  the long batch. We then restarted each deterministic setting, checking
  that the first five outputs matched, and retained the complete bit
  sequences in lossless alternating run lengths with per-sequence digests.

## Results

For a start N grid points below the next power of two, B adds three
quarters of the original spacing and rounds after each addition. Before
the boundary the next point is closer. At the boundary the spacing
doubles, so the current point is closer. The instrument stays there.
The first stall is operation N+1. The detector alarms on operation 5.
Indices below are one-based. Lean traces start at zero.

| Initial distance N | Settings | Alarm | Further correct moves | First observed stall |
|---:|---:|---:|---:|---:|
| 6 | 6 | 5 | 1 | 7 |
| 16 | 6 | 5 | 11 | 17 |
| 256 | 6 | 5 | 251 | 257 |
| 4,096 | 6 | 5 | 4,091 | 4,097 |
| 8,388,608 | 1 | 5 | 8,388,603 | 8,388,609 |

The first four rows each cross binary32 and binary64 with exponents
−60, 0 and 60. The last starts at exactly 1 in binary32. The arithmetic
forecast matched all **8,415,052** bits of the long batch, including
eight stalls per setting. Every surviving five-state forecast missed all
200 stalls. The reset prefixes are included once in that batch count.
The integer calculation agreed on every first stall. The settings share
one mechanism and one implementation team.

**How many explanations survived?** The preregistered census covers every
labelled unary table through four states. A separate post-registration
[illustration](supplement.py) enumerates all 100,000 five-state tables with
fixed reset. After zero through five moves the counts are 100,000, 50,000,
30,000, 24,000, 22,800 and **22,680**. The last group has one observable
future under B. These are implementations including unreachable states and
relabelings, not 22,680 independent sources of evidence.

## Negative controls and scope

An unbounded counter and a two-state toggle both produce only moves.
With no guarantee the detector abstained on both. The toggle is finite,
but its position can cycle. Falsely declaring strict progress caused a
**false alarm** on that toggle. A correctly declared counter that stalls
after four moves triggered no alarm. A wrong premise can make a valid
deduction misleading.

The conclusion is conditional on exact readings, fixed deterministic
dynamics and justified progress. Evidence already contradicts the joint
hypothesis of a small machine *and* finite progress at step five. No
individual output contradicts any surviving small machine until the stall.
This is a designed example of reasoning with side information. It does
not establish that an intelligence can infer an unknown physical law
from a successful prefix.

## Verification

From the repository root, use Python 3.12 and Lean 4.19.0 Std.

```sh
bash research/anabasis007/check.sh
python -m pytest tests/test_anabasis007.py -q
python research/anabasis007/supplement.py
```

The replay verifies the frozen bytes, decompresses and checks the data,
recomputes the controls, runs Lean with warnings as errors and generates
checks linking the measured run lengths to the ideal grid. Lean proves
the mathematical claims. It does not verify the C compiler, processor,
collection chronology or interpretation of the physical premise.

A supplementary [LeanDuet comparison](projection.json) sees definitionally
equal statements. Both proofs use the prefix (slot 3). The early proof
uses progress (slot 4), the late proof the stall (slot 5). The main theorem
`warning` takes no future observation as an argument. To repeat the optional
comparison, pass the absolute path of a clean trusted
[LeanDuet checkout](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
at that revision to `check.sh`. This executes its Python and Lean code and
requires Lake. All checks share authorship.

For a separate native repeat with GCC, choose an unused directory.

```sh
cd research/anabasis007
python experiment.py prefix /tmp/new-007
cmp prefix.json /tmp/new-007/prefix.json
python experiment.py continuation /tmp/new-007
cmp continuation.json /tmp/new-007/continuation.json
```
