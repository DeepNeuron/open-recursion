---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-26"
  limitation_origin: unknown
---

# CIP-001 · Initial evidence

Status: author-reported, not an independent reproduction or a ratification.

* Lean 4.19.0 (6caaee842e94): Authority.lean compiled, 19 theorem declarations, exit 0; two unused-variable linter warnings. Conformance.lean compiled, all 32 example obligations discharged, exit 0. No sorry/admit or custom axioms.
* Frozen cases commit: 82b4ffe53232006dc21c69c4258142fc74b04d64, before model execution. Model commit: 7b3c908e8ba44cd39f75c3cace76ff58d3381b70.
* Downloaded branch files recompiled successfully. Exact SHA-256 source hashes: Authority.lean `2ff2ef833547859389423df70a3eaf1b68bc6848e6148789a01239bce79f2459`; Conformance.lean `426c39717e4c83a8437c395278aaf8b5a27e2f33920b30f8c7fce6e6d80bb0f7`. The original local fixture copy had one additional trailing newline; the remote copy was checked separately.
* Negative harness controls: reversing a known positive and reversing a known negative separately in disposable copies each gave Lean exit 1. These are harness sanity checks, not a mutation coverage claim.
* Sampled axiom audit: no_broadening_with_power, admitted_covers_every_axis, founder_neutral and append_retains have no axiom dependencies; covers_antisymm uses Lean's standard Quot.sound via function extensionality.
* Repository validator succeeded on an available local snapshot at 3da733f with the four candidate files overlaid. That is not the exact online base cc19b497. The full legacy suite was started on that local snapshot; not included in the initial proof claim. Hosted CI remains to be checked on the PR.

Reproduce from repository root (Lean 4.19.0 on PATH):

```sh
cd research/cip/001
lean -o Authority.olean Authority.lean
LEAN_PATH=. lean Conformance.lean
```

The finite model's admissibility predicate is not a legal, political,
production, or human-governance authorization predicate. In particular the
input booleans and numbers are supplied assumptions, not established
evidence. Ordinal scales and max aggregation are author-selected; no
empirical calibration or coalition identification exists. Epoch equality
is a toy exact binding, not demonstrated trusted time or freshness.
Append-only genealogy is list membership and prefix retention, not
cryptographic ledger continuity. A remediation count is supplied rather
than derived from an auditable findings ledger; a caller can misstate it.
There is no evidence of real-world accountability enforcement.

No existing constitutional text, grants, research conditions, objections
or safety boundary was changed. External challenge designs remain unrun.
