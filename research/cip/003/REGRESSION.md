---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# CIP-003 · Regression addendum

The pending local overlay regression in EVIDENCE.md completed with exit code 0:

```
2479 passed, 11 skipped, 1 warning, 21 subtests passed in 228.37s (0:03:48)
```

Command: python -m pytest tests -q. Earlier checkout 3da733f03f94dd2e3a1b895f010138cfc87efc9c with CIP-001, CIP-002 and CIP-003 core files overlaid. The underlying checkout is not the exact live base; exact-head hosted CI remains unobserved. The warning was a dependency deprecation concerning CallSpec2. No skips are claimed as passes. The Lean checks and author negative controls are reported separately in EVIDENCE.md.
