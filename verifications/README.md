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
