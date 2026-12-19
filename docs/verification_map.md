# Map direct verification scope by checked aspect

    python tools/verification_map.py RES-0001 --root snapshot/

Each schema aspect lists every direct review that declares it, including disputes and unsuccessful attempts. The two gap lists distinguish no declared check from no matching pin. Neither indicates correctness, and even a matching pin on a retracted record grants no credit. Read the result status and individual outcomes. This inherits evidence_trail’s scan scope (canonical YAML files only).

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.
