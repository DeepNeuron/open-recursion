---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# CIP-004 · Author evidence

Lean 4.19.0 (6caaee842e94), offline. 6 general theorem declarations and 18 executable author examples compile with no admitted proofs. Examples committed before first execution at 7465ed72a8843fce9efc87526150a13f19096e25, no expectations changed. Early model development compilation failed on proof simplification/type elaboration for CIP-005 and CIP-006; fixed proofs without altering cases. CIP-004 compiled on first run. 3/3 deliberately incorrect definitions compiled (proofs omitted) and were rejected by the frozen examples. These are author negative controls, not an exhaustive or independent mutation campaign. Proposed external cases in README are not executed.

```sh
lean -o Capture.olean Capture.lean
LEAN_PATH=. lean Conformance.lean
python challenge.py
```

```
30e88746876c9859c4112ff291bae712531733d13e2b1759a23af30a722d64b3  README.md
b3fd5eca5301886e93419153e2af5b7cd64c804e174df1bc60dde9cc0136d121  Capture.lean
bc1bf00cdd9f1a68a8b82a29d76935a517729a5d555e370ce25f0adb2d5d9e4c  Conformance.lean
0a904fcf98d278f408d4ce4c381e2b7b2bea6363a15d709bfa4220e2d0e50658  challenge.py
```

Governance validator passed on earlier local checkout 3da733f with proposed CIP overlays; exact live base unavailable locally. Regression suite started on that overlay and pending at this record. No exact-head hosted CI result observed.

No material path is only absence from supplied witnesses, not a graph-wide absence result. Coverage is asserted, path enumeration is external and unresolved links anywhere in scope conservatively withhold a clear label. A material link is an externally assessed dependency rather than proof of actual behavior. Cycles and false identities are not resolved.

Research only. No ratification, no changes to the Constitution, authority, safety boundaries, objections, or actual institutional decisions.
