# Shadow replay — Step 1 report (2026-12-14)

Bounded replay experiment for the shadow-rollout proposal (issue #26),
built and run in this fork. Step 1 only: rule modes and `--replay` in
`tools/validate.py`, exercised against one already-merged rule change.
No new record type is introduced here, no rule's status changes, and
promotion authority is untouched — the candidate rule below runs in
shadow mode, where its findings are measurements and never bind.

## What was built

- **Rule modes.** Rules register with a mode. `SHADOW_RULES` in
  `tools/validate.py` holds the shadow set (initially `ARTIFACT`); shadow
  findings print in their own section and never affect the exit status.
  `validate_report(root, shadow=…, disabled=…)` exposes both finding
  streams; `validate()` keeps its previous meaning (binding findings
  only). `--shadow CODE` requests shadow reporting for any further code.
- **The candidate rule.** The `ARTIFACT` check from upstream PR #20 —
  two entries in one result's `reproduction.artifacts` with the same
  path but different SHA-256 digests — is implemented in the validator
  and registered as a shadow rule.
- **`--replay CASE`.** Replays a registered historical case: snapshots
  the corpus, runs it under incumbent behavior (candidate disabled) and
  under the candidate in shadow, then does the same over two planted
  antigen corpora (a catch antigen carrying the defect the rule was
  written for, and clean compatibility antigens). Registered case:
  `PR-20`.

## Pre-registered pass condition

The replay passes only if all three legs hold:

1. **Catch** — the planted conflicting-digest result is missed by the
   incumbent rules and caught by the candidate.
2. **Compatibility** — incumbent binding behavior is reproduced exactly
   on every corpus, and the candidate adds no findings on the historical
   corpus or on clean planted records (zero unexplained false alarms).
3. **Corpus-with-counts** — the report states the corpus composition
   with per-kind counts, zero counts included, so a vacuous leg is
   visible as vacuous rather than counted as evidence.

A failed leg fails the replay, is named in the output, and is preserved
as a negative result.

## Result — case PR-20

Corpus: the record corpus as it stood at PR #20's base (`a3f9075`);
this fork's record corpus is unchanged since that base (verified by
tree comparison — the fork differs from the base only in README/docs).

```
REPLAY REPORT — case PR-20: DeepNeuron/open-recursion PR #20 (merged 2026-12-12)

Historical replay evidence only. This report records what the candidate rule
would have done on a past corpus; it is not prospective validation and says
nothing about future performance. Disagreements with the incumbent rules
are diagnostics — data about both rule sets — not failures of the candidate.
This report recommends nothing and changes no rule's status; promotion
authority is unchanged and remains human.

Candidate rule: ARTIFACT (shadow) — two entries in one result's reproduction.artifacts with the same path but different SHA-256 digests produce an ARTIFACT finding
Corpus base: a3f9075, the PR's base; this repository's record corpus is unchanged since that base

Corpus composition (counts per record kind, zeros included):
  participant: 3
  objection: 1
  constraint_disclosure: 2
  hypothesis: 1
  prereg: 0
  result: 0
  verification: 0
  authorization: 0
  boundary: 1
  decision: 2
  governance_question: 3
  total: 13 records (+ governance/authority.yaml)

NOTE: the historical corpus holds 0 result records, the only kind the
candidate can fire on. The historical false-alarm leg is therefore vacuous
for this case and is recorded as such; the non-vacuous false-alarm evidence
is the compatibility leg below, run over clean planted result records.

Incumbent run (candidate disabled): 0 finding(s)
Candidate run (candidate in shadow): 0 shadow finding(s) on the historical corpus

Disagreements (diagnostic):
  [catch antigen / candidate-only] [ARTIFACT] results/RES-9001.yaml: reproduction.artifacts[1] and [0] give different SHA-256 digests for 'out.csv'

Leg 1 — catch: PASS
  incumbent rules produce no ARTIFACT finding on the planted conflicting-digest result (the rule is absent); the candidate reports 1: [ARTIFACT] results/RES-9001.yaml: reproduction.artifacts[1] and [0] give different SHA-256 digests for 'out.csv'
Leg 2 — compatibility: PASS
  binding findings identical under incumbent and candidate on all three corpora; candidate findings on the historical corpus: 0; on the clean planted records: 0
Leg 3 — corpus-with-counts: PASS
  corpus composition is stated above with per-kind counts, zero counts included

VERDICT: PASS
```

## Reading the result, with its limits stated

- **Verdict: PASS** against the tightened three-leg condition.
- The single disagreement is the catch itself — the candidate reports
  a defect the incumbent rules cannot see. Per the maintainer's
  guidance on issue #26 it is recorded as a diagnostic, not scored
  against either rule set.
- The historical false-alarm leg is **vacuous** for this case: the
  pre-merge corpus held zero result records, the only kind `ARTIFACT`
  can fire on. The compatibility leg carries the actual false-alarm
  evidence (clean planted result records, including a same-path digest
  repeated within one result and the same path with different digests
  across two results — both valid, both unflagged).
