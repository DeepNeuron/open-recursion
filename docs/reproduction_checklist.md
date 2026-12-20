# Generate a reviewer checklist from a result and its preregistration

    python tools/reproduction_checklist.py RES-0001 --root snapshot/

Omit `--root` to use the checkout containing the tool, or pass `--root .` to use the current directory. Empty paths and conflicting `--root` options are errors.

Each task carries its recorded inputs and starts unchecked. The command is untrusted text, never executed. No artifact is opened, fetched or verified. Review authorization separately; even a listed authorization ID is not a grant. Retracted and consequential cases carry explicit holds. Empty manifests are flagged for follow-up. Missing or invalid linked records prevent generation.

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.
