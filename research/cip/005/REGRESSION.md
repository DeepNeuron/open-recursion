---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# Local overlay regression addendum

The pending CIP-004/005/006 regression completed with exit code 0:
```
2479 passed, 11 skipped, 1 warning, 21 subtests passed in 230.01s (0:03:50)
```

Command: python -m pytest tests -q. Earlier local checkout 3da733f with CIP-001 through CIP-006 core files overlaid, not the exact live main or PR head. The warning concerns pytest CallSpec2 deprecation. Skips are not passes. Exact-head hosted CI is unobserved. The new Lean models and author conformance checks were executed separately; independently authored challenges have not run.
