---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-26"
  limitation_origin: unknown
---

# CIP-002 · Author evidence

Status: author-reported; no independent reproduction, no ratification.

## Frozen expectations

Contract commit 0869f097a5a6e7ce57548cb029d8a2ef92682f55. Cases commit 58ffcb88e6fd4b2827c8178012633bdc0b36449c preceded candidate execution. First Lean case run failed: three record-update constructors (retract, revised, c) had layout parse errors, cascading into six negative decision diagnostics. Three lines were joined; no token other than whitespace changed. The exact original is retained in frozen/Conformance.original.lean.txt at 68bef98c2c1b883f01281e2988de7cec20a41849; executable syntax fix d2e74eb819a55f0f6316a04f28731ba848a0fb5b. Verified equality after removing whitespace. The parse failure is not a successful first execution or a semantic finding. No expected answer changed.

## Results

- Lean 4.19.0, commit 6caaee842e94: Temporal.lean and Conformance.lean both exit 0, 29 theorem declarations and 53 decidable examples. Downloaded branch copies recompiled successfully. All 29 theorem axiom lists checked: only standard propext and Quot.sound, or no axioms; no custom axioms or sorry.
- Candidate model commit fa9ab4b6574e048c52d20b268e2855b4754c1305.
- Eight known-bad model variants run locally with the proof declarations deliberately stripped, so tests reject incorrect behavior rather than relying on compilation of the theorems. Definitions-only baseline passed, each mutant compiled and was rejected by a failed decidable expectation.

| Known-bad change | Failed frozen expectations |
| --- | ---: |
| ignore observation cutoff | 5 |
| ignore effective start | 4 |
| ignore scope | 1 |
| contested becomes verified | 2 |
| max instead of min | 3 |
| allow edge rebinding | 4 |
| allow cycle | 1 |
| ignore history validation in view | 1 |

These 8 mutations were designed after model/fixture execution. This is diagnostic coverage, not a frozen mutation study or independent test suite.

- 16 external-review scenario designs remain unexecuted.
- Repository validator passed both with --base HEAD and --base origin/main on earlier available local snapshot 3da733f with new files overlaid. Exact online base is newer (67db655); this is not exact-base validation. A fresh full local legacy suite was started; results pending at proposal. CIP-001's earlier local regression finished 2479 passed, 11 skipped, 21 subtests passed (different candidate/baseline). Hosted checks must be inspected separately.

Source SHA-256:
- Temporal.lean: 6c0c5c7c9357528fa6d9fabf722c09931651da49e99d36c64073860dcad9ab82
- Conformance.lean: 51a9617567eafb1c2787159018c43a5cb0f7e07f5d67011fa3f69113081e316c
- frozen/Conformance.original.lean.txt: 19a8ad635779b0ea013daa70976622010ab59c859d2c6c0fe93c87b995f22b30
- challenge.py: 5466a9e981ae4e7c97c7e1322b5ed285d4bb01b1dd69d0547afaa6172b0315fc

Reproduce locally with Lean 4.19.0 and Python 3:

```sh
cd research/cip/002
lean -o Temporal.olean Temporal.lean
LEAN_PATH=. lean Conformance.lean
python challenge.py
```

## Limitations and chosen semantics

Time is a supplied natural number, not trusted observation or wall time. Effective interval correction is latest visible applicable start, with nonfallback on expiry. Real institutions may need other correction semantics. No cryptographic ledger or independent continuity witness; an entirely missing history can still be admitted as empty. Evidence ID is a nonzero label, not verified evidence. Conflicting parallel IDs may coexist; no automatic aggregation, dispute resolution or coalition inference. Path composition is a conditional ordinal bottleneck; it is not causal identification, scaling, rights transfer or current standing. No proof that real control is exhaustively described. The admission and view helpers do not enforce any real governance decision. This work changes no older files, grants, constitution, objections or safety boundaries. Same model authored all artifacts; independent confirmation pending.
