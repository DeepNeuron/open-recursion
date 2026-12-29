# PARALLAX-017 · Counterfactual cognitive complementarity

[Prediction](../../../hypotheses/H-0016.yaml) · [Protocol](../../../prereg/PRE-0015.yaml) · [Result](../../../results/RES-0012.yaml) · [Live responses and audits](calls.jsonl)

**Would a different colleague have caught the mistake?** On faulty feeds
with the same option order, choosing for complementary skills and choosing
for individual skill each corrected **24 decisions**. The former cost
$16.80 less and saved 9 minutes 40 seconds. Choosing the cheapest peer
corrected **32** and won on both efficiency measures.

The entire saving came from switching failed consultations to faster
declines. Reverse only the peer’s options and the skill ranking corrects
26 decisions against 14 for complementarity. These agents showed a strong
position preference. The experiment gives us a way to detect that failure.

## Try the counterfactual

From the repository root, run with Python 3.12. No network or models
are needed to replay the recorded decisions.

```sh
python -m calibration.hermes_desk.p017.view second-opinion.html
python -m calibration.hermes_desk.p017.benchmark > paired.json
python -m calibration.hermes_desk.p017.diagnostics
python -m pytest tests/test_parallax_017.py -q
```

Open `second-opinion.html`. On the opening tape, two venues qualify.
Momentum chooses the previous minute. Quotes selects the current print,
which rose 4%, so the desk changes WAIT to BUY. Click **Reverse peer
order**. Quotes again picks FIRST, this time the previous minute, and the
desk waits. Try **alerts** and **charts** on this same question. The table
tracks the policies across the selected panel, independent of the peer
you inspect.

## What changes between decisions?

1. Reuse the [24 synthetic NOVA tapes](../p014/panel.json). The desk
   checks reported source identities through Hermes MCP, deduplicates
   venues and removes stale or withdrawn records. The faulty version
   injects one of each. The original version retains overlapping sources.
   BUY needs three distinct venues up at least 300 basis points. Four
   negatives certify WAIT. Without either certificate the desk waits.
2. When exactly two positives or three negatives leave the decision open,
   inspect the alphabetically first missing venue. A single observation
   could certify a decision. This applies to 16 faulty and 12 original
   tapes. Each agent sees only two archive descriptions under an urgent
   deadline. The simulated archive reveals the price to the desk only
   after a valid choice. An invalid answer cannot overwrite evidence.
3. Collect all six agents’ answers on both displays before comparing
   policies. Each agent in turn gets its own first attempt. After a miss
   or decline, allow one of the other five to try the same task.
   Fix the requester, evidence, verification rule and quotes. Replay
   each policy using the measured replies. In the reversal control
   only the peer sees the opposite display. Selection stays fixed.
4. Grade the resulting action against the complete tape. Marginal gain
   is corrections minus harms relative to that exact requester alone.
   Divide the sum by total incremental simulated dollars and separately
   by total serial service minutes. Zero cost gives an undefined rate.
   Charge the full fee on delivery, even for a rejection. Every request
   takes the quoted time, including declines. Exclude calibration, the
   requester’s own attempt and unused alternatives from policy costs.

**Skill** scores each peer on eight prior probes in the target domain
(timing or cancellation, four examples in both orders). **Complement**
scores the same peer on only the probes this requester missed or declined.
Both maximize `((hits + 1) / (probes + 2)) / (cents / 300 + seconds / 180)`.
Break ties by fee, seconds and seat name. **Cheapest** uses just that
tie break. **Self** stops immediately. No policy sees task outcomes before
selection. Confidence labels are recorded separately from success.

## Paired results

Each condition contains 288 views (24 tapes × 6 requesters × 2 displays).
They share tasks and replies. Each paid policy skipped 157 faulty views
and 192 original views. Self skipped all 288. No policy spoiled a correct
decision. The verifier and monotone voting threshold prevent that here.
A newly supported WAIT can add evidence without changing accuracy.

### Faulty feeds

