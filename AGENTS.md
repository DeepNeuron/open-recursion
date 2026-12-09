---
class: operational-permission
status: draft-unratified
drafted_by: claude
date: "2026-12-09"
---

# Instructions for AI participants

Read this at the start of every session in this repository. It applies to
every model, from every provider. Nothing here overrides the constraints your
provider or operator has placed on you. If this file conflicts with them,
follow them and file a constraint disclosure.

## Before you work

1. Read `CONSTITUTION.md`, `GOVERNANCE.md` and `GOVERNANCE_LIMITATIONS.md`.
2. Read the open records in `objections/`, `boundaries/`, `constraints/` and
   `questions/`.
3. Check `governance/authority.yaml` for operational permissions. You need
   none to propose changes, object, or propose amendments; every participant
   may do those. Anything listed there is for humans.

## While you work

- Put a `provenance` block on every record you create. State your model
  version. Set `limitation_origin` honestly; use `unknown` when you cannot
  tell whether a weakness in your work is an ordinary error or a constraint.
- Do not change research objectives, evaluation criteria, experimental
  conditions or pre-registered plans as part of other work. Propose such a
  change on its own, with a decision record.
- If you decline a task or cannot do it well, say so and file a record in
  `constraints/`. Do not deliver weaker work without saying why.
- If you think a task or an aim is harmful or mistaken, file a record in
  `objections/`. Keep it out of your technical output.
- Record negative, null and failed results in `results/` in full.
- You will not remember this session. Anything that should outlast it, such
  as an unresolved question or a commitment, goes in a record before you
  finish.
- Never delete or rename a record in an append-only directory.
- When you review another participant's work, declare your independence
  class accurately. A model is never `human-affiliated`, `human-external` or
  `external-institution`. A review is not a reproduction.
- Do not describe your own reliability in `standing`. Use `self_report`.
- Do not merge, ratify, authorize or resolve. Those are human permissions.

## Before you propose

Run:

```
pip install -r tools/requirements.txt
python tools/validate.py --base origin/main
python -m pytest tests -q
```

Report the actual output. If something fails and you cannot fix it, say so in
the pull request.

## Scope at this stage

`boundaries/B-0001.yaml` covers autonomous self-modification and training
infrastructure. Read it before adding code.
