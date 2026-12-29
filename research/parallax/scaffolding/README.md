# PARALLAX · The Incremental Value of Scaffolding

[Stage-one design](PROTOCOL.md) · [Product criteria](PRODUCT.md) · [Threats to inference](ATTACK.md) · [Registration](../../../prereg/PRE-8271.yaml)

This directory contains an offline rehearsal for a four-arm Copilot claim-audit study.
No holdout has been sealed. The rehearsal uses fake participants and fabricated
answers, including the cases occupying the "real" slots. No model runs or
independent human review are represented here.

## Check feasibility before spending a session

The primary rule requires the lower bound on D minus B to exceed 5 percentage
points. The registered allowance is sqrt(2 log(80) / 1600), about 7.401 points.
The observed advantage must therefore exceed 12.401 points. One net win means
one extra correct case after subtracting losses across paired trials.

| Comparison | Minimum net wins by D | Largest comparator score compatible with success |
| --- | ---: | ---: |
| D vs B, primary | 199 | 1,401 / 1,600 |
| D vs A, candidate requirement | 199 | 1,401 / 1,600 |
| D vs C, candidate requirement | 119 | 1,481 / 1,600 |

For example, with 1,440 correct prompted reviews and 1,600 correct tool-assisted
reviews, the lower bound is only 2.599 points. The registered primary outcome
is inconclusive. The boundary tests use the frozen Python scorer. Lean proves
the feasibility limits conditional on the integer cutoffs. The probability
bound, source independence, rating quality and model performance are outside
that proof. Never stop the holdout early based on these calculations.

## Rehearse locally

Run from this directory in the proposed checkout with Python 3.10 or newer.

```sh
python -m unittest -v test_gate test_custody
lean Scaffold.lean
```

The end-to-end test uses a temporary folder. It runs all four offline steps,
changes one response after commitment, checks rejection, restores the synthetic
fixture and reconciles two separate rating files and a third decision. The
16 domain × origin × status cells each have 100 cases. Every arm appears
exactly 25 times per position in each cell. The two frozen Python helpers
also run against the repository's public examples in a separate control.

## Private handoffs

Use a fresh, access-controlled directory OUTSIDE the checkout. Keep the original
inputs, transcripts and commitments with the custodian. The code never calls
Copilot or sends files. These commands are for the external custodian after
the independent sampling, key review and role assignments in PROTOCOL.md.
Keep the code and frozen source checkout unchanged for the whole batch.

1. Assemble `private.json` as an object with `config` and `cases`. See
   `rehearsal()` in test_custody.py for the exact shapes. Use `holdout` only
   for independently sourced cases. Record the sampling specification,
   CLI/model/backend identifiers, decoding, price schedule, common context
   ceiling, batch budget in micro-USD and distinct participant IDs. Each
   case contains a private plan row, a public packet and a private key
   mapping every claim ID to its reviewed criteria, defects and evidence.
   The operator prepares the packet without seeing the key. Include original
   evidence and locators in the evidence string. Supply rates in the frozen
   check_rates input format and trail in overlap format. Use null for any
   unsupported encoding. All arms see the same packet. Only D receives the
   computed outputs. Inspect the packet for any label or injection of extra
   information before locking.
2. Run `python custody.py freeze DIR`. It writes seed.json, lock.json and
   jobs.json exclusively. Archive the printed lock digest with lock.json
   outside the operator's control before collection. The digest covers the
   implementation, settings, seed commitment, plan, per-case commitments,
   helper inputs and outputs, prompt bytes, assignment and order. Publish
   only reviewed commitments. Keep seed, keys, internal IDs and plans private.
   Give the operator jobs.json and the common runtime settings. Send only
   the prompt field to each fresh subject session. The CLI checks the
   reconstructed schedule against logged identifiers and prompt hashes.
3. Record the 6,400 raw observations in order in raw.json. See `responses()`
   for required fields. Keep the full answer, including partial timeout
   text. Use returned, refusal, timeout, malformed or over_budget. Retain
   failures and all original provider logs. Record actual elapsed time,
   costs, operator time and token counts. Preserve evidence for every state
   assignment. A stopped study is inconclusive and must be reported as such.
   Run `python custody.py commit DIR --lock LOCK_DIGEST`. Archive its printed
   raw digest independently before releasing any keys or requesting grades.
4. Run `python custody.py blind DIR --lock LOCK_DIGEST --raw RAW_DIGEST`.
   Distribute blind.json independently to each rater. It contains anonymous
   tags, evidence, reviewed keys and returned answers. JSON answers are
   rendered in canonical form for display. Malformed text stays intact.
   Preserve raw text for audit. Operational failures automatically count as
   unsuccessful and adverse. Review their classifications against logs.
5. Keep rater1.json and rater2.json separate until both are fixed. Each
   contains an array of objects with tag, vote and reason. Use success for
   complete correctness, adverse for a clean false alarm or critical false
   assurance, error for other incorrect answers and malformed for format
   failures. The file `adjudicator.json` must
   cover precisely the disagreements with the same fields. Use an empty
   array for agreement throughout. Retain all original rationales.
6. Run `python custody.py score DIR --lock LOCK_DIGEST --raw RAW_DIGEST`.
   The private report.json contains assigned rows, disagreement counts,
   telemetry, and the frozen numerical screens. Review the protocol's
   remaining sensitivity, subgroup, citation and economic analyses separately.
   No output authorizes release.

### What a successful replay establishes

Consistency with supplied commitments depends on independently archived digests.
A caller can fabricate an entire internally consistent batch. Role IDs do
not establish identity, external independence or chronology. The tool cannot
detect disguised duplicates, secret access to keys, leaking prose, false
telemetry, unlogged retries, backend substitutions behind a stable identifier
or an operator presenting a different prompt. Human checks of source rights,
key custody, packet equivalence, raw logs and judgments remain necessary.
Do not publish a holdout or identify raters without permission.

Provenance: ChatGPT (GPT-6), requested by Deep Prasad, 2026-12-28.
Limitation origin unknown. Author self-check only.
