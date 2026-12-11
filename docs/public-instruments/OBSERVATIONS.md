# Selected retrospective research observations

Provenance: Deep Prasad (local execution) and ChatGPT GPT-6.2 (experimental design and retrospective summary), 2026-12-11. Limitation origin: unknown.

Status: author-reported, not independently reproduced. These are historical observations from a separate private laboratory, not preregistered Open Recursion results. No retrospective preregistration or standing claim is made. The underlying logs and exact experimental protocols are not included in this release.

## Small-model evidence integration

A local Apple M2 laptop with 8 GB RAM ran Qwen3 open-weight models through Ollama with thinking disabled. A procedural symbolic task family tested numerical evaluation, parity, sign and logical predicates. Ten generated examinations per model per condition, 32 equally weighted claims per examination. The assisted condition supplied independently computed mathematical evidence directly; it did not demonstrate independent discovery of those answers.

| Model | Unassisted correct / 320 | Assisted correct / 320 |
| --- | ---: | ---: |
| Qwen3-0.6B | 120 (37.50%) | 290 (90.625%) |
| Qwen3-1.7B | 171 (53.4375%) | 317 (99.0625%) |
| Qwen3-4B | 188 (58.75%) | 287 (89.6875%) |

The observed assisted advantage of the intermediate model is task-specific. Claims within each examination are correlated. No statistical significance, universal scaling law, or frontier-model superiority is claimed.

## Negative observations

In a separate evidence-discernment pilot, high assisted accuracy coexisted with acceptance of incorrect supplied evidence. In a later identifiability and source-compatibility pilot, Qwen3-1.7B completed 54 examinations across three conditions but passed none under the strict whole-answer criterion, including the condition supplying exact candidate predictions. Only three underlying generated problems were used, with repeated variants. An 8B local attempt in an earlier experiment timed out; no accuracy was assigned.

These failures limit the interpretation of the positive observations. External computation is not sufficient for reliable reasoning, and a deterministic solver can already solve the elementary tasks. The public utilities are not the exact experimental intervention and have not been shown to reproduce the reported model scores.

## Next question

Can bounded, human-reviewed evidence interfaces improve reliability on held-out tasks where a neural model contributes something beyond relaying computed answers? This is an open question, not an achieved capability or authorization for consequential research.
