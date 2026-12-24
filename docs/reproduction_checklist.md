# Generate a reviewer checklist from a result and its preregistration

    python tools/reproduction_checklist.py RES-0001 --root snapshot/

Omit `--root` to use the checkout containing the tool, or pass `--root .` to use the current directory. Empty paths and conflicting `--root` options are errors.

Each task carries its recorded inputs and starts unchecked. The command is untrusted text, never executed. No artifact is opened, fetched or verified. Review authorization separately; even a listed authorization ID is not a grant. Retracted and consequential cases carry explicit holds. Empty manifests are flagged for follow-up. Missing or invalid linked records prevent generation.

## Inspect a linked authorization

    python tools/reproduction_checklist.py RES-0001 --root snapshot/ --include-authorization

If the plan names an authorization, the first task adds two fields under
`recorded`. The `preregistration_date` comes from the plan’s provenance.
The `authorization_record` gives the file path, digest, recorded status,
expiry (or `null` if absent), scope and boundaries. The digest excludes
status, so a revocation can leave the digest unchanged.

The same object shows `requested_by`, `authorized_by` (or `null` if absent)
and the complete `risk_reviews` list in source order. Each entry keeps the
reviewer ID, declared independence and justification, recommendation and
summary together. An empty list means no reviews were recorded here.

Read the summaries even when the status says `granted`. For example, a
reviewer might recommend `proceed-with-conditions` and put “Stop after the
first discrepancy” only in the summary. Different reviews can disagree.
The checklist leaves those statements intact and does not decide who
qualifies as an independent reviewer. Run `tools/validate.py` separately
for cross-record checks. The optional output includes reviewer IDs and
free text, so check it before sharing.

Compare the dates and limits with a human reviewer. In the
[documented example](../GOVERNANCE_LIMITATIONS.md), the authorization
says `granted` and lists 2020-01-01 as its expiry. The plan is dated
2026-12-10. The checklist cannot establish when work happened or whether
permission exists. Every consequential plan still carries a hold for
independent human review.

The option requires one readable, schema-valid record with the exact
referenced ID at `authorizations/AUTH-NNNN.yaml`. Missing, invalid or
ambiguous inputs stop the report with exit 2. Check for a second
directory spelling or another copy with a different case or a `.yml`
extension. Without the option, or when the plan has no authorization
reference, the checklist skips this lookup and its output is unchanged.

## Which plan and hypothesis does this checklist describe?

A result can keep the same ID and digest while its linked plan or hypothesis
changes. The task after the permissions check records both IDs and both
digests. It also shows the hypothesis statement, status and falsification
criteria in their recorded order. A proposed hypothesis can have an empty
list. The existing top-level `plan` field remains the pre-registration ID.

Compare the digests with `python tools/validate.py --digest FILE` on the
versions you intended to reproduce. The digest covers the parsed record
except for its top-level status, so check the hypothesis status separately.
The checklist describes the supplied snapshot. It cannot establish when the
records were written or which versions the original experiment used.
The checklist reuses the result, plan and hypothesis read by the evidence
trail. This keeps each record’s digest and tasks together. Keep the snapshot
unchanged during the scan because separate files are read at different times.

## Compare prior checks after recording your findings

When the [evidence trail](evidence-trail.md) finds direct verifications of
the result, the checklist ends with one more unchecked task. Its
`recorded.verifications` list gives each ID, path relative to the snapshot
and [pin status](evidence-trail.md#reading-a-verification-pin) in filename
order. A lone dispute or an unsuccessful attempt gets a link too. The links
omit verifier names, judgments and findings. The original result's outcome
and summary are still visible.

Record your own findings before opening the links. Then compare what each
verifier checked and which version they pinned. For example, a confirmation
of provenance and a dispute over correctness can concern different aspects
of the same result. The checklist leaves holds and result status unchanged.
An absent task means the scan returned no direct checks. It cannot establish
that no one reviewed the result.

## Inputs and output

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.

The result schema can accept two entries that give different SHA-256 digests
for the same path. The checklist adds one hold per conflicting path, citing
the first pair that disagrees by zero-based manifest index. It keeps every
entry as an unchecked task in the original order. As in the validator’s
`ARTIFACT` rule, paths are compared literally. Repeating the same path and
digest is allowed. Run `tools/validate.py` for the full set of record checks.
