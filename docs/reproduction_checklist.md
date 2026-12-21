# Generate a reviewer checklist from a result and its preregistration

    python tools/reproduction_checklist.py RES-0001 --root snapshot/

Omit `--root` to use the checkout containing the tool, or pass `--root .` to use the current directory. Empty paths and conflicting `--root` options are errors.

Each task carries its recorded inputs and starts unchecked. The command is untrusted text, never executed. No artifact is opened, fetched or verified. Review authorization separately; even a listed authorization ID is not a grant. Retracted and consequential cases carry explicit holds. Empty manifests are flagged for follow-up. Missing or invalid linked records prevent generation.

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

## Inputs and output

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.
