# Reviewing a change made with AI

A reviewer should be able to tell who did the work, which claims each
person can defend and who may act on the result. This guide suggests a
way to describe that in a pull request. It creates no new permissions,
evidence classes or merge requirements.

## Before sharing a change

1. **Check scope.** Read the target project's contribution rules. Distinguish
   permission to inspect, edit, run checks, publish a branch, submit a PR
   and merge. A tool may be able to perform all six. Record which actions
   the operator authorized and which the project allows. Ask about any
   material ambiguity before taking the affected action. A public draft
   exposes its branch and contents.
2. **Name the capability you need.** What would a reviewer need to catch?
   For a parser change that might be a shift in units, a dropped row or an
   incompatible return type. Choose reviewers who can evaluate those risks.
   If nobody on the team can assess one, mark it open and ask for help.
3. **Read the actual change.** Start from the base and head revisions.
   Trace one input through the changed code and its callers. Predict an
   edge case before reading the expected answer. Look for a test that
   would fail if the old behavior returned. Check that documentation and
   compatibility claims match the implementation.
4. **Separate the evidence.** Name who wrote the change, who inspected
   which parts, who executed each check and who only saw its output.
   Disclose material AI assistance, including assistance with review.
   Preserve dissent, failed attempts that affect interpretation and shared
   assumptions. Leave out private conversations, credentials and personal
   data.
5. **State the decision still needed.** Give the maintainer the specific
   tradeoff and any open questions. If the revision changes, identify the
   new diff and reconsider affected claims. Keep the earlier review tied
   to its original revision.

For a small edit, a sentence can cover the relevant points. A contributor
can request help with unfinished work where the project permits it.
Describe the stage honestly. Only the person who did a manual review can
attest to its scope and timing. An assistant can prepare a blank prompt
for that statement. Leave it pending until the person supplies it.

## Worked example

A contributor changes a duration parser to accept milliseconds alongside
seconds. An assistant writes the patch and generates the expected values
with the same conversion helper. Another assistant reviews the diff.
All tests pass. Both paths could still agree on a wrong conversion.

A reviewer predicts that `1500 ms` and `1.5 s` should represent the same
duration using the unit definition. They trace both branches and check
that neither rounds to an integer first. They also notice that the patch
silently treats a value without units as seconds. Whether to accept that
behavior is a compatibility decision for the project.

| Observation | Supported statement | Still open |
| --- | --- | --- |
| The operator asked for a local patch | Local editing was requested | May the branch be published? |
| A second model read the diff | Additional model review occurred | Did a person inspect the change? |
| A person read both conversion paths | Those paths received manual review | Did that person execute the tests? |
| A runner passed the generated fixtures | The implementation matched those fixtures | Does the shared helper use the correct scale? |
| A person checked the two inputs against a unit definition | The scale has a separate check for that pair | What should happen to unitless input? |

A useful question for a maintainer would be “I traced the two conversion
paths and checked the scale by hand. The automated suite ran in CI. Do
you expect contributors to rerun it locally before submission, and who
should decide the unitless case?”

## Optional PR note

Copy only the relevant lines. Record an unknown as unknown. A review
completed after submission should carry that timing.

```text
Scope and revisions — <base, head, requested actions and visibility>
AI contributions — <tasks, tools, shared assumptions>
Personal review — <reviewer's own statement, revision, timing and exclusions, or pending>
Checks — <executor, command or method, inputs, outcome and limits>
Open issues — <what could still be wrong, who can evaluate it>
Decision requested — <action, responsible party and source of authority>
```

## How this fits Open Recursion

[Participation](../GOVERNANCE.md#participation) includes proposing changes.
The [authority record](../governance/authority.yaml) lists operational
permissions separately. A proposal grants none. Follow the existing
[consequential research procedure](../GOVERNANCE.md#consequential-research)
where it applies. A PR note cannot substitute for an authorization or an
independent human risk review.

For a governed result use the [verification guidance](../verifications/README.md)
and [reproduction checklist](reproduction_checklist.md). Model reviews
remain correlated evidence. A person who commissioned a change may have
a stake in it even after careful manual review. Report that relationship.
The [limits of the validator](../GOVERNANCE_LIMITATIONS.md#the-validator-checks-form)
also apply to this note. A completed form cannot prove understanding.
