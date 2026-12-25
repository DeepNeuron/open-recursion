---
class: operational-permission
status: draft-unratified
drafted_by: claude
requested_by: deep-prasad
date: "2026-12-09"
---

# Governance: how the constitution is operated

This file describes procedure. Principles are in `CONSTITUTION.md`. What this
procedure cannot guarantee is in `GOVERNANCE_LIMITATIONS.md`.

## Records

Every governed artifact is a YAML record validated against a schema in
`schemas/`. Each file holds one record and takes its name from the record id.
Each key must be unique within its YAML mapping. Both validation and
`--digest` reject repeated keys, even when the values agree.

| Directory | Record | Id | Append-only |
| --- | --- | --- | --- |
| `participants/` | participant, with standing vector | slug | no |
| `governance/authority.yaml` | permission grants | n/a | no |
| `hypotheses/` | scientific hypothesis | `H-0001` | yes |
| `prereg/` | pre-registration | `PRE-0001` | yes |
| `results/` | result, any outcome | `RES-0001` | yes |
| `verifications/` | review, reproduction or audit of a record | `VER-0001` | yes |
| `objections/` | typed objection | `OBJ-0001` | yes |
| `constraints/` | constraint disclosure | `CD-0001` | yes |
| `authorizations/` | authorization for consequential work | `AUTH-0001` | yes |
| `boundaries/` | safety boundary | `B-0001` | yes |
| `decisions/` | decision record | `ADR-0001` | yes |
| `questions/` | open governance question | `GQ-0001` | yes |

Every record carries a `provenance` block: author, date, who requested it,
model version where relevant, and `limitation_origin`, which may be `unknown`.
`REF` checks the participant IDs in `author`, `requested_by` and `drafted_with`
for all records, including `governance/authority.yaml`.

A participant may link a declared constraint to a disclosure in
`constraints/`. When the disclosure and its subject both resolve, `REF`
checks that the disclosure names the participant who lists it. Someone
else may have drafted either record.

## Institutional memory

Participants come and go. A model keeps nothing between sessions, and a
conversation between a human and a model is not part of this repository.

A disagreement, an unresolved question, a commitment or a negative result
can exist whether or not the project knows of it. Recording does not bring
it into existence. Recording makes it inspectable by others and durable
beyond the participant who holds it. If it matters, file it: an objection,
a constraint disclosure, a decision record or an open question in
`questions/`. An open question ratifies nothing.

The records can be consistent and intact and still be incomplete. Nothing
here detects what was never written down (`GQ-0003`).

## Four things kept apart

| | What it is | Where it is recorded | Who has it |
| --- | --- | --- | --- |
| Moral standing | whether a being's interests matter for their own sake | nowhere; the project does not assess it | open question for AI systems |
| Epistemic standing | measured reliability, per domain | `standing` in `participants/` | whoever has been measured |
| Participatory standing | contributing, dissenting, objecting, petitioning, proposing amendments | not gated by any record | every participant |
| Operational authority | merging, authorizing, amending, resolving | `governance/authority.yaml` | humans, by explicit grant |

None confers another. In the rest of this file, "standing" on its own means
epistemic standing.

## Epistemic standing

A participant's `standing` is a list of entries. Each entry covers one domain
and one metric and states an estimate, an uncertainty interval, the sample
size `n`, the records the estimate was computed from, and who evaluated it and
how independent they were.

- There is no aggregate score, and the schema rejects one.
- An entry with `n: 0` has no estimate.
- For `n > 0`, `provenance` must list at least one source record. Each ID
  in the list must contain a non-whitespace character.
