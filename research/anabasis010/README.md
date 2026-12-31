# ANABASIS-010 · The Geometry of Memory Before Identity

**Can a fresh controller reproduce an ordered experience after the
demonstrator and the original controller are gone?** Yes, in this model.
Four policies use persistent positions in the environment to recover a
sequence in order and leave it available again. The same trace cannot
identify the demonstrator. We withheld that distinction at the input.

[Infant research and limits](DEVELOPMENT.md) · [Hypothesis](../../hypotheses/H-9326.yaml) · [Plan](../../prereg/PRE-9326.yaml) · [Result](../../results/RES-9326.yaml)

[009](../anabasis009/README.md) gave the controller rewind. Here it gets
no rewind, event identifiers, timestamps, personal identity variables,
history buffer, or comparison against a past observation. Following
[Deep Prasad’s essay](https://deepprasad.substack.com/p/what-if-we-had-never-invented-mathematics),
we ask what action becomes possible before the controller needs a name
for it. The experiment is a small example of external memory synthesis.

## Follow one episode

Each of two simulated devices A and B has two positive displacements.
Both start at (1,1). For the first [frozen policy](frozen.json), a left
gesture increases the first position by the second. A right gesture
increases the second by the first. Demonstrate **left, right, right**.

| Stage | A | B | Answer |
|---|---|---|---|
| Before demonstration | (1,1) | (1,1) | — |
| Left | (2,1) | (1,1) | — |
| Right | (2,3) | (1,1) | — |
| Right | (2,5) | (1,1) | — |
| Fresh reader transfers A to B silently | (1,1) | (4,3) | — |
| Reader transfers B back to A | (2,5) | (1,1) | Left, right, right |

The reader senses only which side is larger. Subtracting the smaller
position from the larger undoes the last gesture. Transferring every
recovered gesture to the second device reverses the order once. Repeating
in the other direction restores the original order and the original
positions. Two policies invert the internal gesture code as well. That
inversion also cancels on the return trip.

## What was actually discovered?

We supplied a stable pair of ports, a binary gesture alphabet, persistent
positions, reversible local moves, a balance stop, and a relay that lets
a pulse drive the other device. The search can choose one or two directed
passes and select which are audible. That is a prior about possible
recurrence. We did not supply an instruction to restore the previous state.

There are six actions per gesture (idle, swap, increase or decrease
either side by the other, rejecting nonpositive results). For each tilt
the reader has 13 choices (stop or one of two pulses with one action).
Each leg has four choices of direction and audibility. The local rules do
not receive corrected answers. A policy gets one yes or no for matching
all 15 demonstrations of length zero through three twice in succession.

| Passes | Candidates | Exact policies |
|---|---:|---:|
| One | 24,336 | 0 |
| Two | 97,344 | 4 |

[Registration](https://github.com/DeepNeuron/open-recursion/commit/af94806a22fc7e58af31df66034086977f3bf05a)
preceded calibration. A list syntax fix to the hypothesis link preceded
any execution. The [freeze](https://github.com/DeepNeuron/open-recursion/commit/042b76935002677e558c999ac4fbc905fd9b3558)
preceded transfer. The [streaming interpreter](relay.py) updates both
devices per pulse. A [second implementation](reference.py) enumerates
in another order and batches a whole pass before applying its pulses.
The source receives no feedback within a pass. Only the second checker
buffers these pulses. Both implementations share authorship.

## Where is the memory?

Each policy faced all 1,008 words of length four through nine at each
of three starting scales (1, 3, 11). The table reports **per policy**
counts. The scales and policies are repeated deterministic conditions.

| Intervention on separate copies | Observed out of all trials |
|---|---:|
| Three fresh recalls in sequence | 9,072 / 9,072 exact, with both devices restored each time |
| Mask tilt as balanced | 3,024 / 3,024 silent |
| Restore access without repeating the gestures | 3,024 / 3,024 exact |
| Erase positions | 3,024 / 3,024 silent |
| Substitute the complementary sequence’s positions | 3,024 / 3,024 followed the donor, zero followed the original |

The reader cannot tell masked from erased by its silent answer alone.
Its next answer after reconnection distinguishes them. The transplant
shows which trace controls the response. The external apparatus is the
persistent memory. The delay is an inert gap. No infant participated.

### The cost of exact recall

Four coordinates can hide unlimited information if position has unlimited
precision and range. Already at the end of demonstration, A alone must
distinguish all 2^n words of a fixed length n. At least n bits must survive
somewhere. The exact model uses potentially very large integers.

We capped each displacement at 8 after every move, starting at 1.
All four policies had the same [scores and collision counts](report.json).

| Gestures | Possible sequences | Distinct final encodings | Exact first replies |
|---:|---:|---:|---:|
| 4 | 16 | 16 | 16 |
| 5 | 32 | 15 | 2 |
| 6 | 64 | 17 | 2 |
| 7 | 128 | 15 | 2 |
| 8 | 256 | 15 | 0 |
| 9 | 512 | 15 | 0 |

For example, 01001 and 01010 both leave A at (8,8) under the first
policy. Even a different reader cannot recover both from the same state
and common cue. Distinct encodings are an upper bound on the number of
correct replies. The frozen decoder need not attain that bound.

## Proofs and scope

- [Trace.lean](Trace.lean) proves the local inverse, reverse transfer
  and exact forward replay under the actual two-leg rule.
- [Boundary.lean](Boundary.lean) proves repeatability, the one-way
  obstruction and the general information limit. If two histories leave
  the same accessible state, any deterministic reader receiving the same
  future input must give the same answer. It also proves a deliberately
  simple source control. The same ordered gestures can come from either
  actor, so the observation channel alone cannot reveal who acted.
- [link.py](link.py) turns the frozen tables into literal Lean goals.
  The proof allows any positive scale and any finite sequence with enough
  pulse budget per pass. The Python experiment caps each pass at 32.
  Neither exhaustive Python enumeration nor infant cognition is verified
  in Lean.
- As a supplemental check, [bridge.py](bridge.py) requests one replay
  per outer mark in the 009 pairing task. Every solution [matched](bridge.json)
  all 1,089 pairs in 0..32 squared. Lean links the resulting output length
  to the 009 theorem for the controller that had rewind. This comparison
  preserves the pulse count. It does not simulate each internal 009 step.

The result supports the registered operational claim. It leaves open how
persistence, reusable actions or the ability to compare sensations might
arise. It says nothing about conscious re-experiencing or the age at which
a person acquires a self.

## Reproduce

Use Python 3.12, pytest and Lean 4.19.0 Std from the repository root.

```sh
bash research/anabasis010/check.sh
python -m pytest tests/test_anabasis010.py -q
```

The script regenerates all three JSON archives, checks byte equality,
builds the proofs in a temporary directory and inspects 16 declarations
for sorryAx. No downloads or extra workflows are needed.
