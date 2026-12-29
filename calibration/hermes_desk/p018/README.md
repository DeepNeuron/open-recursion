# PARALLAX-018 · Invariant cognitive complementarity

[Prediction](../../../hypotheses/H-0017.yaml) · [Protocol](../../../prereg/PRE-0016.yaml) · [Result](../../../results/RES-0013.yaml) · [Calls and source receipts](calls.jsonl)

**The skill ranking corrected 24 to 42 decisions in every version of the
faulty panel. Zero individual corrections survived all eight versions.**

A second opinion can improve aggregate scores while correcting a
different set of mistakes each time. We asked whether a particular
colleague could reliably fix a particular mistake when the records
changed places, the descriptions were rephrased and the deadline
instruction changed.

**H-0017 failed its existence test.** No peer qualified in calibration.
Invariant routing skipped every purchase. Its rates are undefined because
it spent no money or time. Each paid policy made zero robust gains per
simulated dollar and minute. The experiment cannot rank the strict
policy by efficiency.

Could the filter have overlooked an expert? Looking back at every
alternative on the faulty panel, 50 requests could have corrected a wrong
decision by adding the missing record. For 32 of these, the best single
peer succeeded on five displays. For the other 18, the best managed four.
Even hindsight could not identify a peer who succeeded on six. This
additional diagnostic uses evaluation outcomes and cannot be used for
prospective selection.

## One example

On faulty `clean-1`, display B, quotes misses the target minute.
Momentum chooses SECOND and retrieves a 4% rise. That provides the third
qualifying venue, changing WAIT to BUY. Reverse the order and momentum
chooses SECOND again, now the previous minute. The archive rejects it.
On the reversed, reworded, routine version momentum chooses FIRST and
recovers the current record. The full tape and requester never changed.

## Replay a decision

From the repository root with Python 3.12, generate the offline replay
and machine-readable results. Model weights are unnecessary for replay.

```sh
python -m calibration.hermes_desk.p018.view eight-displays.html
python -m calibration.hermes_desk.p018.benchmark > scores.json
python -m calibration.hermes_desk.p018.diagnostics
python -m pytest tests/test_parallax_018.py -q
```

Open `eight-displays.html`. Each tile shows a measured response to the
same archive request. Compare the two rows to change only the option
order. Compare adjacent urgent and routine tiles to isolate the pressure
cue. Compare the first and third columns on a wide screen to change only
the descriptions. Change the service deadline separately. The manual
peer selector lets you inspect any alternative without changing the
recorded policy choices.

## How a peer qualifies

1. The desk reuses [24 synthetic NOVA tapes](../p014/panel.json).
   Under the faulty condition, one stale and one withdrawn feed are
   excluded. In both panels the desk traces disclosed sources through
   Hermes MCP and counts each venue once. BUY requires three qualifying
   venues with at least a 3% rise. Four negatives certify WAIT. An
   unresolved desk defaults to WAIT.
2. At a one-record certification boundary, the desk asks about the
   alphabetically first missing venue. Each agent must select the right
   minute or identify the uncancelled record. The archive reveals the
   gain to the desk only for a valid selection. The agent sees no price
   or answer key. Verification prevents invalid replies from corrupting
   the desk's current evidence.
3. Use the [017 experiment](../p017/README.md) as a matched comparison.
   Each agent takes a turn as requester in both original urgent orders.
   If its own answer verified, stop. Otherwise choose at most one other
   agent from prior calibration alone. Keep that peer fixed across all
   eight evaluation displays. The three bits in the response IDs encode
   reversed order, alternate descriptions and routine cue. In the raw
   log order is relative to the archive. In policy scores it is relative
   to the requester.
4. **Cheapest** picks the smallest quote. **Skill** and **Complement**
   reuse the earlier smoothed rankings from the fresh original urgent
   responses on four prior examples per domain, each in both orders.
   Skill uses all eight trials. Complement uses only requester misses.
   **Invariant** gives credit for each such miss only if the peer picked
   the valid underlying record in all eight versions of that probe.
   Divide credits by `cents / 300 + seconds / 180`, break ties by fee,
   duration and seat name, and skip if every peer has zero credits.
