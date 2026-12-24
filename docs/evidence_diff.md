# Compare result evidence across two snapshots

    python tools/evidence_diff.py RES-0001 before/ after/

Supply two directories in chronological order, not Git refs. The report pairs direct reviews by ID and compares parsed record digests (not YAML formatting), result status, links, pin states and mixed outcomes. A changed digest can include provenance alone. Missing links or invalid records stop comparison rather than implying withdrawal. Only the endpoints are observed; no artifact bytes or intervening changes are checked.

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.