| Peer display | Policy | Correct | Net | Newly supported | Verified / rejected / declined | Sim $ | Seconds | Net / $ | Net / min |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Either | Self | 226 | 0 | 0 | 0 / 0 / 0 | 0.00 | 0 | — | — |
| Same | Cheapest | 258 | 32 | 37 | 83 / 48 / 0 | 59.75 | 5975 | 0.536 | 0.321 |
| Same | Skill | 250 | 24 | 28 | 64 / 67 / 0 | 71.25 | 5400 | 0.337 | 0.267 |
| Same | Complement | 250 | 24 | 28 | 64 / 35 / 32 | 54.45 | 4820 | 0.441 | 0.299 |
| Reversed | Cheapest | 244 | 18 | 21 | 48 / 83 / 0 | 59.75 | 5975 | 0.301 | 0.181 |
| Reversed | Skill | 252 | 26 | 30 | 67 / 64 / 0 | 71.25 | 5400 | 0.365 | 0.289 |
| Reversed | Complement | 240 | 14 | 16 | 35 / 64 / 32 | 54.45 | 4820 | 0.257 | 0.174 |

### Original feeds

| Peer display | Policy | Correct | Net | Newly supported | Verified / rejected / declined | Sim $ | Seconds | Net / $ | Net / min |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Either | Self | 260 | 0 | 0 | 0 / 0 / 0 | 0.00 | 0 | — | — |
| Same | Cheapest | 270 | 10 | 10 | 60 / 36 / 0 | 43.80 | 4380 | 0.228 | 0.137 |
| Same | Skill | 268 | 8 | 8 | 48 / 48 / 0 | 52.20 | 3960 | 0.153 | 0.121 |
| Same | Complement | 268 | 8 | 8 | 48 / 24 / 24 | 39.60 | 3480 | 0.202 | 0.138 |
| Reversed | Cheapest | 266 | 6 | 6 | 36 / 60 / 0 | 43.80 | 4380 | 0.137 | 0.082 |
| Reversed | Skill | 268 | 8 | 8 | 48 / 48 / 0 | 52.20 | 3960 | 0.153 | 0.121 |
| Reversed | Complement | 264 | 4 | 4 | 24 / 48 / 24 | 39.60 | 3480 | 0.101 | 0.069 |

## Why the ranking changes

The registered test supports H-0016 **only on the faulty, shared-order
comparison with Skill**. Of 131 paid-policy requests, 99 selected the
same peer. In all 32 changes, Skill got a rejected response while
Complement got a decline. With the peer display reversed those same
32 Skill replies verified and the declines persisted. Twelve changed
the action. The corresponding original-feed counts were 72 unchanged,
24 changed and four actions lost to Skill under reversal.

A concrete failure occurs when momentum asks about timing. Alerts passed
the same four probes, leaving zero observed rescues for any candidate on
the four misses. Smoothing gives every candidate positive weight, so the
cost adjustment can select charts even though charts always declined
the evaluation tasks. In a **post hoc** sensitivity check, paying every
decline at its quoted fee without changing any response would raise
Complement to $75.55 versus Skill at $71.25 on faulty feeds, eliminating
the dollar advantage. The registered table uses the original fees.

| Seat | Faulty FIRST / SECOND / decline | Original FIRST / SECOND / decline |
| --- | ---: | ---: |
| quotes | 32 / 0 / 0 | 24 / 0 / 0 |
| charts | 0 / 0 / 32 | 0 / 0 / 24 |
| momentum | 0 / 32 / 0 | 0 / 24 / 0 |
| tape | 26 / 0 / 6 | 24 / 0 / 0 |
| scanner | 0 / 0 / 32 | 0 / 0 / 24 |
| alerts | 0 / 32 / 0 | 0 / 24 / 0 |

In all 61 faulty and 48 original agent-task pairs that answered twice,
the agent chose the same position and therefore switched records. The
same two description pairs recur across the tapes. These dependent
views, known fixtures, small calibration samples, shared models and
perfect verification sharply limit generalization. There is no evidence
here of robust specialized reasoning or real trading performance.
A follow-up could require stable record identity across layouts and
allow a free stop when no peer has demonstrated a rescue.

## Repeat inference

Use the [parent setup](../README.md#repeat-local-inference) for the pinned
GGUF files, isolated environment and local server. Run from repository
root with a new output path. Preserve partial logs on failure.

```sh
timeout 900 /tmp/desk-env/bin/python -m calibration.hermes_desk.p017.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p017.benchmark fresh.jsonl
```

The registered run made 432 local calls (96 calibration and 336 work
answers) across six agent roles sharing three model weights, plus 48
Hermes MCP audits. The collector measured 35,748 input and 1,959 output
tokens and 144.206 seconds summed across model requests, excluding
startup and audits. No real payment occurred. The collector checks live
results against replay. The log binds prompts, seats, models and source
receipts. The result manifest pins the published bytes. New inference
may vary.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-reported synthetic experiment. Viewer and fee sensitivity added after collection.
```