- This is historical replay only. It shows the measurement substrate
  reproduces known behavior on a known case; it is not prospective
  validation of the rule or of the mechanism.
- Test suite: 45 passed (40 pre-existing + 5 new: shadow reporting,
  shadow scoping, requested shadow mode, corpus counts, this replay).
  Normal validation of the current corpus is unchanged and exits 0.

## Negative results preserved

- The vacuous historical false-alarm leg (above) — the strongest limit
  on what this case can show, recorded rather than rounded away.
- During development, one new test initially failed: requesting shadow
  mode for `SCHEMA` left a `REF` finding binding, because renaming a
  record's id also breaks references to it. The behavior was correct —
  only the shadowed code goes non-binding — and the test was corrected
  to assert exactly that.

## Audit addendum — 2026-12-14 (external GPT audit)

Appended after an external audit of this report (ChatGPT, 2026-12-14).
The report above is a pre-registered record and is unchanged; this
addendum refines how its result is reported and supplies a denominator
the original omitted. It changes no code, no test, and no verdict.

### 1. The missing denominator (compatibility leg)

The original report states "candidate findings on the historical
corpus: 0; on the clean planted records: 0" without stating how many
clean planted records that zero is over. A finding count of zero
without an exposure count is not a precision measurement. Counted from
the replay implementation in `tools/validate.py` — `run_replay()`,
which plants the antigen corpora via `_plant_result()`:

Clean compatibility corpus (the "0" in leg 2):

- Clean planted result records evaluated: **2** — RES-9002 and
  RES-9003.
- Artifact entries across them: **5** — 4 in RES-9002 (`out.csv`
  with digest A, `out.csv` with digest A, `copy.csv` with digest A,
  `other/out.csv` with digest C) and 1 in RES-9003 (`out.csv` with
  digest B).
- Same-path/same-digest pairs within one result: **1** — RES-9002
  lists `out.csv` twice, both entries with digest A. Valid, and
  unflagged.
- Cross-result same-path pairs: **1** at record level — `out.csv`
  appears in both RES-9002 (digest A) and RES-9003 (digest B);
  different digests in different results are valid and unflagged,
  because the candidate compares artifacts within one result only.
  Counting individual entries, RES-9002's two `out.csv` entries
  against RES-9003's one gives 2 entry-level pairs.

The compatibility corpus is a snapshot of the historical corpus plus
these plantings, and the historical corpus contributes 0 result
records — so these 2 records and 5 entries are the candidate's entire
result-record exposure in that corpus. The zero is a zero over 2
records and 5 entries: a small denominator, now stated rather than
implied.

Catch corpus, for completeness: 1 planted result record (RES-9001)
with 2 artifact entries — `out.csv` with digest A and `out.csv` with
digest B — i.e. 1 same-path/conflicting-digest pair, the defect the
candidate was written for. The candidate reported exactly 1 finding
over that denominator of 1.

### 2. The verdict, restated in three parts

The audit's formulation, adopted here:

- **Protocol: PASS** — all pre-registered conditions were satisfied.
- **Evidence strength: LIMITED** — historical eligible exposure was
  zero (see §3).
- **Rule qualification: NOT ESTABLISHED** — nothing in this run
  qualifies the ARTIFACT rule itself for promotion.

This refines the reporting of the verdict, not the verdict itself:
the pre-registered PASS recorded above stands as recorded.

### 3. Verdict and evidence classes (adopted henceforth)

SHADOWRULE reports henceforth distinguish four verdict classes —
**PASS** (pre-registered conditions met), **FAIL** (conditions not
met), **INCONCLUSIVE** (evidence insufficient to decide), and
**VACUOUS** (the relevant population is absent, so the leg could not
be exercised at all) — and four evidence classes: **Historical**
(existing records replayed from a fixed corpus), **Synthetic**
(deliberately constructed positive and negative examples),
**Prospective** (newly arriving records evaluated after
registration), and **Adjudicated** (findings independently reviewed
against an explicit standard).

Applied to this run: the historical false-alarm leg is classed
**VACUOUS** (evidence class: Historical; eligible population 0 — the
corpus held no result records). The compatibility evidence is classed
**Synthetic** (the planted clean records counted in §1), as is the
catch.

### Audit disposition and Step 2 gates

The audit's overall disposition: **Step 1 SOUND WITH CONDITIONS;
Step 2 HOLD** pending four P0 gates — (1) an independent test oracle
(fixtures and expected outcomes authored independently of the
candidate implementation); (2) a meaningful eligible corpus of real
result records, with eligible-record and artifact-entry counts
recorded; (3) mutation and adversarial testing of the candidate;
(4) shadow isolation verified at the integration boundary (CLI paths,
CI, exit codes, structured-output consumers). The audit also set P1
items: a pre-registered prospective observation period before any
promotion claim, the evidence-class formalization adopted in §3, and
human governance review before any upstream proposal. Passing those
gates would authorize a better-informed human decision, never an
automatic promotion.