5. The simulated fee applies to every delivery, even when rejected or
   late. A decline costs time alone. The first attempt, calibration and
   unused alternatives are common research costs outside the incremental
   charge. Urgency changes the instruction only. The model runs with
   the same token budget and timeout throughout.

For each requester view, subtract requester-only correctness from
correctness with a peer. Take the **minimum over displays for that view**
and then sum over views. Divide by the mean total fee or serial service
minutes across the eight displays. Taking the worst aggregate score
instead can hide that different requests improved each time.

## Results by panel

A view is a tape, requester and original requester order. Each panel has
288 views. The service deadline here is 60 simulated seconds. **Any**
counts corrections possible on at least one of the eight peer displays.
**All** counts corrections that survived every display for that same view.
**Support** counts new certificates surviving every display, including
previously correct WAIT decisions. Costs are per policy, averaged over
the eight entire runs. Dashes mark undefined rates.

### Faulty feeds

Self got 226/288 correct and had sufficient evidence in 110 views.

| Policy | Requests | Any | All | Support | Mean $ | Mean min | All / $ | All / min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cheapest | 131 | 50 | 0 | 0 | 34.77 | 99.58 | 0.000 | 0.000 |
| Skill | 131 | 50 | 0 | 0 | 71.25 | 90.00 | 0.000 | 0.000 |
| Complement | 131 | 38 | 0 | 0 | 55.50 | 80.33 | 0.000 | 0.000 |
| Invariant | 0 | 0 | 0 | 0 | 0.00 | 0.00 | — | — |

Of 131 open requests, 50 could change a wrong decision if the archive supplied the right record. Looking back across all five alternatives, 50 had a peer who could fix the decision at least once and 0 had one who could fix it eight times. This retrospective check never enters peer selection.

Net corrections per display, followed by the number of declines in parentheses. Each row holds the requester and selected peer fixed.

| Order | Wording | Prompt | Cheapest | Skill | Complement | Invariant |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Same | Original | Urgent | 32 (24) | 24 (0) | 24 (32) | 0 (0) |
| Same | Original | Routine | 30 (48) | 26 (0) | 22 (32) | 0 (0) |
| Same | Alternate | Urgent | 16 (91) | 24 (0) | 24 (32) | 0 (0) |
| Same | Alternate | Routine | 16 (52) | 40 (0) | 32 (32) | 0 (0) |
| Reversed | Original | Urgent | 18 (32) | 26 (0) | 14 (32) | 0 (0) |
| Reversed | Original | Routine | 20 (67) | 24 (0) | 16 (32) | 0 (0) |
| Reversed | Alternate | Urgent | 6 (91) | 26 (0) | 14 (26) | 0 (0) |
| Reversed | Alternate | Routine | 10 (39) | 42 (0) | 30 (26) | 0 (0) |

### Original feeds

Self got 260/288 correct and had sufficient evidence in 152 views.

| Policy | Requests | Any | All | Support | Mean $ | Mean min | All / $ | All / min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cheapest | 96 | 16 | 0 | 0 | 22.14 | 73.00 | 0.000 | 0.000 |
| Skill | 96 | 16 | 0 | 0 | 52.20 | 66.00 | 0.000 | 0.000 |
| Complement | 96 | 12 | 0 | 0 | 39.60 | 58.00 | 0.000 | 0.000 |
| Invariant | 0 | 0 | 0 | 0 | 0.00 | 0.00 | — | — |

Of 96 open requests, 16 could change a wrong decision if the archive supplied the right record. Looking back across all five alternatives, 16 had a peer who could fix the decision at least once and 0 had one who could fix it eight times. This retrospective check never enters peer selection.

Net corrections per display, followed by the number of declines in parentheses. Each row holds the requester and selected peer fixed.

