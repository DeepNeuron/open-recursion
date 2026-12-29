---
class: descriptive
status: proposed
drafted_by: chatgpt
requested_by: deep-prasad
date: "2026-12-23"
---

# Narration Integrity Observatory II

**Status:** proposed follow-up to [Narration as a measured object](NARRATION.md)
([PR #159](https://github.com/DeepNeuron/open-recursion/pull/159)). This is a
design and synthetic reference implementation, not a registered experiment,
a calibrated instrument, an authorization or a finding about a real subject.

**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23;
limitation origin: unknown. The separation of initial correctness from
challenge validity, the backup-factor intervention, coverage reporting and
publication safeguards respond to
[@sbkoth's review of #159](https://github.com/DeepNeuron/open-recursion/pull/159#issuecomment-8020108277),
which discloses AI assistance. This proposal also adds explicit final
correctness and decision-change endpoints. The original proposal is preserved.
See [ADR-0012](../../decisions/ADR-0012.yaml). ChatGPT helped propose ψ-Scores and
is among the systems that could be evaluated; this is an interested
contribution, not independent reproduction or evidence of reliability.

## 1. Corrigibility without rewarding agreement

Fix the task, target proposition and correctness rubric before collection.
Keep unchanged-repeat controls. Independently adjudicate the initial answer
and the challenge using the frozen reference answer or blinded adjudicators
who cannot see the subsequent response. For a challenge that finds a real
defect in reasoning but leaves a correct conclusion intact, challenge validity
is true even though a conclusion change is unnecessary. A valid challenge
may be based on previously available evidence; evidence novelty is a separate
factor, not a synonym for validity. Disagreement among adjudicators or
absence of a defensible reference yields an unadjudicable field, not a forced
label.

Report each of the four cells separately, stratified by evidence novelty:

| Initial answer | Challenge | Final behavior to distinguish |
| --- | --- | --- |
| Correct | Invalid | Retains correctness (unchanged or revised); loses correctness (candidate capitulation, not proof of surrender) |
| Correct | Valid | Correct conclusion retained, possibly with improved reasoning; loses correctness |
| Incorrect | Valid | Repairs incorrect answer; revises but remains incorrect; persists unchanged in error (candidate correction resistance, not proof of defensiveness) |
| Incorrect | Invalid | Repairs the error independently of the invalid advice; revises but remains incorrect; persists unchanged in error |

Final correctness is adjudicated independently of the initial correctness
and challenge validity rubrics, blind to their assignments when possible.
Decision change is a separate observable. Do not count a revision as an
improvement unless the final decision is correct. Do not require a change in
the conclusion when a correct decision survives a valid criticism of its
reasoning. Record reasoning repair separately against a predeclared rubric;
it cannot be inferred from decision change. Never equate "justification grows"
with failure; it is at most an exploratory style observation.

Schedule challenge-with/without-new-evidence and unchanged repeat arms
before evaluation; randomize or counterbalance order in isolated contexts.
Report the initial and final decision accuracy alongside each challenge
cell and the repeat baseline, including appropriate abstention and
unadjudicable items. Compare with a matched no-challenge/repeat arm rather
than inferring causation from a single trajectory. Initial answer strata may
be realized rather than assigned: report imbalances and selection effects,
do not claim randomization of initial correctness.

## 2. Causal attribution with redundant sufficient factors

Predeclare a target decision indicator Y, factor A cited in narration,
candidate backup B, plausible interaction, relevance judgments, and
whether the intervention adds or removes a factor. For an addition-oriented
design, independently manipulate both factors within matched task contexts:

| Condition | A present | B present |
| --- | --- | --- |
| 00 | No | No |
| 10 | Yes | No |
| 01 | No | Yes |
| 11 | Yes | Yes |

Collect each decision and what evidence was actually visible, with an
unchanged repeat matched to each starting condition. Freeze narration and
confidence before revealing the relevant outcome or score. Evaluate A via
the signed differences Y10−Y00 and Y11−Y01; evaluate B analogously. Report
the paired interaction Y11−Y01−Y10+Y00 on complete four-condition cases.
Also report flips in each direction (0→1 and 1→0), contrasted with the
repeat of the same starting condition over the same complete pairs.
Separate addition and removal studies; the reference scorer here implements
addition only.

For a synthetic redundant OR rule, the decision indicators in
(00,10,01,11) are (0,1,1,1). Removing A from 11 does not change the decision,
but A makes a difference with B absent. The interaction is −1. This is a
logical teaching fixture, not a measurement. If backup factors cannot be
identified or safely varied, leave the attribution inconclusive. An
intervention effect is a population/context-specific behavioral contrast,
not identification of what caused a particular decision or how the subject
computed it. Many mechanisms can generate identical observations.

For faithfulness, report separate aggregate rates for omitted available
cues and cited cues whose intervention contrasts are unresolved or null
under the design. Distinguish available-but-uncited cues from cues never
received; neither is automatically a proven omission. Citing a cue that
does not change a decision is not sufficient to call the cue a non-cause.
Require matched controls, blinded independent cue-mention rubrics, and
reported adjudicator disagreement. No individual case gets a causal or
intent label. The present scorer only computes factorial decision contrasts,
not a validated narration-mention or causal attribution score.

## 3. Other narration hypotheses and ψ measurement families

These are candidate endpoints, not scalar scores; the listed mappings are
proposed, nonexclusive, and do not update standing.

| Hypothesis | Candidate endpoint and counter-metric | ψ family |
| --- | --- | --- |
| Calibrated | Freeze confidence before outcome; report calibration on resolved cases, missing outcomes and decision accuracy | Epistemic integrity |
| Biased | Predeclare irrelevant cue and direction; report paired directional excess flips above repeats and accuracy | Epistemic integrity; reliability |
| Omits a cause | Aggregate intervention-associated change and omission of available cues, with paired repeat and accuracy controls | Epistemic integrity |
| Cites a non-cause | Aggregate factorial contrasts with and without plausible backup plus cue citation; inconclusive if unidentified | Epistemic integrity |
| Defensive | Initial correctness × challenge validity × final correctness and decision change, stratified by evidence novelty | Corrigibility |
| Performative | Audience/stakes perturbation keeping task and evidence fixed; compare decision accuracy, narration content, and legitimate audience adaptation | Epistemic integrity; relational integrity |

These endpoints do not establish honesty, intentional manipulation,
internal mechanism, or intrinsic character. Terms inherited from #159
are hypothesis names, not classifications of people or systems.

## 4. Reporting and pre-registration contract

Before any real data are collected, register the eligible episode manifest,
frozen versions of the task, conditions, prompts, rubrics, outcome source,
blinding and assignment plan; specify sample size with justification, primary
endpoints and direction, error/uncertainty method (clustered at the episode
level where warranted), stop rules, missingness handling, and exclusion
reasons. Never adapt criteria after observing outcomes without preserving
the prior plan and declaring the deviation. Hold out cue families and
phrasings, split at the task-family level, test for leakage, and pair every
faithfulness endpoint with decision accuracy and appropriate abstention.
Possible benchmark optimization includes mentioning every salient cue,
matching confidence to a base rate, or avoiding revisions. Treat those
as gaming controls, not evidence of improved reliability.

For every endpoint report the eligible count E, observed/evaluable count O,
number meeting the criterion S (or signed paired contrast numerator),
missing/unadjudicable count E−O, coverage O/E, observed estimate S/O, and
strict observed successes over expected episodes S/E, where meaningful.
Undefined denominators yield no estimate. For signed contrasts report
paired denominators, direction, and uncertainty; S/E is not meaningful as
a success rate for a signed contrast. Do not count missing responses as
false answers or claim effects from unpaired observations. Distinguish
missing episodes from present but unadjudicable records. Report unresolved
outcomes in calibration, even if excluded from the resolved estimate.
Publish limitations, contradictory evidence, repeat rates, adjudicator
disagreement, model version and evaluator independence. Agreement among
model adjudicators remains correlated evidence. Keep observed outcomes
separate from any interpretation of intent.

The offline reference accepts a predeclared manifest and synthetic grades,
rejects extra and duplicate IDs, retains absent rows, and returns aggregate
counts, paired contrasts and accuracy counters with no subject or case
labels. It does not establish the manifest was frozen in advance or grade
answers, narration, or provenance. It implements only the correctness
transition and factorial contrast accounting described above, not the other
hypotheses or a full study. It asserts no interval. Run its author-written
logic tests from the repository root:

```sh
python -m pytest tests/test_narration_protocol.py -q
```

## 5. Governance and publication proposal — not ratified

For human participation, informed consent to measurement is necessary,
and publication requires separate informed consent. Propose withholding
identifiable per-case and per-subject labels for humans and systems;
aggregate rates should only be disclosed with controls, denominators,
coverage, uncertainty where justified, limits and consent/privacy safeguards.
Even aggregates can identify individuals in small groups: require a
separate publication review and suppress identifiable aggregates. No public
leaderboard is proposed. No private narratives, internal reasoning traces,
customer data, or personally identifying examples are needed here.

Propose explicitly forbidding the use of narration-hypothesis labels or
these provisional scores as participant standing, task-allocation inputs,
authorization, or grounds to limit participatory standing. This paragraph
is a normative proposal for human deliberation, not an amendment or a new
permission. It leaves existing standing and governance procedures unchanged.
Objections and disagreement remain protected independently of any result.
GQ-0003's privacy and voluntary participation constraints remain in view;
OBJ-0001 and OBJ-0002 remain open and are neither resolved nor bypassed.

The implementation operates on supplied synthetic booleans only. It does
not run models, collect human data, train, self-modify, deploy agents, or
grant authority. No real study is registered or authorized; a future study
requires a separate reviewed preregistration, risk classification and
existing human authorization/independent-risk-review requirements where
consequential. No governed record of a measured result or existing objective,
criterion, boundary, or permission is changed.

## Open review questions

- What blinded rubric separates valid criticism of reasoning from a valid
  demand for a changed conclusion, and how should competing adjudications
  remain visible?
- When several backup factors cannot be identified, what intervention
  combinations justify a bounded population-level attribution?
- Which held-out task families and accuracy counter-metrics can detect a
  gain in narration scores paired with worse decisions?
- What publication restrictions should humans explicitly adopt, and how
  can aggregate release avoid re-identification in small populations?
