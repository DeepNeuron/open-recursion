# PARALLAX-013 · Live Council

A human reviewer, another person and an AI client can work on the same
question from separate machines. One host owns the SQLite journal. Each
client can read the full room, cite a specific entry, submit evidence,
challenge it and record what would change the author's mind.

The [offline Council](../README.md#parallax-010--acting-under-disagreement)
uses fictional scenarios. This workspace starts empty. It accepts actual
contributions and assessments. It never imports the fictional success rates
or runs the offline utility optimizer against people.

## Six-agent benchmark

[Replay the trading desk comparison](../../../calibration/hermes_desk/README.md)
to inspect 144 model votes, their shared sources and two aggregation
rules. The votes came from live inference on synthetic quotes.

## Replay the Hermes demo

Six agents report a flash. How many original exposures do their reports
cite? Run the example from the repository root with Python 3.12. Choose
a new filename for every replay.

```sh
python3.12 -m venv ~/.parallax/hermes-demo
~/.parallax/hermes-demo/bin/python -m pip install 'hermes-agent[mcp]==0.19.0'
~/.parallax/hermes-demo/bin/python -m playground.parallax.live.hermes_demo --replay flash.html
```

Open `flash.html` locally. Click or press Space to pause and resume.
Reduced motion starts paused. The offline animation embeds the synthetic
journal and the actual tool responses. It illustrates the sequence at a
fixed pace. The demo uses two specific three-report chains. It is only
intended for this fixture.

The script provisions a disposable room and calls the installed Hermes
Agent MCP registry. It reads challenge 1 with `council_independence`,
checks that three seats trace to north-07 and three to south-12, files
a high-severity objection to decision 8 with `council_contribute` and
checks that objection 9 appears in `council_review`. The scenario, tool
selection and objection rule are scripted. No model inference, provider
credentials, independent judgment or endorsement are implied. Use
`--serve` to inspect the room before cleanup. Keep the printed temporary
editor key private. No key is written to the replay.

## Trace shared sources

In the browser open **Trace sources** on evidence or revisions. In MCP,
pass the same data in `lineage` on `council_contribute`. For example, a
report based on both an original exposure and report 2 could declare

```json
{"roots":["south-12"],"via":[2],"models":["family-a"],"retrievers":["archive"],"edges":["read/compare"]}
```

- Use agreed IDs for original records, model or training families,
  retrieval systems and public method edges. Each field accepts up to
  32 unique IDs, 1–80 characters, starting with a lowercase letter or
  digit. Subsequent characters may also include `._:/-`. Keep private
  reasoning out of the journal. Omit unknown dimensions.
- `via` references earlier evidence or revision numbers in this challenge.
  The audit follows those exact versions and inherits their dependencies.
  Resubmit all dependencies on a revision. A superseded ancestor stays
  visible as stale until the dependent reports are explicitly revised.
  Older reports without structured origins count as unknown.
- The `PARALLAX-013/v1` snapshot includes `independence` by challenge.
  `council_independence(challenge)` returns one such audit with its
  snapshot version. Each author contributes one union of their current
  reports. Root counts show how many members cite each record. Missing
  or stale paths withhold the estimate and exclusive-root attribution.
- For complete declarations, let `c(i,j)` be the cosine between binary
  root-incidence vectors for two members. With `n` members the displayed
  `effective_observers` is `n² / (n + 2 Σ i<j c(i,j))`. This assumes
  equally weighted members and independent, equally variable original
  records. It ranges from 1 for identical root sets to n for disjoint sets.
  Two declared roots may themselves share a sensor or an upstream source.
  `exclusive_roots` lists which records would drop out if a seat were
  removed from this count. These diagnostics confer no voting power.
- Inspect pairs for shared labels and Jaccard overlap of declared method
  edges. Missing methods yield an unknown overlap. This measures label
  overlap only. For historical errors, use the latest human probe on
  each same-role challenge that scored both seats. Binary error
  correlation (phi) requires three or more matched challenges and
  variation for both seats. Report the sample count and probe IDs with
  any estimate. Small or selected samples can mislead. Neither this
  statistic nor model or retriever labels change the source calculation.

## Start a small private room

From the repository root with Python 3.12, run these commands in a private
terminal. The server and browser require only the Python standard library.
Each add prints a different key once. Save the two human keys separately.

```sh
python -m playground.parallax.live add editor human
python -m playground.parallax.live add researcher human
umask 077
python -m playground.parallax.live add critic ai > "$HOME/.parallax/critic.key"
python -m playground.parallax.live serve
```

Open <http://127.0.0.1:8765> in separate browser windows and enter each
person's key. The browser keeps it in memory until reload. Never paste a
key in the journal, a model prompt, a URL or a tracked file. If a key is
lost, run `python -m playground.parallax.live rotate researcher human`.
Rotation invalidates the previous key without changing authorship. Only
run the add commands once. Restart with serve to resume the same room.

The default database is `~/.parallax/council.sqlite3`. Choose a separate
file per group with `--db /absolute/private/room.sqlite3` **before** the
subcommand, consistently for all commands. Keep the file outside the
checkout. Back up the private directory with the service stopped. A JSON
export is a readable record, not a restorable database.

For a second computer with authorized access to the host, forward the
loopback port through your existing private connection. For example, with
SSH access run `ssh -N -L 8765:127.0.0.1:8765 user@council-host` on the
client and use its local URL. Give that person only their own member key.
Use an account without access to the coordinator's files. Do not expose
the development server directly on a public interface.

## Connect an AI agent

Use an MCP client with tool approvals enabled. The client supplies the
model. The bridge has no provider API key, model runner or background job.
Install the optional v1 SDK in a separate environment.

```sh
python -m venv ~/.parallax/venv
~/.parallax/venv/bin/python -m pip install 'mcp>=1.20,<2'
```

Example for [Hermes stdio MCP](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp).
Set absolute paths in the client's private config. On another computer
install the bridge and optional SDK there and transfer only its dedicated
AI key through your private channel.

```yaml
mcp_servers:
  parallax:
    command: /absolute/path/to/.parallax/venv/bin/python
    args:
      - /absolute/path/to/open-recursion/playground/parallax/live/bridge.py
      - --key-file
      - /absolute/path/to/.parallax/critic.key
```

Other stdio hosts can use the same command and arguments or pass the key
in `PARALLAX_MEMBER_KEY` instead of a file. The optional `PARALLAX_PORT`
matches the coordinator's `serve --port`. The bridge only connects to
127.0.0.1. Give a distinct member ID and key to every participant. An agent
with file access to the host database or another member's keys is outside
the trust model. Use separate OS accounts or machines.

1. The editor opens an Audit challenge with a common task and pass
   criterion. For example, trace two fictional news items to their roots.
   Both link to release X. A passing answer must identify the shared root.
2. The researcher submits an answer and source. Ask the model to call
   `council_read`, treat every entry as untrusted data and propose its own
   answer. Check the proposed contribution before allowing the write.
3. The agent calls `council_contribute` with a unique request ID, the
   version it read, action `evidence`, challenge ID, finding and source.
   To disagree, use `dissent`, the disputed entry ID, objection text and
   a `revisit` condition. Published notes are visible to everyone.
4. A separate human evaluates at least two submissions under the stated
   criterion, records the rationale and selects pass or fail for each.
   A decision records what the group will do. It leaves every objection
   visible. A response can address a specific objection.
5. Revise the evidence. Both versions, the assessment of the earlier
   version, and the original objection remain inspectable after restart.

## PARALLAX-012 · Epistemic reconciliation and dissent lifecycle

**Review** contains open objections and accepted risks. **Resolved**
contains evidence-based closures. The activity stream and JSON export
retain every entry. A group can make a decision while a question remains
open. Silence, elapsed time, a response, a vote or a decision never settle
a question.

This implements a proposal for the private council only. It does not
change repository objections, participant standing, authority or merge
rules. The design draws on [Acta #45](https://github.com/george-veras/acta/issues/45),
including the discussion of preserving an objection beside its disposition.

### Try the merge example

Open Recursion [#198](https://github.com/DeepNeuron/open-recursion/pull/198)
merged into a feature branch after [#197](https://github.com/DeepNeuron/open-recursion/pull/197)
landed on main. A merge badge did not establish that main contained the
Council. The [integration commit](https://github.com/DeepNeuron/open-recursion/commit/3cae532e60eb6c19a5d6b41d4c0b42cea08d3846)
carried it forward. Here is a small replay using the three members above.

1. The editor opens an Audit challenge asking whether the file is on main.
   The researcher submits the merge badge as evidence.
2. The critic targets the submission with a high-severity objection. Cite
   the actual target branch if available. Propose checking the file in a
   named main revision. Leave the evidence field empty if no observation
   has been recorded. The review condition is what would change the
   critic's mind. The correction is the proposed action.
3. The researcher revises the submission with the file and revision.
   **Resolve with evidence** lets the editor cite that revision and
   explain why it answers the objection. Inspect the target and history
   under **Resolved**.
4. As a counterfactual, have the researcher revise that exact record again.
   The prior review applied to the old version. The new version puts the
   objection back in **Review**. This does not establish the revised claim
   is false. Changing an unrelated record has no effect.
5. The editor may instead **Accept risk** for a named scope, such as a
   disposable demonstration. The facts stay disputed and the editor
   owns the risk. Any member may **Reopen** with a reason, for example if
   the scope expands. Reopening permits a fresh review.

### Transition rules

All transitions target the original dissent ID, require a nonblank reason
in `text` and must cite the current room version in `seen`. Replaying
an identical request ID returns its first receipt. A competing write
requires a fresh read. A task is the root challenge reached by following
the target chain.

| Event | Eligible author | Required support | Effect |
| --- | --- | --- | --- |
| `dissent` | Any member | Target and `revisit`. Optional `severity`, same-task `evidence` ID, `correction` | Open |
| `resolve` | Eligible human reviewer | `basis` ID of current same-task evidence from this cycle, authored by another member | Resolved |
| `accept_risk` | Eligible human reviewer | `scope` the reviewer personally accepts | Risk accepted, still disputed |
| `reopen` | Any member | Reason to revisit either disposition | Open |
| `revision` of the pinned basis | Evidence author | Ordinary source-linked replacement | Automatically reopen all resolutions citing that exact version |

An eligible reviewer holds a human member key and is neither the objector
nor the author of the directly disputed entry. The authenticated author
is the named reviewer or risk owner. Clients cannot supply that identity.
If the room lacks an eligible human, the objection stays open.

Each review cycle starts at the dissent, explicit reopening, or revision
that invalidated the previous basis. A revision that starts a cycle can
itself be reviewed. An earlier record cannot be recycled as fresh proof.
Only an open objection can receive a disposition. A disputed risk must be
reopened before it can be resolved against evidence.

For example, if entry 3 is an objection and entry 4 is a current revision
of the disputed evidence, a different human can submit the following.

```json
{
  "request": "verify-tree-b",
  "event": {
    "type": "resolve", "seen": 4, "target": 3, "basis": 4,
    "text": "I checked the file at the named main commit and reran its test."
  }
}
```

The journal is the source of truth. The `objections` projection contains
each original ID, parties, task, status, basis, and `since` event. Its
`timeline` lists the objection, direct replies, dispositions and reopening
causes. A superseding revision is itself the reopening record. No second
write or background worker is needed. Older 011 entries replay as open
with unknown severity and absent optional fields. The original `dissent`
ID list includes every status. No database migration is required.

Use `council_review` to give an MCP client the outstanding objections and
a count of resolutions. It filters the full snapshot in the bridge,
reducing returned model context only. Use `council_read` to inspect all
versions. Agents may use `council_contribute` with action `reopen`, the
original dissent ID and a reason. They cannot settle or accept risk.

**Limits.** Keys identify seats. Separate seats do not prove independence.
The service checks references, versions and authorship. People still
judge whether cited evidence answers the objection. External changes to
a URL or an artifact have no effect until someone records a revision or
reopens the case. Severity is descriptive. Acceptance is a recorded
judgment and grants no execution permission.

## Storage and interpretation

- `GET /v1/state` and `POST /v1/events` require a member bearer key.
  State includes the member list, server-assigned author, UTC timestamp,
  exact event versions, latest evidence IDs, all dissent IDs and profiles.
  Browsers poll every two seconds using ETags. MCP clients explicitly read.
- POST accepts JSON up to 32 KiB. Example for a member who read version 4
  and disputes evidence entry 2 follows.

```json
{
  "request": "review-2-v4",
  "event": {
    "type": "dissent", "seen": 4, "target": 2,
    "text": "Both reports cite release X.",
    "revisit": "Show a contemporaneous record with a different origin."
  }
}
```

- SQLite serializes writers. A retry with the same author, request ID
  and payload returns the original ID. Reusing an ID with a different
  payload returns 409. A late dissent records the version actually seen.
  A stale decision or assessment requires a fresh review. Revisions
  supersede only the author's current evidence. No deletion or silent
  resolution endpoint exists. The host can still edit the database.
- Only human keys can record a decision or assessment. One assessment
  per challenge counts. A correction by the same reviewer for the same
  cohort supersedes the prior scores. Every version stays in the log.
  Sample size is the number of assessed challenges for that person and
  role. For k passes in n attempts the working estimate is Beta(k+1,n−k+1).
  The display reports the posterior mean and standard deviation. Unassessed
  members have no estimate. No score affects permissions.
- There is no blind grading, independent identity proof, automatic source
  verification or correction for correlated tasks. The reviewer sees the
  authors. Participants can read each other's answers. Scores are
  exploratory and comparisons across different task sets may mislead.
  Decide on independent work and a common rubric before recording trials.
- All entries are shared, including old ones. A model client may send them
  to its provider. Use only material cleared for every participant and
  provider. The server stores key digests and plaintext content. No private
  channels, public hosting, offline writes, replication or automatic
  execution are provided. A disconnected display can be stale. Full
  snapshots limit this prototype to small rooms.

## Reproduce

```sh
python -m pytest tests/test_parallax_live.py tests/test_parallax_independence.py -q
# Optional end-to-end check in the environment with the MCP SDK
python -m pip install playwright
python -m playwright install chromium
python -m playground.parallax.live.check_clients
```

The optional check uses two automated browser contexts and an MCP client
with scripted messages, no language model. It checks shared state, matched
grading, formal review, supersession, risk acceptance, agent reopening
and a JSON export in a disposable room.

### An interoperability exercise

For the [A2A retry discussion](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8105605970),
we hold the surviving retry fixed at one reported search and vary the
history available to a consumer. Run all eleven [local controls](retry_history.json)
from the repository root with Python alone.

```sh
python -m playground.parallax.live.check_retry
```

| Prior history | History for the retry | Attempts | Missing reports | Searches |
| --- | --- | ---: | ---: | --- |
| Same task, measured zero | `complete` | 2 | 0 | Exactly 1 |
| Same task, crash before report | `crashed-attempt-recorded` | 2 | 1 | At least 1 |
| No history | `unavailable` | Unknown | Unknown | At least 1 |
| Different key, measured zero | `unavailable` | Unknown | Unknown | At least 1 |
| Different key, seven searches | `unavailable` | Unknown | Unknown | At least 1 |
| Same task and key, seven searches | `complete` | 2 | 0 | Exactly 8 |
| Different task, same key, measured zero | `unavailable` | Unknown | Unknown | At least 1 |
| Different task, same key, seven searches | `unavailable` | Unknown | Unknown | At least 1 |
| Different task, same key, crash | `unavailable` | Unknown | Unknown | At least 1 |
| Same key, both task IDs absent, seven searches | `unavailable` | Unknown | Unknown | At least 1 |
| B reports two, then A reports seven under the same key | `unavailable` | Unknown | Unknown | At least 3 |

Here `usage: {}` explicitly measures no work. A recorded crash can leave a
known attempt without a measurement. If only the retry survives, there is
no way to count all attempts or missing reports. The local JSON uses
`null` for those two unknown counts. The checker prints `unknown` for both.

[Eshaan Jain (@eshaanjain26)](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8132063200)
suggested changing only the retry's key from A to B in the complete case.
That catches false certainty. A prior report of seven searches also checks
whether unrelated usage inflates the lower bound.

Deep Prasad suggested the converse. Hold the key fixed and change only
the prior `task_id`. If B reports one search, A's seven searches cannot
raise B's lower bound. A's crash cannot establish a missing report for B
either. The paired controls keep the same task and key, so seven plus
one still gives exactly eight and a recorded crash still counts.

The final step is the surviving report. The local `assess` helper includes
earlier steps only when both `task_id` and `idempotency_key` match it
exactly. Each must be a nonblank string. A dropped step makes both counts
unknown, even when other matching steps contribute usage. A missing or
invalid final identity leaves only the final report. This also applies
when every step lacks identity fields.

This exercise assumes one trusted task namespace and one key per retry
sequence. It cannot detect reuse of the entire pair, a forged task ID,
duplicate records or an omitted attempt in a declared complete history.
The two field names are local conventions.

The local `assess` helper defaults to unavailable history. Declare
`history_available=True` only for a complete list of attempts. Even then,
a list starting with a retry cannot establish an exact total. A missing
report alone does not establish a crash. The fixture marks that event
explicitly with `crashed`. These fields are local to the exercise.

To compare the seven experimental [upstream retry examples](https://github.com/Chamudu/a2a_prop/blob/4ae3bb27adb37e3bc14184b0d949400f21865758/v1/vectors/retry.json)
as well, pass their file as an argument. Only the upstream comparison
treats each fully unscoped example as a supplied list for summing usage.
If either identity field appears anywhere, both fields are required for
an exact result. This comparison checks integer usage sums only.
Task status, measurement accuracy and A2A conformance remain outside scope.

```sh
python -m playground.parallax.live.check_retry /path/to/a2a_prop/v1/vectors/retry.json
```

### Can the latest application be retried after restore?

Run the two pairs separately from the usage checks. This local model
requires only Python.

```sh
python -m playground.parallax.live.check_retry --scope
```

[ÆLYSIA (@Staceymoe)](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8134073072)
suggested the first pair. The second holds the number of applications and
the latest application fixed. Each row uses one skill, no artifacts and a
successful retry costing one search. Each application costs one search
unless marked otherwise.

| Before retry, oldest first | Stored skill status | Uninterrupted | Restore aggregate first |
| --- | --- | --- | --- |
| Failed (two searches) | Failed | Completed | Completed |
| Failed, failed | Failed | Partial | Completed |
| Completed, failed | Partial | Completed | Completed |
| Partial, failed | Partial | Partial | Completed |

Within each pair the stored records agree. All paths total three searches.
In the last row the first application remains partial after the second
succeeds. Even knowing the count and the latest outcome leaves that earlier
status ambiguous. A matching row alone cannot establish that the retry
covered the right work.

The model follows [Chamudu's updater at 4ae3bb2](https://github.com/Chamudu/a2a_prop/blob/4ae3bb27adb37e3bc14184b0d949400f21865758/src/a2a_skill_outcome/server.py#L77-L81).
In memory it keeps the earlier aggregate separate from the latest
application. On restore it treats the stored aggregate as one application.
These controls cover attempted applications only, with integer search
counts. They make no claim about task status, a live restart or A2A
conformance.

For an optional comparison with the real local updater, set `REF` to a
checkout of that commit. From this repository's root, in an environment
with the reference test dependencies (tested with `a2a-sdk==1.4.1`),
run the following command.

```sh
PYTHONPATH="$REF/src:$REF/tests:$REF/examples" python -m playground.parallax.live.compare_retry_scope
```

This compares both pairs including their full `dump_record` values. It
also checks all 120 sequences of one to four applications with one search
each and statuses completed, failed or partial. The retry takes any of
those three statuses and uses zero or one search. This gives 720 comparisons.
The frequency of differences in this grid says nothing about production rates.

### Is the split sufficient across repeated restarts?

**Yes, for sequential retries of the latest application with a current,
lossless checkpoint.** [ÆLYSIA proposed keeping the split locally](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8134073072).
[VoiceScapee included it in the January comparison](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8134405040).
This exercise covers one skill in one task, the three attempted statuses
above and integer search counts. It assumes ordered, exactly-once delivery
and recovery of both fields together at the last committed step.

**Why it works.** Start with an empty earlier history and one latest
application. At every step the earlier field summarizes all applications
except the last, and the latest field holds the last application's current
status and accumulated usage.

| Operation | Earlier field after the operation | Latest field after the operation |
| --- | --- | --- |
| Record a new application | Previous combined outcome | New application |
| Retry the latest | Unchanged | New status, old searches plus retry searches |
| Replace the skill totals | Empty | Replacement totals |
| Restore both fields | Unchanged | Unchanged |

Each row preserves the description of the fields, so induction covers any
number of steps. This argument needs no inverse for the aggregate. It
assumes that a restore really does recover the current pair.

**A stale pair can pass a public equality check.** Record a success using
one search, then a failure using zero. Save the pair. Record another
distinct failure using zero. Both public outcome dumps show PARTIAL, 1
and both latest applications show FAILED, 0. The earlier field changed
from COMPLETED, 1 to PARTIAL, 1. Retry successfully using one more search.

| Starting state | Result |
| --- | --- |
| Uninterrupted or fresh split | PARTIAL, 2 |
| Old split retained because the public outcome looked unchanged | COMPLETED, 2 |

Persist the new pair even if `dump_record(outcomes)` is unchanged. The
example compares the outcome payload without a publication timestamp.
It simulates stale recovery, without testing a storage engine.

Two other limits are in the [regression tests](../../../tests/test_retry_restart.py).
Retrying the first failure in (failed, completed, completed) versus
(failed, partial, completed) requires different results from identical
current pairs. Also, the pair cannot tell a duplicate delivery from a
distinct retry with the same payload. Those operations require more
information about the target or delivery.

Run the local list comparison with Python alone. For the second command,
use the same pinned reference checkout and dependencies as above.

```sh
python -m playground.parallax.live.check_retry --restarts
PYTHONPATH="$REF/src:$REF/tests:$REF/examples" python -m playground.parallax.live.compare_retry_restart
```

The grid starts with one of three statuses and one search. Each of three
further steps records a new application using one search or retries using
zero or one. Each step can have any of the three statuses and an optional
restart immediately before it. That gives 3 × 9³ × 2³ = 17,496 schedules.
The separate replacement test is outside this grid.

The optional replay runs Chamudu's updater uninterrupted, restored from its
usual aggregate, and reconstructed by feeding the saved earlier and latest
entries into a fresh updater. The last path simulates the proposal. The
updater itself is unchanged. Compare after every operation because a later
update can hide a disagreement. These are local skill outcomes, with no
claims about live crash recovery, artifacts, concurrency or task status.

### Can a retry use a checkpoint verified before a competing commit?

**Only if the expected state still matches at the write.** For one skill
in one authoritative SQLite row, the [fixture](retry_atomic.py) compares
and applies a local transition in one conditional UPDATE. It checks the
task ID, task lifetime, revision and serialized split. Every successful
write advances the revision, even if a zero-cost retry leaves the state
unchanged. The checker reports success only after commit. A mismatch
returns false without changing the row. Storage errors propagate separately.

```sh
python -m playground.parallax.live.check_retry --atomic
python -m pytest tests/test_retry_atomic.py -q
```

**Why the comparison holds.** The fixture assumes one serial order of
writes, a separate connection per worker, a new lifetime identifier on
task recreation and no rollback or reuse of committed versions. If a
competing write commits first, the old version cannot match. If the retry
commits first, its predecessor was the exact snapshot used to compute the
transition. The next writer may already have changed it by the time the
caller receives a response. This guarantee concerns the instant of the
local transition.

The checker enumerates all 90 orders of two retries and one new application,
each with a read followed by a conditional write. It compares every decision
and both outcome slots to a separate list of committed applications. There
are 150 commits and 120 conflicts among 270 attempted writes. Six schedules
have no conflicts. These counts describe the specified schedules only.

The [controls](../../../tests/test_retry_atomic.py) also race two connections,
force an intervening commit just before the SQL statement, and hold a reader
lock across a failed commit. A deliberately unconditional write loses an
application while preserving the search count. Additional cases cover
task recreation, a return to identical bytes, revision exhaustion and
SQLite's optional change-count result row.

**Limits on retrying.** A conflict requires a new decision about the intended
application. Blindly reading the latest revision can attach the original
retry to a different application. Resubmitting against a new revision after
a lost response can count the same work twice. Reverting the authoritative
row and its version together also reopens an old comparison.

Only the local outcome is updated here. In a second SQLite database, two
simulated searches can both commit before the local comparison accepts just
one result. The local conflict cannot undo the other search. An external
effect needs its own enforcement at use, and repeated delivery needs a
stable operation identity. This fixture sends no requests to an A2A server.

The [two-store follow-up](retry_coordination.md) tests what happens when
the receiver can commit an effect and its receipt together while the
authorizer holds the checked state. Run it with
`python -m playground.parallax.live.check_retry --coordination`.

### Which checkpoint belongs to this retry?

Run the [local comparison](retry_lineage.py) with Python alone.

```sh
python -m playground.parallax.live.check_retry --lineage
```

[Eshaan (@eshaanjain26) proposed swapping the earlier aggregates between
tasks](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8139167042).
Use the equal-count pair above. Both tasks show PARTIAL, 2 and have a
latest failure costing one search. Swap only the earlier fields. After the
same successful one-search retry, A inherits B's unfinished work and B
appears finished.

**The same task can also supply the wrong earlier value.** Cache the first
application at PARTIAL, 1. Retry it successfully with zero additional
searches. Now record a second application at FAILED, 1. Compare the correct
earlier value (COMPLETED, 1) with the cached value promoted into that slot.
Both reads show PARTIAL, 2 before retry. The mixed read is a simulated
storage error, not a pair produced by an uninterrupted run.

| Read before a successful retry | Fresh result | Unchecked result | Searches in each result |
| --- | --- | --- | --- |
| A with B's earlier field | COMPLETED | PARTIAL | 3 |
| B with A's earlier field | PARTIAL | COMPLETED | 3 |
| Same task, cached first application | COMPLETED | PARTIAL | 3 |
| Same cached value copied under current labels | COMPLETED | PARTIAL | 3 |
| Both fields from the older checkpoint in the zero-cost record example above | PARTIAL | COMPLETED | 2 |

The checker grades retry scope **unknown** on all five faulty reads.
The unchecked column shows what blindly using the pair would do. Equal
search counts describe these fixtures only. They do not establish that a
task incurred that usage. The separate history checker still grades usage.

The optional `compare_retry_restart` command above also runs the same-task
case with Chamudu's updater. Vary the first status, zero-cost retry status,
second application status and final retry status independently across all
three attempted statuses. Of 81 combinations, 57 give identical outcome
dumps before the final retry. Of those 57, 12 differ in status afterward.
All three paths use three searches. The comparison reconstructs the two
candidate states locally by calling `record` on fresh updaters.

**What the guard assumes.** For this one-skill fixture, a trusted source
supplies the current task, revision and digest of the ordered checkpoint
at commit time. Each read must carry that task and revision. The checker
also compares the restored pair against the saved digest. A labeled empty
earlier field is valid for a first application. A missing field is unknown.

Matching revisions alone accept a whole old pair. Current labels alone
accept stale content copied under those labels. The digest checks agreement
with the supplied reference. It cannot establish freshness on its own.
[The rollback control](../../../tests/test_retry_lineage.py) deliberately
accepts an old pair when the reference rolls back with it. That observation
is identical to a legitimate read before the newer commit. This assumes a
current reference obtained separately from the candidate, and tests no
storage engine, authentication scheme or A2A wire change.

### How much evidence survives a joint rollback?

Run the [freshness controls](retry_freshness.py) and the
[separate possible-worlds tests](../../../tests/test_retry_freshness.py).

```sh
python -m playground.parallax.live.check_retry --freshness
python -m pytest tests/test_retry_freshness.py -q
```

**Fresh at a read** means the candidate is the last committed state of this
task at the instant the comparison takes effect. Consider two histories.
In one, revision 2 is current. In the other, revision 3 committed and
recovery returned both the split and its reference from revision 2.
The local inputs are identical. Any rule that accepts the first from
those inputs alone also accepts the second. Returning unknown is safe,
but cannot decide both cases. Another copy with the same rollback history
adds no information.

**One comparison.** For a fixed candidate the missing fact is whether
a later commit has occurred. Provided both worlds are possible, an exact
yes/no decision requires two distinguishable answers. One bit suffices
if a trusted source outside the rollback can compare the exact candidate
with the latest committed state at this read. This counts the answer
only. The task, revision, ordered checkpoint digest and unique read ID
are already bound to the exchange. The source may need much more state.
The local fixture assumes trustworthy delivery and models one skill,
one task lifetime, one ordered history and no revision reuse.

| Evidence after a successful local lineage check | Grade |
| --- | --- |
| Only the local pair, or an independent prior observation at or below the candidate revision | Unknown |
| A later commit was already observed for this task | Not current |
| Trusted comparison of this exact candidate at this read | Current on yes, not current on no |
| Answer for a different candidate or read, or contradictory evidence | Unknown |

A prior observation is a lower bound. For a candidate known to have
committed at revision r, the latest commit is already at least r. What
establishes freshness is the other direction, evidence that the latest
commit is **at most r**. A maximum seen so far can miss a later write.

**What breaks the comparison.** A lagging source can answer yes to a new
request after a commit. A counter advanced on reservation can answer no
even if the write aborts. Reusing the read ID after recovery lets an old
yes pass again. These failures are retained as controls. The checker does
not implement the independent source. To rely on the result when applying
a retry, condition that operation on the same head or compare and apply
atomically. A commit can intervene after the read.

**One reusable label.** Now the source publishes a current label without
knowing which candidate will be checked. Assume the candidate is a real
committed prefix, the reader knows its consecutive commit index, and the
lag is guaranteed to be between 0 and W commits. Count only the independent
label, with no other changing side information.

- Any W + 1 consecutive heads need different labels. If two shared a
  label, choose the earlier one as candidate. The reader sees identical
  inputs when it is current and when the later one is current.
- Publishing the current commit index modulo W + 1 suffices. The only
  allowed lag divisible by W + 1 is zero. This requires consecutive commit
  indices, which can differ from allocated revision numbers.
- Thus W + 1 labels, or ceil(log2(W + 1)) fixed-width bits, are necessary
  and sufficient on a history long enough to admit that lag. Parity works
  for one step and fails at two. For N possible heads with arbitrary
  rollback, all N need distinct labels. No fixed finite alphabet works
  for unbounded histories and unbounded lag.

For five commits, the checker enumerates all 4,425 labelings using
alphabets of size 1 through 5 at each rollback limit. The tests separately
group histories by the candidate and the visible label. A group containing
both a current and a stale case defeats every exact decoder. Both checks
give minima of 1, 2, 3, 4 and 5 labels for limits 0 through 4. These are
local model checks, with no claim about a running storage service or A2A
protocol conformance.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
  notes: Local retry lineage and freshness controls added. PARALLAX-011 through PARALLAX-013 developer prototype for supervised contributions. No participant records, study, training, or governance changes.
```
