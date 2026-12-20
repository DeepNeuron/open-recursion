# Generate a reviewer checklist from a result and its preregistration

    python tools/reproduction_checklist.py RES-0001 --root snapshot/

Each task carries its recorded inputs and starts unchecked. The command is untrusted text, never executed. No artifact is opened, fetched or verified. Review authorization separately; even a listed authorization ID is not a grant. Retracted and consequential cases carry explicit holds. Empty manifests are flagged for follow-up. Missing or invalid linked records prevent generation.

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.

The result schema can accept two entries that give different SHA-256 digests
for the same path. The checklist adds one hold per conflicting path, citing
the first pair that disagrees by zero-based manifest index. It keeps every
entry as an unchecked task in the original order. As in the validator’s
`ARTIFACT` rule, paths are compared literally. Repeating the same path and
digest is allowed. Run `tools/validate.py` for the full set of record checks.