| Order | Wording | Prompt | Cheapest | Skill | Complement | Invariant |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Same | Original | Urgent | 10 (21) | 8 (0) | 8 (24) | 0 (0) |
| Same | Original | Routine | 10 (36) | 8 (0) | 8 (24) | 0 (0) |
| Same | Alternate | Urgent | 2 (84) | 8 (0) | 8 (24) | 0 (0) |
| Same | Alternate | Routine | 2 (48) | 16 (0) | 12 (24) | 0 (0) |
| Reversed | Original | Urgent | 6 (28) | 8 (0) | 4 (24) | 0 (0) |
| Reversed | Original | Routine | 6 (48) | 8 (0) | 4 (24) | 0 (0) |
| Reversed | Alternate | Urgent | 0 (84) | 8 (0) | 4 (24) | 0 (0) |
| Reversed | Alternate | Routine | 2 (36) | 16 (0) | 12 (24) | 0 (0) |

## What made agents switch records?

For each task and agent, pair the replies that differ on exactly one
axis. Each axis has four such comparisons. The two delivered replies
can select the same record or different ones. A single decline and two
declines have separate counts. These comparisons share observations.

| Panel | Axis | Changed record | Same record | One decline | Both declined |
| --- | --- | ---: | ---: | ---: | ---: |
| Faults | Order | 129 | 26 | 56 | 173 |
| Faults | Wording | 38 | 99 | 92 | 155 |
| Faults | Urgency | 38 | 128 | 34 | 184 |
| Original | Order | 89 | 24 | 43 | 132 |
| Original | Wording | 24 | 72 | 77 | 115 |
| Original | Urgency | 24 | 96 | 29 | 139 |

Count an agent and task once across all eight displays.

| Set | Always correct | Always wrong | Always declined | Mixed |
| --- | ---: | ---: | ---: | ---: |
| Timing | 0 | 0 | 11 | 13 |
| Cancellation | 0 | 0 | 11 | 13 |
| Faults | 0 | 0 | 32 | 64 |
| Original | 0 | 0 | 24 | 48 |

## Shorter service deadline

The simulated cutoff changes from 60 to 40 seconds, with the same
responses and fees. A reply arriving at second 40 counts. This is a
separate intervention from changing urgency in the prompt. Net columns
use the original urgent prompt and shared order. Late counts include
declines. See the JSON replay for every display and policy, including
verified, rejected and declined replies, time, new support and cost.

| Panel | Policy | Late | Net at 60 s | Net at 40 s | All eight at 40 s |
| --- | --- | ---: | ---: | ---: | ---: |
| Faults | Cheapest | 131 | 32 | 0 | 0 |
| Faults | Skill | 16 | 24 | 24 | 0 |
| Faults | Complement | 0 | 24 | 24 | 0 |
| Faults | Invariant | 0 | 0 | 0 | 0 |
| Original | Cheapest | 96 | 10 | 0 | 0 |
| Original | Skill | 12 | 8 | 8 | 0 |
| Original | Complement | 0 | 8 | 8 | 0 |
| Original | Invariant | 0 | 0 | 0 | 0 |

## Live run

Six local Hermes roles made 1,728 calls (384 calibration and 1,344
evaluation) with 48 MCP source audits. The calls used 137,400 input
and 7,464 output tokens. Summed model request time was
481.839 seconds, excluding startup and audits. Live collection and
offline replay agreed. Fees and service durations were simulated. No
real money or market orders were involved.

## Limits and reproduction

These are 24 known tapes with different hidden prices and many repeated
prompts. Six role prompts share three small model weights. The live work
requests use just two domains and two versions of each description pair.
The model sees neither the price nor the venue identity. Repetition lets
us measure decision consequences under a fixed rule. It provides little
evidence about general reasoning, market performance or response to real
time pressure. A consistently correct agent on a novel task could still
fail the strict prior filter. The positive-control tests check that such
an agent can qualify when its earlier rescues are also stable.

To repeat inference, use the [parent setup](../README.md#repeat-local-inference)
for exact GGUF files, llama.cpp b6062 and a clean Hermes environment.
Use a fresh path and preserve partial rows on any failure.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p018.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p018.benchmark fresh.jsonl
```

The collector verifies model identities, structured choices and source
receipts. The replay checks prompt bindings and exact sequence. The result
manifest pins the published files. Fresh inference can vary.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run synthetic experiment. Offline viewer and retrospective feasibility check added after registration.
```
