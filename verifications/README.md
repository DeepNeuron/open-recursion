# Verifications

One `VER-NNNN.yaml` per review, reproduction or audit of another record, by someone other than its author. Schema: `schemas/verification.schema.yaml`. Append-only.

For a reproduction, record the log's SHA-256 digest in `evidence.log_sha256` or identify the CI run in `evidence.ci_run` with a URL or run identifier.

### Retracting a pinned result

Keep the original verification and its `target_sha256`. Mark the result
`retracted` and explain why in `retraction_reason`. The reason must contain
at least one non-whitespace character. If the pin matches the result with
only that reason omitted from the digest input, validation accepts it as
history. The pin says nothing about the reason or when the review occurred.
Changing the underlying claim or artifacts still raises `STALE`.

`python tools/validate.py --digest results/RES-0001.yaml` still includes any
retraction reason. A later review that pins this version will detect edits
to that reason.

## Describing a verification

Suppose two fictional labs publish different models. One lab reports that
its model learned in part from the other model's outputs. A verifier using
the first model reimplements a calculation, reuses the original input
table and sees the original scores before running the code.

Here is the `independence` section of that reproduction.

```yaml
independence:
  class: cross-provider-model
  justification: The verifier and the target author name different registered labs.
  lineage:
    relationship: distillation
    direction: verifier-from-author
    source: Fictional verifier release notes, section 2
    notes: Partial distillation. The fraction of examples is unknown.
  procedure:
    method: separate
    inputs: shared
    prior_outputs: seen
    notes: New implementation using the same table. The original scores were visible.
```

**Provider**

Keep the required class and justification. For two models,
`same-provider` and `cross-provider-model` refer to their registered
institutions. Use `unknown` when uncertain. The validator still reports a
missing or invalid model provider. A shared teacher cannot explain away a
label that contradicts the registered providers.

**Lineage**

This optional statement compares the verifier's model with
the target author's model for this check. Use `shared-ancestry` for a known
common base, or `distillation` for a declared teacher relationship, including
partial distillation. Give a source when available. For a direct relationship,
`verifier-from-author` means the verifier learned from the author.
`author-from-verifier` means the reverse. Omit direction for a common base.
If a relationship is known but its direction is unclear, use `unknown`
for direction.

Use `no-known-shared-ancestry` when the sources checked identified none.
Use `unknown` when you cannot tell. Neither establishes independence. Notes
can identify other possible dependencies such as shared training data,
teachers or evaluation models. Keep private details private.

**Procedure**

For a reproduction, describe the method and inputs separately
as `separate`, `shared`, `partly-shared` or `unknown` relative to the original
work. For `prior_outputs`, record whether the verifier saw the original or
another verifier's answers before fixing its own result (`seen`, `not-seen`
or `unknown`). Use notes to explain overlap, uncertainty or timing.

Omit either optional section if undisclosed. An omission makes no claim.
The schema checks the form of these statements. Reviewers must assess
their basis. Read the verification itself for this context. These fields
give no estimate of correlation and carry no additional credit. See
[ADR-0010](../decisions/ADR-0010.yaml) for the proposal.

**Existing pins**

Existing verifications need no edits. Suppose `VER-0001` pins the result
it reproduced and an audit, `VER-0002`, pins `VER-0001`. Adding either
section to `VER-0001` changes its digest. Its pin on the result still
matches, but the audit now refers to an earlier version. The result's
evidence trail lists only direct checks, so run `python tools/validate.py`
to see the `STALE` finding on `VER-0002`. Keep the audit's original pin
as a record of what the auditor checked.
