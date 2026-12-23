# Epistemic Closure and Circularity Instrument v0.1

Proposed, descriptive, offline reference instrument. Provenance: ChatGPT
(GPT-6.2), requested by Deep Prasad, 2026-12-18; limitation origin unknown.
The fixtures are synthetic, not empirical observations or a calibration of
participant standing.

A directed dependency edge runs from a claim or report to its declared
supporting dependency. Nodes are claims, reports, or explicitly declared
terminal sources. Source IDs represent declared identities, not verified
provenance. Multiple reports of one source should reference the same source
ID. A contradiction edge records an explicit declaration; the instrument
does not infer contradictions from natural language. Contradiction edges do
not participate in dependency connectivity.

The immutable report lists cyclic strongly connected components (including
self-loops), their reachable declared sources, unresolved dependencies,
and contradictions explicitly declared between members. Ancestry for each
node includes reachable source IDs and reachable unresolved dependency
edges. Shared claim ancestry lists pairs reaching at least one common
source ID. All unresolved edges are reported separately, including those
with unknown origins. Results are sorted for reproducibility.

A path to a source is not evidence that a claim is true, that the source
actually supports it, or that the source is independent. A lack of such
paths means only that none was found in the supplied graph. Missing links,
aliasing, undisclosed common ancestry and false declarations remain possible.
Distinct source IDs never establish independent evidence; absence of a
declared contradiction never establishes consistency. A cycle can be
legitimate or erroneous, with or without a reachable source. This is graph
topology, not a detector of self-maintenance, consciousness or semantic
correctness. It changes no standing, decisions, or permissions.

## Example

From the repository root, using Python 3.10+:

```python
from calibration.epistemic_circularity.circularity import (
    Graph, Node, Edge, Kind, Relation, analyze,
)
g = Graph(
    (Node("a", Kind.CLAIM), Node("b", Kind.CLAIM), Node("s", Kind.SOURCE)),
    (Edge("a", "b", Relation.DEPENDS_ON),
     Edge("b", "a", Relation.DEPENDS_ON),
     Edge("b", "s", Relation.DEPENDS_ON)),
)
print(analyze(g))
```

The cycle contains a and b, with declared source s. Both claims share that
source. The cycle is not erased by adding a source, and no truth verdict is
produced.

Run `python -m pytest tests/test_epistemic_circularity.py -q`. The tests
include synthetic known answers and exhaustive comparison of all 512
three-node directed graphs against transitive closure.

The audit visits strongly connected components in dependency order
using an iterative traversal. All members of a cycle reach the same
sources and missing dependencies, so the audit collects them once per
component. When all paths inherit the same evidence from one component
and the current component adds nothing, the audit reuses the immutable
source and missing-link lists. This also works when a chain branches and
rejoins. Each report still has its own ancestry entry.

If two paths lead to the same missing link, it appears once.
Links from two different nodes to the same missing target stay distinct.
The report still lists nodes and cycles in identifier order.

The report lists each declared contradiction with known endpoints once,
with the smaller identifier first. For each cycle member, the audit uses
binary search to find pairs starting with that member. It checks the second
endpoint only for those pairs. Contradictions between different components
stay in the global list and appear in neither cycle.

For shared ancestry, the audit groups claims that reach the same nonempty
set of source IDs. It indexes each group by its sources so it can skip
groups with no overlap. If two groups share sources, the audit computes
their intersection once and reuses that list for every pair between them.
Claims within a group share the full list. Each claim keeps its own
missing links and each pair appears in claim ID order.

If all claims reach one source, the report still contains one row per
pair of claims. Serializing it repeats the shared IDs in every row.
This reference implementation is for modest offline graphs.

No network, inference, training, autonomous changes, or actuation are
included. B-0001 and OBJ-0001 are unchanged. Related reading:
[representation gluing](../representation_gluing/README.md) and
[confirmation scope](../../docs/confirmation-scope.md).