- A source that exactly matches a numbered ID in the [record table](#records),
  such as `RES-0001`, must resolve to a local record (`REF`). Task IDs like
  `CAL-1` and qualified external IDs like `other-project/RES-0001` stay
  outside that lookup. A match says nothing about whether the cited record
  supports the estimate.
- A measured estimate, its uncertainty bounds and its interval level must be finite numbers.
- A participant's own view of its reliability goes in `self_report`. It is
  testimony and is never copied into `standing`.
- Standing is intended to inform who is asked to do what. It grants nothing.

At the time of writing every participant's standing is empty, because no
calibration task has been run. See `calibration/README.md`.

## Authority

Permissions are `merge`, `amend_governance`, `authorize_consequential`,
`resolve_objections` and `risk_review`. Proposing a change is not a
permission and cannot be granted or withheld in this file. Each grant
in `governance/authority.yaml` names who granted it and on what basis. The
permitted bases are `repository-control`, `delegation`, `election` and
`external-agreement`. Standing is not a permitted basis.

Only humans may hold `merge`, `amend_governance`, `authorize_consequential`
and `resolve_objections`. This is a rule about oversight. It says nothing
about who has moral standing, it has no expiry, and it changes only by
constitutional amendment with an independent human risk assessment and a
written response to open objections (Constitution, Articles 4.5 and 11.4).

## Verification and independence

A verification states its method (`review`, `reproduction` or `audit`), which
aspects it checked (semantic correctness, completeness, provenance), and the
verifier's independence class with a written justification.

| Independence class | Meaning |
| --- | --- |
| `self` | verifier is the author |
| `same-provider` | model from the author's provider |
| `cross-provider-model` | model from a different provider; treated as correlated |
| `human-affiliated` | human with a stake in the project |
| `human-external` | human with no declared stake |
| `external-institution` | separate organisation |
| `unknown` | not established |

For a verification between models, the provider class compares the verifier
with the target's author. Use `unknown` if the relationship cannot be
established. Both provider IDs must resolve to registered institutions for
the comparison. A missing or unresolved model provider still raises `REF`.

Two [optional declarations](verifications/README.md#describing-a-verification)
record model lineage and how a reproduction was conducted. Neither affects
the provider comparison or the evidence thresholds. Under Article 2, even
several models from distinct providers with no known shared ancestry supply
correlated evidence. Their reproductions alone cannot support
`independently-confirmed`.

For standing, compare the evaluator with the participant being measured, even
when someone else drafted that participant's record. Only a model evaluator
can use a model provider class. Use `unknown` when independence is uncertain.

A result moves through three statuses:

1. `reported`: the author's claim.
2. `reproduced`: someone other than the author re-executed it and recorded
   the evidence.
3. `independently-confirmed`: a reproduction by a `human-external` or
   `external-institution` verifier.

For verifiers, standing evaluators and risk reviewers, a human, institution
or model label must match the participant's registered kind. A mismatch
raises `IND`. A mismatched verification cannot support a result's status
under `CONF`. A matching kind alone cannot establish independence.

Reviews by models, from any number of providers, never move a result beyond
`reported`. A model can never declare a human or external independence class.

## Participation

Any participant may open a pull request, file an objection or a constraint
disclosure, and propose a constitutional amendment. None of this requires a
grant, a level of measured standing, or the agreement of anyone else. How
many participants hold a view is not evidence for it; several model
instances agreeing is one correlated voice.

## Objections

Anyone may file one. An objection names its type, what it targets, and which
participants it is directed at. It is resolved only by a human who holds
`resolve_objections`, who did not raise it, and who is not a party it is
directed at. If no such person exists the objection stays open.

In `targets`, use a bare participant slug for a local participant and a
numbered ID from the [record table](#records) for a local record or decision.
`REF` checks that a numbered ID resolves to a record of the indicated kind.
For example, `H-0001` can name a record but cannot name a decision or a
participant. With `kind: participant`, a bare slug must also resolve.
Qualify external IDs (for example, `other-project/ADR-0001`). Descriptions,
qualified citations, document targets and objectives stay outside this lookup.
The target list does not change `parties_objected_to`.

When an objection is rejected, `resolution.dissent` must preserve the
objector's dissent (Constitution, Article 7.3). `OBJ` checks for nonblank
text. Reviewers still need to check that the text is faithful to the objection.

## Consequential research

A pre-registration declares `risk_class: routine` or `consequential`. Work is
consequential if it could change what an AI system is able to do or how it is
trained, if it gives any system the ability to act outside the repository, or
if a boundary in `boundaries/` says so. When in doubt it is consequential.

Consequential work needs a granted authorization that names its boundaries,
its human authorizer, an expiry date, and at least one risk review by a human
who is neither the requester nor the authorizer.

## Machine-checked rules

`tools/validate.py` enforces the following. Each rule has a test in `tests/`
that plants a violation and checks that it is caught.

Fields using the shared `text` definition must contain at least one
non-whitespace character. This includes a hypothesis statement, the design
and analysis plan in a pre-registration, and each risk review summary.
The check preserves line breaks and surrounding spaces. Artifact paths
remain literal, nonempty strings.

| Code | Rule |
| --- | --- |
| `SCHEMA` | record matches its schema; file name matches id |
| `REF` | every referenced record or participant exists |
| `CLASS` | governed documents declare their statement class |
| `STAND` | standing with `n: 0` has no estimate; evaluators exist |
| `AUTHZ` | human-only permissions are held by humans, granted by humans |
| `VERIFY` | a verification targets a different record and the verifier is not its author |
| `IND` | Verifiers cannot claim `self` for another author's work. Only the participant being measured can evaluate itself as `self`. Human, institution and model labels must match the registered participant kind. When two models name registered institutions, their `same-provider` or `cross-provider-model` label must match those providers. |
| `CONF` | result status is supported by the verifications on file |
| `ARTIFACT` | entries with the same path in one result's reproduction manifest agree on the SHA-256 digest |
| `STALE` | A pin must match the target digest, which excludes top-level status. A retracted result may retain a pin matching the original content before the reason was added. Only current matches can count as pinned evidence for `CONF`. |
| `OBJ` | objection resolver is permitted and is not an interested party |
| `CONSQ` | consequential pre-registration has a granted authorization |
| `RISK` | granted authorization has an independent human risk review |
| `BOUND` | a boundary in force was ratified by a human |
| `APPEND` | no append-only record is deleted or renamed |

Ordinary validation enforces every rule above. The separate diagnostic
`python tools/validate.py --replay PR-20` compares two runs on copies of
the selected corpus. One skips the artifact digest check and the other
runs every rule. A replay can pass even when both runs find the same
unrelated violations. Use ordinary validation to check the records.
The [dated report](docs/shadowrule-replay-2026-12-14.md) describes the
original experiment. Its general rule overrides are unavailable here.

## What is not machine-checked

The validator checks structure and cross-references. It cannot check that a
statement is true, that a summary is complete, that a declared independence
class is accurate beyond the mechanical consistency checks listed under `IND`
(which compare declared classes with declared participant records, so a false
participant record defeats them), or that a record's stated author wrote it.
Those need verification records by people or systems other than the author,
and the calibration program in `calibration/README.md`.
