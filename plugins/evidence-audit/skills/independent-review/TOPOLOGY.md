# EVI-002.1 · Reasoning topology in a verifier report

This experimental diagnostic compares **documented evidence dependencies**
for two reviews of the same claim and revision. It uses a small directed
acyclic graph for each review. It cannot recover private reasoning or tell
whether a step actually happened. Never ask for hidden reasoning traces.

## Prepare the pair

Start from [the JSON example](examples/topology.json). Use a local copy.
For each check, trace the public support for the verdict back to its
sources. Keep a citation for each step in your review notes. Use the same
level of detail on each side. Do not fill gaps by guessing from prose.
An ordinary evidence trail can supply references but usually lacks the
dependencies needed here. Use the [overlap helper](scripts/overlap.py)
for an unannotated trail.

- Top-level keys are `left` and `right`. Each has a distinct review `id`,
  identical versioned `target` string, boolean `complete` and `nodes` object.
  The caller is responsible for binding the target to the correct version.
- Node names are local. A source has `kind` and a public or pseudonymous
  `ref`. Source kinds are `run`, `log`, `dataset`, `scorer`, `plan`,
  `prior-review` and `artifact`. Reuse a source node when it feeds two steps.
  Use consistent aliases across reviews. The output echoes shared references.
- Every other node has `kind` and a nonempty list of distinct `inputs`
  naming earlier dependencies. Allowed kinds are `inspect`, `calculate`,
  `compare`, `execute` and `verdict`. Each input points toward its consumer.
  All paths must end at one verdict. Declaration order has no effect.
- Mark `complete` true only if the reviewer documented all inputs and steps
  in scope. Otherwise use false with a valid known subgraph ending in the
  verdict, or an empty nodes object if no such subgraph is available.
  Either incomplete side yields `insufficient` and null scores. Any listed
  overlap still concerns only the declared portion.

Run `python3 -I scripts/topology.py pair.json` from the skill directory,
or omit the path and pipe JSON on stdin. The tool reads only that input.
Exit 0 covers comparison and abstention, so inspect `status`. Malformed
graphs, duplicate keys and mismatched targets exit 2 without a score.

## Calculate the distance

Label each node with its kind, number of inputs and number of consumers.
For each directed edge, count the ordered pair of labels. For example,
`run(0,1) → calculate(2,1)` means a run feeds one calculation, which takes
two inputs and feeds one downstream step. Repeated pairs count separately.

For edge counts A and B, sum the smaller count for each pair to get the
intersection I. Sum the larger counts to get the union U. The multiset
Jaccard similarity is I/U and the distance is (U − I)/U. Inspect
`features` to reproduce each count. Complete valid graphs have U > 0.
Source identity is compared separately by exact (kind, ref) equality.

## Use the output

1. Check shared input references first. Different procedures can still
   depend on the same flawed log. Test that dependency independently.
2. Compare the feature counts. For example, if both sides aggregate
   through a scorer, consider a separate calculation from the raw roster.
3. Record any unverified aliases, missing checks, disagreements and
   uncertainties alongside the result.

This is a distance on feature counts. Different graphs can have identical
local edge profiles. For example, two inspection steps each consume one
source and feed one later step. Swapping their sources changes which
source reaches a calculation but preserves every local edge count.
The [collision test](../../tests/test_review_topology.py) demonstrates this.

Common standards can produce similar methods, and
one reviewer can split a single operation into several steps. Distinct
source labels can hide shared ancestry. A zero distance cannot prove
copying. A high distance cannot establish independent replication.
There is no calibrated threshold, change to verification status, standing,
authorization, or project evaluation criteria.

## Provenance

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Proposed diagnostic with synthetic examples. No calibration study.
```
