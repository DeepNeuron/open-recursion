# Human-Reviewed Epistemic Evidence Bridge v0.1.0

An optional offline adapter from a frozen probe archive to the four registered
Observatory report types. It does not derive claims, edges, state labels,
motifs or counterfactual expectations from response text. A human explicitly
supplies each interpretation and its rationale. This is not a semantic
verifier, experiment runner, adaptive probe selector or operational gate.

## Workflow

1. Load an archive according to [FROZEN_ARCHIVE.md](FROZEN_ARCHIVE.md).
2. Declare one immutable Interpretation with the archive reference, declared
   author, limitations, one instrument input and a binding for every target.
   Each observed target must cite at least one frozen response with SHA-256;
   if that response has archived annotations, cite **all** their IDs and
   hashes. A binding includes a human rationale. A missing slot or design
   choice may have an empty evidence tuple, but still requires an explanation.

   Before review, the bridge checks that all three report inputs have
   distinct IDs. For an interpretation named `study`, it reserves
   `study-reviews` for the reviews. The archive ID must differ from both.

   State labels and cycle node IDs must be nonempty and trimmed.
   Counterfactual snapshot IDs must be distinct, including unused ones.
   Observation IDs need only be distinct within their own snapshot.
   Missing states, motif nodes and counterfactual endpoints are allowed.

   Editing a declaration changes its digest. Keep earlier reviews with
   the original declaration and request fresh review of the new one.
3. Independently review the complete interpretation and its detached digest.
   Supply a tuple of Review records with distinct declared reviewer IDs,
   acceptance, dispute or unresolved disposition, and rationale. The
   interpretation author cannot review their own mapping. No review, a dispute
   or unresolved review yields no instrument report. Preserve those reviews.
4. Explicitly call measure(archive, interpretation, reviews). It verifies
   pins and coverage and calls only the selected existing instrument.
   The report uses the current common envelope with archive, interpretation
   and review artifact fingerprints. Retain those underlying artifacts.
5. Independently review the resulting report, using attach_report_reviews
   to retain opinions tied to its exact digest. Conflicting post-report
   reviews are retained, not adjudicated. No review grants standing or
   authorization.

## Retain the review artifact

Use `review_bytes` to save the exact JSON bytes for the reviews in their
supplied order. They contain reviewer IDs, target digests, dispositions and
verbatim rationales. Treat them as potentially private. Keep the bytes with
the interpretation even if a dispute or unresolved review prevents a report.
An empty tuple encodes as `[]`.

Given a `plan` and the `measurement` returned by `measure`, check the review
artifact against the report when one exists.

```python
from hashlib import sha256
import json
from calibration.epistemic_observatory.evidence_bridge import review_bytes

raw = review_bytes(measurement.reviews)
if measurement.report_bytes is not None:
    inputs = json.loads(measurement.report_bytes)["provenance"]["input_artifacts"]
    expected = next(item["sha256"] for item in inputs
                    if item["identifier"] == plan.identifier + "-reviews")
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Review artifact differs from the report")
```

Save `raw` without adding a newline or reformatting the JSON. Reordering
reviews changes the bytes. Reviews attached later via `attach_report_reviews`
target the report itself. Keep their tuple as a separate artifact using the
same encoder. Encoding alone does not check targets or reviewer eligibility.

## Binding paths

Indices are zero-based in the supplied immutable tuples, not inferred from
text. All listed paths are required; observed elements require evidence.

| Input | Targets |
| --- | --- |
| CircularityInput | graph/nodes/i, graph/edges/i |
| RetentionInput | states/i, lag |
| MotifInput | snapshots/i, snapshots/i/nodes/j, snapshots/i/edges/j, cycle, lag |
| CounterfactualInput | expectations/i, snapshots/i, snapshots/i/observations/j |

A null state or snapshot remains unknown. Lag, motif identity and expectation
choices are human-declared design parameters, not empirical findings.
Counterfactual plan/snapshot semantics and all measurement definitions remain
the responsibility of their existing instrument. The interpretation digest
covers the entire ordered declaration, not just its bindings. The writer
checks nested instrument inputs for surrogate code points before exporting
the interpretation, including states that never form an observed pair.
The same [Unicode rule](README.md#encoding) applies to report strings.

## Limits

Identity and independence are declared, not authenticated; a digest is not
a signature, proof of correctness or proof that review occurred. Coverage is
structural, not semantic: reviewers must inspect each source, annotation,
mapping and any unreferenced evidence. An archive may contain incomplete or
conflicting annotations, and review acceptance cannot resolve these facts.
This adapter does not exhaustively enumerate possible interpretations or
combine metrics. The report retains declared provenance, not truth guarantees.
No live calls, networks, model graders, automated standing changes, or
governance modifications are introduced.

Run the synthetic examples and regression cases with
`python -m pytest tests/test_evidence_bridge.py -q`.
