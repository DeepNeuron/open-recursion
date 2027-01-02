---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-004 — The Geometry of Invariant Discovery

A ticket asks for a new list view. Every fixture inserts names in alphabetical
order and every result looks alphabetical. Should the new view sort by name
or preserve insertion order?

[REPLIT-003](https://github.com/DeepNeuron/open-recursion/pull/513) uses a
given invariance to expose a bug. Here the investigator infers **which pairs
keep their relative order**. There is still a separate question about what
the product promises. This example can run without #513.

## One more observation

Assume the implementation sorts a fixed set of distinct IDs by fixed
per-item ranks and breaks ties by input order. The investigator knows
this family but has no ranks, tie groups or reference implementation.
Run each probe from the same clean state and observe the entire output.

Four different orderings all return Alpha, Beta, Gamma on that same input.
The reversed input Gamma, Beta, Alpha separates them all.

| Output on reversed input | Recovered order, with equal ranks grouped |
| --- | --- |
| Gamma, Beta, Alpha | Alpha = Beta = Gamma |
| Beta, Alpha, Gamma | Alpha = Beta < Gamma |
| Alpha, Gamma, Beta | Alpha < Beta = Gamma |
| Alpha, Beta, Gamma | Alpha < Beta < Gamma |

A pair that changes direction must be tied. A pair that holds its direction
has a strict rank difference. This identifies an ordered partition of these
IDs. It cannot distinguish alphabetical sorting from an unrelated rank
that happens to order these items alphabetically.

The [Python implementation](discover.py) walks the first output and
finds adjacent pairs that reverse in the second. These runs give candidate
tie groups. It replays both observations under that hypothesis and rejects
a mismatch. Missing, repeated or extra output IDs are invalid.

## Exact probe condition

[Lean](InvariantDiscovery.lean) proves the result for arbitrary item
types and natural-number ranks, using pairwise order observations.

- **Sufficient.** If every pair is presented in both directions, look at
  the run placing y before x. If x nevertheless precedes y in the output,
  its rank is strictly smaller. This recovers every strict comparison.
- **Necessary for a uniform guarantee.** Suppose x always precedes y.
  Put them together ahead of all other items. Now split the tie so x
  strictly precedes y, still ahead of all others. Both models produce
  the same complete outputs on every supplied probe.
- **Consequence.** Two fixed permutations identify every possible ranking
  exactly when they are reverses. For two or more items, one fixed probe
  cannot give that guarantee. A particular observation can still suffice.
  An output that reverses the entire input already excludes every tie.

The proof concerns the information in the pairwise reports. The Python
list implementation is checked exhaustively on small domains, with no
claim of formal extraction or equivalence on unbounded inputs.

## Two attacks on the inference

**An untested input can expose a false model.** The tests include a
function that sorts alphabetically except on BAC, where it returns BAC.
Its ABC and CBA probes match a strict alphabetical sort. Replaying those
probes cannot validate the fixed-rank assumption. Changing keys, pagination,
hidden IDs and state carried across requests also require a different model.

**A perfect behavior table can still leave a product decision open.**
In one situation API consumers have an explicit order guarantee. In
another the same implementation happens to emit this order and consumers
have no such guarantee. The whole table is identical. Lean's `intent_iff`
shows a decision can be determined from the supplied evidence exactly when
it agrees across all situations sharing that evidence. `intent_gap`
instantiates the obstruction with two different obligations.

For [ticket planning](https://github.com/replit/agent-skills/blob/669f943ba52f303be5f3ceda5470ca9da12b444b/skills/ticket-to-plan/SKILL.md),
look for a distinguishing example. Record the observed behavior separately
from the required behavior. Check the ticket and API contract before
raising a plan-changing decision with a person.

## Replay offline

Use Python 3.12 and Lean 4.19.0 from the repository root. These commands
require no package downloads, credentials, or running agent.

```sh
python -m calibration.invariant_discovery.discover
python -m unittest discover -s tests -p 'test_invariant_discovery.py'
lean -DwarningAsError=true calibration/invariant_discovery/InvariantDiscovery.lean
```

The [nine tests](../../tests/test_invariant_discovery.py) include a separate
enumerator that concatenates input subsequences within ordered blocks.
All 66,805 model and initial permutation combinations through five items
recovered the expected blocks. On four items, exactly 75 of 576 possible
response pairs are valid for the two opposite probes. Of 576 ordered pairs
of input permutations, only the 24 opposite pairs distinguish all 75 models.

These are finite synthetic checks by the same author, pending independent
reproduction. They make no claim about the behavior of Replit Agent.
