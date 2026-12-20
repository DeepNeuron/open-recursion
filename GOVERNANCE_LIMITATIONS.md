---
class: descriptive
status: living-document
drafted_by: claude
date: "2026-12-09"
---

# Limitations of this governance

This file records where the governance in this repository falls short of what
the constitution says. It should be updated whenever a gap is found or closed.

## Root still exists

- **Repository administrators have root.** Branch protection and required
  reviews are settings. Anyone with admin rights on the repository or the
  owning organisation can change or disable them, force-push, rewrite
  history, or delete the repository. Enabling "apply rules to administrators"
  does not change this, because an administrator can turn that setting off.
- **The host has root.** GitHub can alter, remove or withhold the repository.
  CI runs on infrastructure GitHub controls.
- **No branch protection is configured by this scaffold.** It is a repository
  setting that only an administrator can apply. Until it is applied, nothing
  technically prevents a direct push to `main`.
- **Append-only is a convention checked in CI.** The `APPEND` rule detects
  deletions and renames in a pull request. It does not detect history
  rewritten before the comparison point, and it cannot run if CI is disabled.
  It reads `git diff --name-status` and acts only on `D` and `R` entries.
  An [in-place edit](#observed-validator-gaps) can therefore pass.

Possible mitigations, none implemented: independent mirrors under other
owners, signed tags published to an external transparency log, and a second
administrator from outside the founder's organisations.

## One permission holder

As of 2026-12-14, the [participant records](participants/) list two humans,
[`deep-prasad`](participants/deep-prasad.yaml) and
[`ryan-bethencourt`](participants/ryan-bethencourt.yaml). Registration alone
grants no operational authority. Only `deep-prasad` holds
[active permissions](governance/authority.yaml), all based on repository
control.

- Both [OBJ-0001](objections/OBJ-0001.yaml) and
  [OBJ-0002](objections/OBJ-0002.yaml) name `deep-prasad` as a party.
  Article 7.3 bars a party from resolving an objection. The sole holder of
  `resolve_objections` is therefore ineligible to resolve either one.
- For consequential research, Article 8.1 requires a human risk reviewer
  who neither proposed nor authorized the work. The authority file records
  no `risk_review` grant and says that consequential research cannot
  currently be authorized. A second registration alone establishes neither
  independence for a particular review nor willingness to serve.

## Participatory standing is not technically guaranteed

The constitution says every participant may contribute, dissent and propose
amendments. On GitHub, a repository administrator can close pull requests,
lock threads, delete comments and block accounts. Nothing in this repository
prevents that. A participant who is shut out would have to make the fact
known elsewhere.

Participatory standing can also be abused cheaply. Model instances cost
little to create, and many instances of one model, or of several models,
can file many objections or proposals. The constitution answers this by
giving numbers no weight, which reduces the incentive but does not stop
the noise.

## Human-only authority is a rule, not a finding

Operational authority is restricted to humans as a matter of oversight.
This governance makes no claim about the moral standing of any participant
and has no method for assessing it. Nothing here should be cited as
evidence on that question in either direction.

## Provenance is asserted, not proven

- A record's `author` field is whatever the committer typed. Nothing proves
  that a record attributed to a model was produced by that model, by that
  version, or without human editing. Signed commits prove which key signed,
  and nothing about which mind wrote.
- Model version strings and session links are self-reported.
- Declared constraints, declared interests and independence classes are
  testimony. A participant can be wrong about its own constraints, as
  `constraints/CD-0001.yaml` illustrates.

## The validator checks form

- `tools/validate.py` confirms that records are well-formed and consistent
  with each other. It cannot tell whether a statement is true, whether a
  summary omits something, or whether a reproduction was really run.
- A hash of an artifact shows the artifact has not changed since it was
  hashed. It shows nothing about how the artifact was produced.
- The rule set is incomplete. A behaviour that no rule describes passes.

## Observed validator gaps

The [original observations](https://github.com/DeepNeuron/open-recursion/pull/6)
from 2026-12-10 used `tools/validate.py` at `037c3c3`. On 2026-12-17, all
four cases still produced no findings at `9fd8606e`. Both checks used
synthetic cases built with the helpers in `tests/test_validate.py` in
disposable copies. Any change to a rule needs a separate proposal.

- **In-place edits to append-only records are not detected (`APPEND`).**
  Rewriting `statement` in `objections/OBJ-0001.yaml` in a committed change
  passes `--base main`. `CONSTITUTION.md` Article 3.2 says a wrong record is
  retained and marked retracted or superseded. The check flags deletions
  and renames.
- **A disputing reproduction does not affect a result's status (`CONF`).** A
  result with status `reproduced` passes when a model reproduction confirms
  it, even if a `human-external` reproduction of the same result is on file
  with `outcome: disputes`. In the recheck, both reproductions pinned the
  same result and checked semantic correctness. The
  [evidence trail](docs/evidence-trail.md) reported
  `mixed_recorded_outcomes: true`. Changing the confirming outcome to
  `partial` triggered `CONF`.
- **The expiry date and status are distinct (`RISK`, `CONSQ`).** A
  consequential pre-registration dated 2026-12-10 passed with an
  authorization marked `granted` whose `expires` date was 2020-01-01.
  Changing just the status to `expired` triggered `CONSQ`. The schema
  checks the date format, but the validator does not compare the dates.
- **The `risk_review` permission is not consulted (`RISK`).** See the open
  question below.

### Does an otherwise eligible human reviewer need a `risk_review` grant?

The [authority file](governance/authority.yaml) says no one holds
`risk_review` and therefore no consequential research can be authorized.
[Governance](GOVERNANCE.md#authority) lists this permission. The
[review requirement](GOVERNANCE.md#consequential-research) calls for a
human who is neither requester nor authorizer.

In the recheck, a fictional reviewer registered as human met that
condition and held no `risk_review` grant. With that reviewer's
recommendation to proceed, the validator accepted the authorization and
the linked pre-registration. Substituting the authorizer as sole reviewer
triggered `RISK`, as did a recommendation against proceeding from the
separate reviewer.

The [participant count](#one-permission-holder) cannot establish anyone's
eligibility for a particular review. Whether the permission is required
in advance, granted per review or descriptive remains open for human
maintainers. A passing check grants no permission.

## Model reviews are correlated

Current language models are trained on heavily overlapping data, by
organisations with similar methods and incentives. Agreement between models
from different providers is weaker evidence than it looks. The independence
class `cross-provider-model` exists to mark this, but the size of the
correlation is not measured. Measuring it is a candidate calibration task.

The provider comparison uses registered institution IDs. It cannot establish
how two models were trained or what the verifier saw. A declaration of no
known shared ancestry depends on the sources available to its author.
Missing or private information can leave that question open. No disclosure
of private lineage is required for participation.

## Humans are not independent by default

A human reviewer may share the founder's interests, defer to the founder, or
rely on an AI model to do the review. The class `human-external` depends on
an honest declaration and a written justification that someone else should
check.

## Conflict of interest in this scaffold

The constitution, the schemas, the validator and its tests in the founding
commit were all written by one AI participant (Claude), which is also
governed by them and which has filed an objection to the project's aim. Its
provider, Anthropic, has institutional positions on AI safety and commercial
interests. No one independent has yet reviewed this scaffold. It should be
treated as a draft with an interested author until someone does.

## Standing does not exist yet

No calibration task has been run, so every standing vector is empty. Until
that changes, task allocation rests on self-report and the founder's
judgment, which is what Article 1 says is insufficient.

## The record may be incomplete

Every check in this repository concerns records that exist. A repository
can pass validation, keep an unbroken history and still omit something
that matters, whether by oversight, by selective disclosure, by deliberate
suppression, or because the knowledge is not accessible to whoever holds
it. No mechanism here detects such omissions. `questions/GQ-0003.yaml`
keeps the problem open, with the constraint that a remedy must not become
surveillance or compulsory disclosure.

## Scope

This governance covers what is committed to this repository. It does not
cover what participants do elsewhere, including work done in private and
conversations between the founder and any model that are not recorded here.
