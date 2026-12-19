# Trace dependencies and downstream reviews from a research record

    python tools/research_graph.py H-0001 --root snapshot/

Start at a hypothesis, preregistration, result or verification ID. Edges point from a referenced record to its dependent. Upstream and downstream are separate transitive walks, not a connected component: a sibling result is not downstream of a retraction. Disputes and retractions are displayed, not propagated. Only explicit hypothesis → plan → result and verification target links are modeled, not prose, authorization, hypothesis backlinks or causal conclusions. Missing references are marked; malformed YAML records abort the scan.

Use trusted local record trees validated against this checkout’s schemas. IDs are illustrative; supply your own records. Output is JSON on stdout. An input error exits 2. This offline report neither changes records nor confers standing or authorization.
