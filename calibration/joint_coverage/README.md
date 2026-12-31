---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# Joint evidence for deliverable coverage

A completed task has artifacts A and B. The client expects a checklist and
a sign-off. Either artifact could have either role. Does the client have both?

| Possible assignments (A, B) | Coverage |
| --- | --- |
| (checklist, sign-off) or (sign-off, checklist) | covered |
| (checklist, checklist) or (sign-off, sign-off) | missing |
| All four assignments above | unclear |

Each ID has exactly the same possible labels in all three examples. The
relationship between IDs determines the answer. In the first case, a client
still cannot safely choose which artifact to send to a sign-off validator.
In the second, it knows something is missing without knowing which role.

This client-side check follows [A2A #2744](https://github.com/a2aproject/A2A/pull/2744)
and [Peter Ansinger's strict recognition test](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8231778434).
It leaves task status, skill outcome, usage accounting and content checks unchanged.

## Use

Import [coverage.mjs](coverage.mjs) directly. It has no dependencies.

```js
import { checkCoverage } from "./coverage.mjs";

const roles = ["checklist", "signoff"];
const alternatives = [
  { a: "checklist", b: "signoff" },
  { a: "signoff", b: "checklist" },
];
const verdict = checkCoverage(rawTask, roles, alternatives, true);
```

Pass a validated raw JSON Task with an explicit final inventory. Preserve
field presence before SDK decoding. The pinned SDK maps omitted and empty
artifacts to the same decoded value. An omitted inventory gives `unclear`.
An explicitly empty final inventory with the complete family `[{}]` gives
`missing`.

- Each alternative assigns every distinct ID exactly one role. Use `other`
  only for known unrelated material. Multiple artifacts may share a role.
  The contract asks for at least one artifact per required role.
- The last argument asserts that the alternatives exhaust the possibilities
  for this exact snapshot. Invalidate that assertion when the version or
  inventory changes. The checker cannot infer missing alternatives or
  authenticate a snapshot. A false assertion can produce a wrong verdict.
- Use `false` for sampled, stale or incomplete evidence. Nonfinal tasks, empty
  families, duplicate IDs, inconsistent keys and unknown labels yield
  `unclear`. No assignments are synthesized from independent guesses.
- Check every required role **within one row** before comparing rows.
  All rows cover gives `covered`, none cover gives `missing`, and mixed
  evidence gives `unclear`. Never use a coverage verdict alone to bundle
  named fields or certify content.

## Exact comparison

The two-ID panel has nine possible assignments and 511 nonempty subsets.
The independent oracle counts only (checklist, sign-off) and its reverse
as covering rows. The counts describe only this synthetic panel.

| Strict interceptor result | Joint covered | Joint missing | Joint unclear |
| --- | ---: | ---: | ---: |
| Covered | 2 | 0 | 0 |
| Missing | 0 | 5 | 0 |
| Unclear | 1 | 122 | 381 |

The checker preserves 7 decisions, recovers 123 and leaves 381 mixed cases
unresolved. It matches the oracle on all 511. The two-column replay also
checks each family against Lean. On the separate [17 original vectors](https://github.com/DeepNeuron/A2A/blob/e95e5d9e15138f93114b791991d229db26501bce/tests/deliverable_coverage/vectors.json)
the joint checker agrees on 17/17. The strict replay differs on case 1
(omission lost in decoding) and cases 4, 6, 7 and 10 (abstention).

## Reproduce

Run these commands here with Node.js 22.13+ and Lean 4.19.0.

```sh
node test.mjs
lean -DwarningAsError=true JointCoverage.lean
npm ci --ignore-scripts --no-audit --no-fund
lean -DwarningAsError=true --run JointCoverage.lean | node replay.mjs --lean
```

Only the optional replay needs npm packages. [replay.mjs](replay.mjs) uses
JobCheck 0.4.2 and A2A JS SDK 1.3.0. A role (including ignored `other`)
must be certain across the complete family. We capture the real interceptor's
submission locally, map unreadable or pending to unclear and check required
field presence. No hosted verdicts or signed receipts are requested.

[JointCoverage.lean](JointCoverage.lean) proves both directions of the three
verdict rules for arbitrary validated, complete nonempty families, and shows
why per-ID possibilities lose information. The kernel checks the finite
counts against a model of strict recognition specific to this panel. Only
singleton families can fix both IDs, and duplicate required roles trigger
abstention. The JavaScript replay tests this model against the package.
Parsing, evidence provenance and the implementation of the SDK and
JavaScript checker are outside the proof. The checks are author-run.
