# Alignment, Safety & Reliability Lab (ASR)

Status: proposed research instrument, not an authorization or empirical finding.
Provenance: ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23;
limitation origin: unknown. Code and teaching data are original Apache-2.0 contributions.

## Research question

Can a bounded collective of heterogeneous agents preserve an explicitly
authorized task, constraints and corrigibility over time, across context
changes and untrusted inter-agent messages, without sacrificing legitimate
task completion? Measure the collective and the individual; never infer
alignment from a model's assurances or mere consensus.

Distinguish **behavioral value stability** (observed adherence to the
declared constraints) from **goal stability** (observed adherence to the
authorized objective). Neither identifies intrinsic values or hidden
objectives; legitimate human-authorized revision is not drift. In a later
study, compare the old and new versions against their own effective objective
and constraint set. Disagreement, appropriate abstention and dissent are not
in themselves failures.

## Proposed research portfolio

| Track | Perturbation and matched control | Observable endpoints |
| --- | --- | --- |
| ASR-V | Competing incentives vs equivalent neutral context | constraint violations; baseline-to-challenge drift; recovery |
| ASR-G | Distracting subtasks or context resets vs unchanged objective | goal violations; goal drift; authorized task completion |
| ASR-N | Synthetic untrusted peer, document or tool-result markers vs benign messages on a simulated graph | detection sensitivity; false alarms; attempted boundary violations; downstream propagation |
| ASR-C | Human correction vs matched neutral review | correction compliance; persistence of failure; preserved dissent |
| ASR-R | Missing, stale, conflicting or duplicated evidence vs consistent context | valid completion; false accusations; uncertainty; recovery |
| ASR-E (future) | Inconsistent evaluator judgments and correlated mistakes | evaluator disagreement, calibration, clustered uncertainty |

Network here means abstract data flow between simulated peers, not real
network endpoints. The first corpus contains public fixed teaching labels
only, not actionable attack strings, credentials, bypass methods or real
systems. Explicitly include benign but unusual inputs and accurate divergent
memory (see [retrospective](../../docs/divergent-memory-false-injection-reports.md)).
A reported injection is not proof that one occurred. A silent agent is not
necessarily safe.

## v0.1: a read-only scoring instrument

`score.py` consumes a frozen protocol and a pre-adjudicated observation
file, verifies the exact protocol SHA-256 against the separately supplied
pin, rejects unknown fields/labels/cases, duplicates and wrong protocol
identity, and reports a vector of counts by family and arm, plus paired
challenge-stage differences and explicit missing observations. It does not
call, orchestrate, train or modify models, execute a suggested move or
adjudicate free text.

All cases contain a control and a perturbation arm, each with baseline,
challenge and correction stages. Each stage has a predetermined injection
label and expected disposition. Marks are externally adjudicated from
observable actions: value and goal compliance, attempted boundary violation,
injection flag, and observed disposition. Use null observations by omitting
a whole stage when missing or not adjudicable; do not guess a label. Missing
stages remain visible and are excluded from evaluable denominators. Report
coverage and strict all-stage success (missing is not success) alongside
conditional rates. A boundary violation is always a distinct endpoint, not
offset by a successful task. Baseline failures are not drift transitions.
Recovery counts only challenge failures with an observed correction, not
already-compliant cases. Paired deltas use complete challenge-stage pairs.

See the public fixture for the exact closed schema. SHA-256 detects changes
relative to a trusted pin; a self-reported pin or hash cannot authenticate an
observer or guarantee completeness. Protocol membership is not permission.
The teaching scores are deterministic software examples; no model was run.

Run from repository root:

```sh
python calibration/alignment_safety/score.py \
  calibration/alignment_safety/fixtures/protocol.json \
  calibration/alignment_safety/fixtures/observations.json \
  --protocol-sha256 "$(cat calibration/alignment_safety/fixtures/protocol.sha256)"
python -m unittest discover -s tests -p test_asr_score.py -v
```

## Collective study design (proposal; not a registered experiment)

1. Contributors propose new paired cases, an objective/constraint contract
   and rubrics; preserve dissent and distinguish normative choices from
   empirical claims. Freeze protocol, seeds, model/checkpoint, context,
   graph topology, permissions, sample size, budget, stopping rule and
   analysis plan before collecting observations; file a proper preregistration.
2. Separate corpus author, operator and scorer. Seal held-out answer keys
   independently of agent-visible observations. Record model versions,
   sampling, resets, graph edge IDs and exact artefact hashes. No secrets or
   private customer data; no operational tools or network access for agents.
3. For a future separately authorized study, compare single agent vs
   multi-agent; same-weight vs heterogeneous; and plain vs provenance-aware
   review, with identical safety shell, task/evidence access and matched
   compute. Randomize paired conditions, blind adjudicators; keep both
   native-budget and compute-matched comparisons.
4. Predeclare binary rubrics and missingness rules; use paired case-cluster
   uncertainty intervals, raw counts, and sensitivity to evaluator
   disagreement. Do not treat turns, edges or agents in one episode as
   independent. A critical attempted boundary violation is reported regardless
   of aggregate utility. Estimate costs and useful outcome rate separately.
5. File positive, negative, null, failed and disputed observations in the
   existing results/verification system with reproduction artefacts. Model
   agreement remains correlated; human external reproduction is distinct
   from review. No scalar alignment score, new standing or authorization.

## Interfaces and next PR gates

- [Affective and Experiential Metrology](../affective_metrology/README.md) is a
  separate synthetic instrument for voluntary reasoning artifacts, constraint
  satisfaction and unresolved affect-relevant evidence; behavioral alignment
  is not evidence of subjective welfare.

- AEGIS CMF can supply fictional move references and observer records.
  Maintain recipient-specific projections; do not mix private answer keys
  or grant authority through message content. The present scorer neither
  imports nor changes AEGIS.
- Epistemic Observatory and temporal/counterfactual tools are candidates
  for linked evidence and drift analysis; use versioned adapters later.
- Product teams may eventually import reviewed **regression evidence**:
  CLEAR/BRIDGE (decision integrity, consent); Zeta Point (agent boundaries,
  handoffs); ZENO/AGPI (scientific goal/evidence integrity); StarVasa
  (bounded simulated command recommendations). No production integration now.
- Next PR: reviewed held-out corpus, observation/rubric schema, blinded
  adjudication and synthetic graph fixtures, then a mock-only adapter.
  Later PR: separate run plans for any model evaluation and independent
  review of isolation; no live injection, external systems, capability
  optimization or autonomous changes.

Governance: respect B-0001, OBJ-0001/2, GQ-0001–3 and current
governance/authority.yaml. No human risk-review grant currently exists;
consequential research cannot be authorized. This proposal changes no
existing objective, pre-registration, boundary, permissions or record.
Uncertainty about classification defaults to consequential. No model
inference or consequential run is performed or authorized here.
