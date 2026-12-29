# Which conflicts disappear before main?

[PRE-8322](../../prereg/PRE-8322.yaml) · [Issue 26](https://github.com/DeepNeuron/open-recursion/issues/26) · [Step 3](https://github.com/DeepNeuron/open-recursion/pull/374)

**Pilot exposure VACUOUS. Research outcome INCONCLUSIVE. Prospective study pending.**

We can observe a failed validation step and check whether the same bytes
appear on main. We can also rerun the frozen rule on identical data with
one comparison disabled. Neither observation tells us whether the author
would have proceeded or a maintainer would have merged that revision.

## What the retained runs show

We [registered](https://github.com/DeepNeuron/open-recursion/commit/9bdb3a66be4e4afd7f2bf9817a6b0ccb6b66da27)
a fixed pilot of PR numbers 348 through 377 before extraction. All 30
were merged. The author had seen some of these revisions in earlier work.
This retrospective sample is unsuitable for estimating rejection rates.

| Quantity | Count |
| --- | ---: |
| Candidate commit IDs on branch segments | 72 |
| Visible PR workflow runs across workflows | 68 |
| Distinct commits with a visible validate run | 34 |
| Latest PR heads covered / earlier commits covered | 30 / 4 |
| Commits with no visible validate run | 38 |
| Visible record steps passed / failed | 34 / 0 |
| Failures in another workflow | 1 |
| Changed result versions by PR, path and Git blob | 38 |
| Repeated path pairs / classification disagreements | 0 / 0 |

The two counts of 38 describe different things. Some commits may never
have been submitted separately. Lookup by SHA cannot recover every lost
or force-pushed head. The connected lookup reports visible job states,
without establishing original attempts or a unique PR association.
We have no failed record steps to audit. A rate of zero would be misleading.

For example, on [6e94c288](https://github.com/DeepNeuron/open-recursion/commit/6e94c288e8a9b34ade66c142d3c088d46862e944)
the [proof workflow failed](https://github.com/DeepNeuron/open-recursion/actions/runs/52434882573)
and [record validation passed](https://github.com/DeepNeuron/open-recursion/actions/runs/52434882390).
Counting every red run as an artifact rejection would misclassify it.

[Input snapshot](pilot_inputs.json) contains only public metadata from PR
lookups, PR-event run lookups by SHA and validation job lookups by run ID.
[Replay](pilot.py) reconstructs the Git sample, checks the lookup sets,
and evaluates changed versions using the pinned schema, validator and
Step 3 SQL pair reference. [Recorded result](pilot_result.json) retains
the path and Git blob for each version. The exposure count is for observed
jobs. The blob inventory also covers commits without a visible run.

## When the rule changes a verdict

Six synthetic comparisons use the validator at 62706b06 on identical
temporary inputs, with only its ARTIFACT rule switched off and on. They
exercise validation without the append-only Git check. No production
workflow was disabled or rerun.

| Digest pair | Other reference error | Rule off | Rule on |
| --- | --- | --- | --- |
| Equal | No | Pass | Pass |
| Different | No | **Pass** | **Fail** |
| Equal | Yes | Fail | Fail |
| Different | Yes | Fail | Fail |
| Malformed | Either | Schema failure | Schema failure |

The different-digest case with a reference error still produces an
ARTIFACT finding. Fixing only the digest would not make this record pass.
The table does not estimate how often this happens.

The [challenge](challenge.py) contrasts two worlds with identical observed
failure and absence. In one, the contributor would have abandoned the
submission anyway. In the other, it would have merged without the rule.
The number of prevented merges differs by one while the evidence agrees.
Even perfect reconstruction of the validator cannot resolve that difference.

## How much missing evidence matters

Among F distinct failed (PR, head) pairs, K reviewed witnesses and U unknowns
give the sharp observed-cohort interval [K/F, (K+U)/F]. Assign every unknown
zero or every unknown one to attain the two endpoints. This is a range of
possible values, not a confidence interval. It says nothing about revisions
outside the visible failed cohort. There is no fraction when F is zero.

The [controls](controls.json) compare this calculation with 8,099 explicit
completions of 285 count configurations. In 256 combinations of eight
attribution conditions, only the intended case earned candidate status.
One was ruled out by visibility and 254 were withheld. These are deliberate
controls authored by the same model, not independent human replication.

## Reproduce the pilot and attacks

Use a full clone with Python 3.12 and tools/requirements.txt. The pilot
reads Git objects, including commits reachable through merged PRs, and
does not execute their code. Run from the repository root.

```sh
python -m pytest -q tests/test_rejected_submissions.py
python -m calibration.rejected_submissions.pilot
python -m calibration.rejected_submissions.challenge
python tools/verify_artifacts.py results/RES-8322.yaml --artifact-root .
```

## Future observation, separate from PRE-8321

The [protocol](protocol.md) fixes the 30-day UTC window from December 30,
2026 through January 28, 2027. Selection uses run creation time and attempt
one. Main visibility uses first-parent committer time. No prospective
data are included here. The read-only collector is manual. Its no-argument
mode reports window status only. No CI job collects future observations.

After close use the study code in a clean full clone with current origin/main,
GitHub CLI read access, and a new private archive path outside the checkout.
Fetch main once before the first collection. Keep the original even if it
records gaps. Do not substitute a later tip. Example invocation after close

```sh
python -m calibration.rejected_submissions.collect --archive ../PRE-8322-first.json
```

The collector divides [workflow run searches](https://docs.github.com/en/rest/actions/workflow-runs)
into daily intervals, splits saturated intervals, checks pagination, and
reads [attempt-specific jobs](https://docs.github.com/en/rest/actions/workflow-jobs).
An unavailable job, ambiguous PR link, missing checkout, inconsistent parent,
expired log or missing Git object limits what can be established.
Only a log digest, identifiers, finding codes, counts and canonical paths
are retained from failed jobs. The parser requires timestamped validation
lines and a unique checkout. The time filter uses second-resolution step
metadata. A human must reconcile these with the original run. Never treat
the log parser alone as proof.

An exact Git object absent locally may be read by immutable ID through
the same repository's Git API. Deleted objects can still be unavailable.
There is no substitution of the latest PR tip. Unavailable runs and drafts
never submitted to CI cannot be reconstructed from a main-only snapshot.
Collector tests use synthetic responses, not a live prospective run.

## Review boundary

The collection always leaves ascertainment unconfirmed. Preserve the raw
archive and keep human decisions in a separate mapping keyed by decimal
run ID. Each review includes the row digest from study.fingerprint,
reviewer, independent_human, evidence reference and positive or negative
label. A negative based on a verified unrelated failure additionally uses
verified_other_cause. The reviewer must check missing records, incomplete
logs, other findings and history continuity. Human attestations are inputs,
not machine-verified identity. Pass reviews to study.summarize only after
checking them. Set complete only after an independent inventory audit.
A positive requires a corroborated candidate. A negative study verdict
requires at least 30 failed heads and complete ascertainment. Keep unknowns
otherwise. Neither outcome promotes a rule or resolves a PR.
