# ANABASIS-011 · The Geometry of Becoming Someone

Nine memories show the same gesture. Four mechanisms moved, four followers
copied them, and one display followed the common cue. Which records belong
to the causal history of the actuator this reader controls?

**The answer is conditional.** Historical interventions can distinguish
direct control, downstream influence and coincidence. A present experiment
can then identify a matching actuator. Inferring the operator's past requires
a further premise about continuity. We can remove that premise without
changing a single experimental observation.

[Hypothesis](../../hypotheses/H-9327.yaml) · [Plan](../../prereg/PRE-9327.yaml) · [Result](../../results/RES-9327.yaml) · [Transfer data](report.json)

## One example

Imagine having access to one lever today. It moves under a light or medium
load and stalls under a heavy load. A historical record has this same
pattern. A second record follows it exactly, including every change caused
by moving the lever. Disconnect the follower. Now only the first record
responds to the lever. The second was downstream of the action all along.
A display that merely kept time with the room never responds to this
intervention.

If the lever changed hands overnight, these observations still identify
its mechanism. The new operator cannot infer who used it yesterday.

## What the reader gets

[010](https://github.com/DeepNeuron/open-recursion/pull/445) recovered
ordered content without identifying the demonstrator. Here each anonymous
card carries the same five-bit factual word and **additional evidence**.
At the first gesture the archive includes matched trials of the local
command, with the public cue held fixed. Each contrast compares following
the cue with deviating from it. The archival pairings are reliable by
design. The record contains both outcomes, no causal role or operator name.

The simulator assigns one of four nested mechanical responses to each
drive. Each drive has one follower. The common display is independent
of all four. Disconnecting the follower returns it to the common cue.

| At the reference setting | Responds when connected | Responds when disconnected |
|---|---|---|
| Directly driven | Yes | Yes |
| Follower | Yes | No |
| Common cue only | No | No |

The three graded loads supply a second distinction. After sorting by
responsiveness, the connected profiles are 000, 100, 110 and 111.
The reference setting admits every drive, including the one with profile
000. Connected data alone tie each follower with its source. Disconnecting
the link supplies the missing directional evidence.

The [reader](reader.py) reconstructs roles and pairs from contrasts,
normalizes the anonymous load order, then queries one live channel.
It receives only binary contrasts. It sees no true rank, episode
ownership label, control history or answer key. The host supplies
the channel the reader can intervene on, the intervention semantics,
the mechanism family and the choice of whether to assume continuity.
The optimizer discovers a probe policy under those assumptions.
This is a model of causal attribution. The ability to refer to oneself,
conscious ownership and personal identity are outside its scope.

## Cheapest reliable experiment

| Allowed wrong present contrasts | Adaptive worst case | Fixed worst case |
|---|---:|---:|
| Zero | 2 | 3 |
| One | 5 | 9 |

The [minimax search](plan.py) tracks the remaining error allowance for
each candidate. It stops a branch once only one survives. A separate
strategy probes the middle load twice. If the replies differ, the error
is spent. A clean middle test and one boundary test suffice. Otherwise
both replies were truthful and a majority vote on the remaining boundary
resolves the source. Both methods share authorship and a simulator.

Why five? With depth four, each source would need at least five binary
answer sequences, allowing a lie at any position or none. Four sources
need 20 sequences and four bits admit only 16. The argument includes
early stopping. Why nine? Each neighboring pair differs at exactly one
load. With one wrong response, each of those three loads needs at least
three repetitions in a fixed schedule. These are costs in **paired
contrasts**. They exclude the supplied archive and any cost of verifying
its reliability or continuity.

## Prospective transfer and attacks

[Registration](https://github.com/DeepNeuron/open-recursion/commit/e8496307b1fcacce2df9a6662ea153c9b32de1f4)
preceded search. The [frozen plans](https://github.com/DeepNeuron/open-recursion/commit/b3fdcb42f9089d598029435eb498083770377bdb)
preceded transfer. There were 72 ordered placements of the target pair,
six load permutations, and four live mechanisms. Other slots retained
canonical order. All slots are treated as exchangeable, and tests also
permute the remaining cards. Each world faced no error or a flipped
answer at position one through five. A flip after stopping had no effect.
These are exhaustive scheduled conditions, with repeated transcripts,
not independent samples.

| Condition | Result |
|---|---|
| Continuous channel, at most one error | Both methods found the ordered pair in 10,368 of 10,368 trials each. A separate consistency check returned the same singleton. |
| Identical factual content | All nine words agreed in every world. |
| Remove the disconnected evidence | All 1,728 target pairs tied on connected data. |
| Merge two actuator profiles | 864 of 1,728 worlds had ambiguous target pairs even given the true live profile. The distinct-profile reader refuses this archive. |
| Force wrong replies at positions one and two | Both methods chose the wrong pair in all 1,728 worlds each. Other two-error patterns can behave differently. |
| Allow arbitrary changes of operator | Four past pairs remain possible per transcript. Forcing the continuous assignment gives 31,104 wrong answers in 41,472 equally enumerated histories. This is a count, not a prior about changes of operator. |

Without continuity the four direct records and four followers remain
distinguishable by role. The reader returns all four candidate pairs and
still excludes the common display. A real handoff is undetectable from
these observations. The reader cannot certify its own continuity premise.

## Proofs and replay

- [Adaptive.lean](Adaptive.lean) verifies a binary decision tree against
  all permitted answers. A transcript-capacity argument gives lower
  bounds for every such tree. [Fixed.lean](Fixed.lean) proves when two
  sources admit a common noisy transcript and the fixed schedule bound.
- [History.lean](History.lean) proves role separation, the perfect
  connected copy, profile uniqueness and observational equivalence
  under reassignment. Even access to the entire current response
  function cannot distinguish the possible past assignments.
- [link.py](link.py) emits Lean goals for the literal [frozen trees and
  fixed schedules](frozen.json). Python enumeration, the separate
  comparator and the provenance of the archive remain empirical checks.
- The supplemental [010 bridge](bridge.py) serializes each card as five
  gesture bits and sixteen intervention bits. It passes the resulting
  21-bit words through all four 010 policies. All 864 cards returned
  intact twice and the reader [matched](reuse.json) all 2,304 shuffled
  tests. This preserves evidence that had to be collected earlier.

Run from the repository root with Python 3.12, pytest and Lean 4.19.0 Std.

```sh
bash research/anabasis011/check.sh
python -m pytest tests/test_anabasis011.py -q
```

To include the optional bridge, pass the absolute path of a trusted
[010 directory](https://github.com/DeepNeuron/open-recursion/tree/3f0252c5bb0f126538bc810fa9d0932ee0383027/research/anabasis010)
as the only script argument. The bridge checks the recorded digests of
relay.py and frozen.json and imports that Python module. The default
replay has no dependency on 010.
