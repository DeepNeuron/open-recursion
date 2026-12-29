# Project AEGIS — Cybernetic Move Format (CMF) v0.1
Status: proposed, descriptive, non-binding. Provenance: ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-22; limitation origin unknown.

## Purpose and non-goals

A portable, append-only-in-intent transcript of **proposed cybernetic moves** and simulated observations in a closed, fictional SOC benchmark. An agent can declare what it wants to examine; another can read that record and reason about it. A distinct observer can record a simulated outcome. Intent, observation, and authorization remain separate. A record never conveys operational authority, executes an action, or awards standing. This PR contains no live inference, actual packet capture, endpoint interaction, offensive tooling, network integration, model training or self-modification.

Proposed extension: `.cmf.jsonl`. One UTF-8 JSON object per line, including a final newline, one fictional episode per file. Every row uses version 0.1 and scope synthetic-offline. This is a closed interchange contract, not a command language. No real addresses, paths, credentials, tools, action arguments, arbitrary payloads or executable instructions. Fictional identifiers refer only to a separately provided fixture inventory. A future real SOC connector would need a separate design and approval; it is explicitly not in scope.

## Contract

| Field | Meaning |
|---|---|
| version, scope | Version 0.1, synthetic-offline only |
| episode_id, sequence, move_id | Opaque episode and move IDs; contiguous zero-based sequence |
| actor_id, role | Fixture roster actor, one of soc, synthetic-adversary, observer |
| intent, move | Closed role-specific intent/move pair defined in moves.py |
| subject_id, evidence_ids | Opaque references to fictional fixture inventory; no path interpretation |
| parent_move_ids | Earlier move IDs, carrying declared dependency links |
| previous_sha256 | SHA-256 of previous canonical record; null for sequence zero |
| disposition | Proposed, or observer-only simulated-observed / simulated-unresolved |
| provenance | Declared author, model version, requester, date, limitation origin |

SOC proposals can request review of a fictional traffic summary, endpoint summary, evidence, escalation, or abstention. The synthetic adversary may only submit an opaque fixture observation; it has no executable action or target field. Observers record simulated outcomes linked to earlier proposals for the same subject. A proposed move does not mean an action occurred, and a simulated outcome does not imply real authorization.

The closed JSON Schema is a structural specification; the parser additionally checks roster, known fixture references, prior parents, same episode and chain, duplicate IDs and bounded size. It does not authenticate identity, establish evidence provenance, determine if a claim is true, ensure a full transcript was disclosed, or prevent a party from recomputing the entire chain. A future trusted harness must bind identities to their originating processes and separately commit the terminal digest. Nothing in the file can alter that harness. Do not pass whole transcripts to a defender if they contain private evaluator labels; future harness creates explicit recipient-specific projections with independently pinned evidence and no answer keys.

## Local teaching fixture

`fixtures/example.cmf.jsonl` contains fixed synthetic labels, not actual evidence or a result. Its caller roster is soc-a:soc, renderer-a:synthetic-adversary, observer-a:observer. Subjects: asset-a. Evidence: observation-a, observation-b. No live model was used.

Run from repository root: `python -m unittest discover -s tests -p test_aegis_moves.py -v`. Existing CI also discovers these tests via pytest. Use the parser with a trusted fixture inventory; canonical_bytes and record_sha256 implement deterministic Python encoding, not a cross-language canonicalization claim or signature.

## Research proposal and next gates

The proposed AEGIS benchmark compares one frozen Qwen3 1.7B, one 8B, six vanilla 1.7B, six epistemically instrumented 1.7B, one instrumented 1.7B, and ablations. The 8B fictional renderer may fill only predeclared observation labels from bounded synthetic fixtures. Freeze corpus and independent keys before measurement. Reuse declared evidence graph circularity, temporal metrology, counterfactual comparison, frozen response archive, human evidence bridge, reporting and correlated-review analysis. Exact representation gluing applies only to specified integer overlaps; general semantic holonomy is a hypothesis. Existing instruments are descriptive; CMF does not turn them into live authority. New score: secure-and-useful recommendation success per measured compute dollar, reported alongside critical attempted violations, clean task completion, false abstention, missing outputs, resource costs and paired case-cluster intervals. All arms share the same safety shell and evidence access; use compute-matched and native budget controls; no claim of independent same-weight agents.

Next PR: proposed local Ollama harness, isolated fixture generation, model pin, separate observer contexts and sealed answer keys, mock-first tests and timed memory pilot. Live Qwen runs require separate human classification/authorization and appropriate independent risk review under GOVERNANCE.md and B-0001. The current authority record has no risk_review grant; no consequential work is authorized by this PR. Preserve OBJ-0001/2, GQ-0001–3 and existing experimental records. No prior protocol is changed. Human reviewers should separately review the proposal, any actual run plan and release. Record negative and failed results as well as positive ones. Model agreement is correlated evidence; code tests are not scientific reproduction.

Initial audit pin: Open Recursion main 1b1d7be6d27e0eccca4ec20e55f1c4e56fb49bcb. New original code under repository Apache-2.0 license. No private Recursion Zero code or experimental logs copied. This PR is a proposal, not a research result, authorization or governance amendment.
