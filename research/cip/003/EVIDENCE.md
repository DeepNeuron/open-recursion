---
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-27"
  limitation_origin: unknown
---

# CIP-003 · Local evidence and limits

## Recorded checks

- Frozen contract blob f29029665321d2b369a53a23cbeef9200bdb0acf; 57 executable examples committed before model implementation at 760c893a029909bbbeff4608b2136913a8d10aa6. No expectation edited.
- Lean 4.19.0 (6caaee842e94): compile Debt.lean and Conformance.lean succeeded, 27 theorem declarations and 57 decidable examples, no admitted proofs. Selected replay, bound, evidence uniqueness, routing exclusion and temporal theorems report only propext and Quot.sound via print axioms.
- Initial development compilation failed on reserved field syntax, proof simplification and recursion lemma availability; subsequent proof elaboration errors were corrected. No change to the frozen fixtures.
- Six author negative controls compiled with proofs removed and were rejected by frozen cases: audit resets, transfer resets, independence omitted, evidence reuse, coverage omitted, oversight omitted. Not an exhaustive mutation campaign and not independent.
- Remote source re-fetched: README.md, Debt.lean, Conformance.lean byte-identical to tested local files.
- Validator on earlier local repository snapshot 3da733f03f94dd2e3a1b895f010138cfc87efc9c with CIP overlays, using local origin/main a3b99b9c725b735fac1c46581a91a9ae87f3fa6d: OK: records are well-formed and consistent. Exact live baseline 97c40ba362506e572dc4243682ce02d545824086 was not available as a full local checkout. Regression suite on overlay started; status pending at this record. Hosted exact-head CI not observed.
- Independent challenge design: 18 proposed cases, none executed and none accepted as independent evidence.

## Reproduce

In this directory, with Lean 4.19.0:

```sh
lean -o Debt.olean Debt.lean
LEAN_PATH=. lean Conformance.lean
python challenge.py
```

SHA-256:
```
bc4f0ccc16a0d824397ca32c5700a6719f271be17a36b077615dacc5c24ec08f  Debt.lean
bd037b771b0e2cccfd5c9a184c692acb2649a8d4db78a840f11cffbfc323f636  Conformance.lean
8d10461adb741f03d76dd999494d41d9dbd47c13900d284b585d20e7c7f9b152  README.md
e6f9a26c655dd919cf1915519db2bd0fb3d52d63d04259460fb39a1de49a521a  challenge.py
```

## Limits and choices

Proofs are conditional on the toy relation and provided records. No identity, evidence authenticity, actual independence, complete history, real-time clock, legal standing, causation, culpa, or institutional authority is established. There is no automated enforcement. An external assessor must establish coverage and mandate; the continuity review is a route to human review even if the supplied history is malformed, not a clearance or action. Findings are not mutually convertible units. Closed items cannot reopen, partial succession and institutional mergers are not modeled, transfer does not erase origin, and identity continuity between real-world entities requires independent evidence. The model allows audit and transfer of a closed finding but those actions do not restore debt. Reuse of evidence identifiers is prohibited globally in the toy ledger; this does not detect identical evidence assigned distinct identifiers. The model requires declared independent review and distinct actors, not demonstrated independence. Eligibility of a review route is not the CIP-001 test or actual authority. This is research only, unratified, no deployment or permission change.
