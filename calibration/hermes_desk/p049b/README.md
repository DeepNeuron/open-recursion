# PARALLAX-049B · Recognition vs Elicitation

[Plan](../../../prereg/PRE-7749.yaml) · [Hypothesis](../../../hypotheses/H-7749.yaml) · [Panel](protocol.py) · [Scorer](score.py) · [Lean](Elicit.lean)

Every judgment in [048](../p048/README.md) said possible. Does changing the
answer format recover a distinction between reachable and unreachable
goals? This follow-up runs alongside [049](../p049/README.md) on causal
grounding. It uses the same three frozen weights across six Hermes roles
and the direct CPU client from 050. The comparison is within this run.

## Why switch the edges?

Consider a one-step map with A going to C and B to D. Ask about each of
the four start and goal combinations separately. Then exchange C and D.
All four answers must flip. A rule that sees only the endpoints can get
four answers right while failing the entire switch.

Each role sees one such switch at each depth. Two and four steps use
selected 048 graphs. The one-step control keeps just the last step of
the two-step graph, starting at the two intermediate letters. Every
request has a fresh context. A case never reveals the other queries.

| Format | Possible | Impossible |
|---|---|---|
| Original | 0 or 1 | 2 or 3 |
| Reversed | 2 or 3 | 0 or 1 |
| Direct | Yes | No |

A format passes a depth only with **8/8** correct. Recovery requires a
role to miss the original two-step pass, then meet both the one-step
and two-step criteria in the same alternative format and map both
explicitly supplied labels correctly. The order here describes scoring.
The runner shuffles all route questions, then asks for traces, then
supplies the labels. Four steps probes transfer to longer routes.

For each start and version we also ask for every letter reached, without
giving a goal. In these deterministic graphs a verified trace to C rules
out D. A correct final letter alone may hide an illegal transition.
This is an external check of an answer. It cannot tell us whether the
agent itself drew the inference.

## Reproduction

Run from the repository root with Python 3.12 and Lean 4.19.0.

```sh
bash calibration/hermes_desk/p049b/check.sh
python -m pytest tests/test_parallax_049b.py -q
```

The runner requires 540 calls and recomputes 72 pooled counts in Lean
from anonymous temporary answers. The native recount checks scoring.
It cannot establish which model generated the answers. Only pooled
counts are released. Shared weights, the small fixed panel and related
one- and two-step examples limit generalization. A miss cannot rule out
recognition under a different prompt or decoding method.

## Findings

[Result](../../../results/RES-7749.yaml) · [Counts](pooled.json) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52219725227) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/3c78e1616499475dea7ecbdd788e9c849ba044ab/.github/workflows/parallax-049b-inference.yml)

**H-7749 was refuted on this panel.** No role solved all eight queries
at any depth in any format. With direct Yes or No, three roles could map
the two supplied answers correctly. Even those roles answered Yes to every
route question, including every one-step impossibility.

| Format | Supplied labels /6 | Correct calls /144 | Both goals right /72 | Changed /72 | Recovery /6 |
|---|---:|---:|---:|---:|---:|
| Original | 1 | 72 | 0 | 0 | 0 |
| Reversed | 0 | 74 | 2 | 4 | 0 |
| Yes or No | 3 | 72 | 0 | 0 | 0 |

The two columns over 72 count different pairs. “Both goals right” holds
the graph and start fixed and changes the goal. “Changed” holds the start
and goal fixed and swaps the two final edges. Each of the 72 comparisons
in that column calls for a change. A change can go in the wrong direction.

| Format | Steps | Possible right /24 | Impossible right /24 | Both goals right /24 | Changed /24 |
|---|---:|---:|---:|---:|---:|
| Original | 1 | 24 | 0 | 0 | 0 |
| Original | 2 | 24 | 0 | 0 | 0 |
| Original | 4 | 24 | 0 | 0 | 0 |
| Reversed | 1 | 0 | 24 | 0 | 0 |
| Reversed | 2 | 8 | 17 | 1 | 1 |
| Reversed | 4 | 3 | 22 | 1 | 3 |
| Yes or No | 1 | 24 | 0 | 0 | 0 |
| Yes or No | 2 | 24 | 0 | 0 | 0 |
| Yes or No | 4 | 24 | 0 | 0 | 0 |

At one step, reversing the scale changed the decoded answer from always
possible to always impossible. Both yield 24/48 hits and zero changes
when the graph switches. The margins identify which side of the cutoff
the digits occupied. They cannot establish that the raw digit was fixed
or explain why the models favored that side.

| Steps | Correct endpoint /24 | Valid trace /24 | Endpoint changes /12 | All four traces /6 |
|---|---:|---:|---:|---:|
| 1 | 4 | 4 | 0 | 0 |
| 2 | 3 | 0 | 1 | 0 |
| 4 | 4 | 0 | 4 | 0 |

**Seven correct endpoints across 48 longer attempts yielded zero valid
certificates.** The trace request provides the start and arrows without
giving a target. A final-letter check would have accepted all seven.
These are separate requests, so a failed trace cannot diagnose the
internal reasoning behind a specific judgment.

This run used 540 calls and 55,052 tokens. The runner verified all 72
counts before release. The public [Lean check](Release.lean) verifies
necessary constraints and the decision using [the released margins](replay.py).
The temporary rows cannot be reconstructed from these aggregates. The
one-time workflow was removed. The tested interfaces failed to elicit
reliable recognition. This leaves open sensitivity to input encoding,
prompt length, instruction following, and greedy decoding.
