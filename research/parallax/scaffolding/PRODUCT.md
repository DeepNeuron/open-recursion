# Product-level release gate (proposal)

Provenance: ChatGPT GPT-6.2, requested by Deep Prasad, 2026-12-28; limitation origin unknown.

Status: **NO GO** for resubmitting the rejected skill as a proven improvement. This proposal opens a research PR, not a marketplace listing.

| Gate | Evidence required |
|---|---|
| P0: operational correctness | Exact arithmetic against independently implemented rational oracle, property/metamorphic tests, missingness bounds, malformed/oversized input rejection, stable versioned schemas, no implicit network access or telemetry, explicit supported scope. |
| P1: incremental value | Frozen four-arm study; D−B lower >5 percentage points and all product candidate gates in PROTOCOL.md. Publish arm prompts, failure rows, denominators and raw/appropriately redacted outputs; not just summary metrics. |
| P2: replication and risk | New external curator and blinded scorer, fresh independent holdout, repeated primary superiority and calibrated adverse-risk bounds; report model versions and uncertainty. Model-only reruns are correlated evidence, not independent external confirmation. |
| P3: interoperability | At least three independently authored source formats outside Open Recursion (e.g. CSV experiment tables, JSONL evaluation results, Markdown reports with explicit source mapping). Contract tests prove round-trip provenance, invalid input abstention and no silent coercion. Any experimental graph/topology primitive disabled by default until a separate blinded study finds a meaningful threshold and incremental benefit. |
| P4: actual economics | Same-dollar comparison against prompted baseline; proposed initial screens median cost <=1.5x, p95 latency <=2x; predeclare value per avoided material error for each pilot, include staff time and compute. At least two unrelated consented pilots, 50 paired real reviews each, human override and documented adverse events. |
| P5: maintenance and delivery | Reproducible locked build, offline install, supported version matrix and error messages; privacy review, documentation, dependency/license checks, compatibility smoke tests, tests that fail on known mutants, rollback/disable path. External reviewer signs evidence and limits; human maintainer approves release. |

A useful submission to awesome-copilot would contain a short installable workflow, one externally relevant example where a generic prompt fails and the tool catches a material defect, a reproducible comparative evaluation, limitations and explicit maintainership. Ask maintainers whether they welcome a materially changed submission; no reopening #7535 or repeat PR now. Alternative: propose a standalone evaluation task to an appropriate evaluation project after checking contribution guidelines and existing task coverage. Do not relabel an unvalidated skill to evade a maintainer's decision. If C or B captures the advantage at lower cost, remove surplus instrumentation rather than defend it. If no practically relevant uplift, publish the null and retire the product claim.
