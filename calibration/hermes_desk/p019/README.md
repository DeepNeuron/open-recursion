# PARALLAX-019 · Collective cognitive invariance

[Hypothesis](../../../hypotheses/H-0018.yaml) · [Protocol](../../../prereg/PRE-0017.yaml) · [Result](../../../results/RES-0014.yaml) · [Live calls and audits](calls.jsonl) · [The 1911 thought experiment](HORIZON.md)

**Delegation saved time and money. No agent policy corrected the same
mistake across every presentation.** The preregistered prediction H-0018
failed on faulty feeds.

The strongest explanation is visible before ranking anyone. For every
one of 50 correctable views there was at least one display where **all
five available peers** either declined or chose the wrong record. Even
a selector allowed to inspect every reply after the fact would fail this
test. The 56 uncovered view–display pairs mixed wrong deliveries and
declines. They were not unanimous votes.

In comparison with a fixed ranking based on prior requester misses,
updating after rejections and declines changed 320 of 1,048 consultation
paths. Both approaches made the same decisions. Mean simulated fees
fell from $106.525 to $88.90 and mean serial service time from 162.90 to
138.19 minutes. The comparison isolates the routing update. Standalone
skill ranking is the separately registered primary comparator.

## Why the verifier matters

The archive has exactly two options and one is guaranteed valid.
A program that always submits FIRST, then SECOND if rejected, fixes all
50 correctable faulty views across every presentation. It needs 1.5
checks per request on average. It never reads the descriptions.
The benchmark gives that program no assumed price. A guaranteed
decision here can come entirely from the archive interface.

The separate [executable counterexamples](counterexamples.py) show
where that guarantee breaks.

- Two agents always choose opposite positions. They cover eight of
  eight shared layouts. Independent order changes reduce this to 48 of
  64 pairs. In the other 16, both point at the same wrong record.
- Invert the verifier and exhaustive search reliably accepts the wrong
  record. Remove the true option and a truthful verifier rejects both,
  even if all six agents vote FIRST.
- A model family may lack the very distinction needed to ask a useful
  question. The [1911 example](HORIZON.md) uses the hermeneutic circle
  to examine which measurement a shared picture of conduction can hide.

A stronger next test would require a **single committed answer before
verification**, include tasks with no valid option, and allow an explicit
request for a missing measurement. That separates identifying evidence
from enumerating a short answer list.

## Reproduce the comparison

From the repository root, run with Python 3.12. The recorded responses
work offline, without model weights.

```sh
python -m calibration.hermes_desk.p019.benchmark > council.json
python -m calibration.hermes_desk.p019.diagnostics
python -m calibration.hermes_desk.p019.counterexamples
python -m calibration.hermes_desk.p019.view council.html
python -m pytest tests/test_parallax_019.py -q
```

Open `council.html`. Change the route, then compare the eight displays.
Try independent layouts to inspect one failing sequence, where available.
The second tab is a separate thought experiment about what all members
of a council might miss together.

## What changes between policies?

The [018 collector](../p018/collect.py) runs unchanged on the same
[24 synthetic NOVA tapes](../p014/panel.json). A BUY certificate needs
three distinct venues up at least 3%. Four negatives certify WAIT.
The desk waits if unresolved. The faulty panel excludes one stale and
one withdrawn feed. In both panels the desk checks disclosed source
identities and removes duplicates. At a one-record boundary the desk
requests the first missing venue alphabetically.

An agent sees two archive descriptions and returns FIRST, SECOND or a
decline. Only the archive knows which record is valid. A verified choice
supplies the hidden observation. An agent whose own original urgent
attempt failed can request up to three different peers. Stop on the
first verification. Every attempt costs the quoted time. The desk pays
for each delivery, including rejections. A decline costs time alone.
The simulations exclude initial attempts, calibration and unused calls.

- **Single** uses one peer with the best cost-adjusted prior skill.
- **Cheapest** tries up to three peers in ascending fee order.
- **Skill** uses the top three in a fixed ranking on 32 prior rows per
  domain (four probes by eight presentations).
- **Fixed** ranks peers once on the subset where the requester missed
  or declined in the corresponding original urgent order.
- **Adaptive** starts with Fixed. After a failure, retain calibration
  rows where that peer also failed in the observed way (rejected or
  declined). Recompute the best remaining peer. If no rows survive,
  use the whole domain. No current peer outcomes enter selection before
  the corresponding consultation.
- **Enumerate** submits FIRST and then SECOND if necessary. It sees
  only verification outcomes. Count checks without assigning a price.

All skill-based rankings maximize `((hits + 1) / (rows + 2)) / (cents / 300 + seconds / 180)`.
Ties use fee, duration and seat name. The model roles share three sets
of weights. Role diversity does not imply independent errors.

The shared schedules use the same three bits for every peer. A one means
reversed order relative to the requester, reworded descriptions or a
routine cue instead of urgency, respectively. The independent stress
test exhausts all 8³ ordered triples for Adaptive. If a path stops early,
its unused suffixes have no effect. These are interventions on the
display. They do not make the agents statistically independent.

For each view take the minimum over schedules of correctness after minus
correctness before, then sum over views. Taking the minimum after summing
can credit a policy that fixes a different mistake each time. Selection
and response traces are inspectable in the offline viewer. JSON includes
total delivery, rejection, decline, second and third attempt counts
summed across the specified schedules.

## Full results

Each panel has 288 paired views (24 tapes × six requesters × two original
requester orders). Counts include views requiring no consultation.
**Mean gain** averages net corrections across schedules. **Always** counts
net corrections that survive every schedule in the same view. **Support**
counts new certificates that survive every schedule, including confirmations
of correct WAIT decisions. Service minutes are serial. All costs are simulated.
Rates use robust gain and average total spending or time. A dash denotes an
undefined or unpriced quantity. Independent uses adaptive routing.

### Faulty feeds

Self got 226/288 correct. There were 131 open requests and 157 skips.

| Policy | Mean gain | Always | Support | Mean attempts | Mean $ | Mean min | Always / $ | Always / min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | 29.00 | 0 | 0 | 131.00 | 71.25 | 90.00 | 0.000 | 0.000 |
| Cheapest | 42.00 | 0 | 0 | 238.38 | 84.67 | 180.94 | 0.000 | 0.000 |
| Skill | 43.00 | 0 | 0 | 227.25 | 107.69 | 163.77 | 0.000 | 0.000 |
| Fixed | 41.50 | 0 | 0 | 227.25 | 106.53 | 162.90 | 0.000 | 0.000 |
| Adaptive | 41.50 | 0 | 0 | 203.25 | 88.90 | 138.19 | 0.000 | 0.000 |
| Enumerate | 50.00 | 50 | 58 | 196.50 | — | — | — | — |
| Independent | 36.63 | 0 | 0 | 220.25 | 85.80 | 146.08 | 0.000 | 0.000 |

Updating on peer failures changed 320 of 1048 request–display paths relative to the fixed complement ranking. Adaptive alone corrected 0 and fixed alone corrected 0. These are paired displays, not independent samples.

**Coverage check.** Of 50 correctable views, 0 had at least one valid alternative on every display when considering all five other seats in hindsight. Across those correctable views, 56 view–display pairs had no valid alternative. Of these, 0 had five explicit rejections and 0 had five declines. The remainder mixed declines with rejected choices.

Net corrections for each shared display, by order, description and urgency bits.

| Policy | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | 24 | 26 | 24 | 40 | 26 | 24 | 26 | 42 |
| Cheapest | 50 | 42 | 34 | 50 | 44 | 36 | 32 | 48 |
| Skill | 50 | 42 | 34 | 50 | 48 | 40 | 32 | 48 |
| Fixed | 48 | 42 | 32 | 48 | 46 | 40 | 30 | 46 |
| Adaptive | 48 | 42 | 32 | 48 | 46 | 40 | 30 | 46 |
| Enumerate | 50 | 50 | 50 | 50 | 50 | 50 | 50 | 50 |

### Original feeds

Self got 260/288 correct. There were 96 open requests and 192 skips.

| Policy | Mean gain | Always | Support | Mean attempts | Mean $ | Mean min | Always / $ | Always / min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | 10.00 | 0 | 0 | 96.00 | 52.20 | 66.00 | 0.000 | 0.000 |
| Cheapest | 13.50 | 0 | 0 | 178.50 | 60.69 | 135.75 | 0.000 | 0.000 |
| Skill | 14.00 | 0 | 0 | 162.00 | 77.25 | 116.50 | 0.000 | 0.000 |
| Fixed | 14.00 | 0 | 0 | 162.00 | 77.25 | 116.50 | 0.000 | 0.000 |
| Adaptive | 14.00 | 0 | 0 | 144.00 | 63.75 | 97.50 | 0.000 | 0.000 |
| Enumerate | 16.00 | 16 | 16 | 144.00 | — | — | — | — |
| Independent | 11.63 | 0 | 0 | 159.00 | 60.13 | 104.56 | 0.000 | 0.000 |

Updating on peer failures changed 240 of 768 request–display paths relative to the fixed complement ranking. Adaptive alone corrected 0 and fixed alone corrected 0. These are paired displays, not independent samples.

**Coverage check.** Of 16 correctable views, 0 had at least one valid alternative on every display when considering all five other seats in hindsight. Across those correctable views, 16 view–display pairs had no valid alternative. Of these, 0 had five explicit rejections and 0 had five declines. The remainder mixed declines with rejected choices.

Net corrections for each shared display, by order, description and urgency bits.

| Policy | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single | 8 | 8 | 8 | 16 | 8 | 8 | 8 | 16 |
| Cheapest | 16 | 16 | 8 | 16 | 14 | 14 | 8 | 16 |
| Skill | 16 | 16 | 8 | 16 | 16 | 16 | 8 | 16 |
| Fixed | 16 | 16 | 8 | 16 | 16 | 16 | 8 | 16 |
| Adaptive | 16 | 16 | 8 | 16 | 16 | 16 | 8 | 16 |
| Enumerate | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 16 |

## What ran live

The fresh collection made 1,728 local calls (384 calibration and
1,344 work replies), 48 Hermes MCP source audits, 137,400 input
tokens and 7,464 output tokens. Summed model request time was
686.575 seconds, excluding startup and source checks. This reflects
local execution under concurrent workload. It does not determine service
quotes. The collector reproduced its own matrix from disk.

No wrong record could override evidence under the perfect archive, so no
policy spoiled a correct decision here. All choices were elicited in
isolation before routing. The policy comparisons are counterfactual replays
of those choices. No peer heard a prior answer. This evaluates sequential
selection, not conversations between agents.

## Fresh collection

Use the [pinned parent environment](../README.md#repeat-local-inference)
and a new output path. The existing collector deliberately stays frozen.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p018.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p019.benchmark fresh.jsonl
```

Retain partial rows after failure. The model identities, input digests,
answer formats and provenance checks are validated on replay. Timing and
model output may vary. This finite experiment reuses known tapes, a small
vocabulary and three local models. It provides no evidence of financial
returns, scientific discovery or historical model capabilities.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run comparison. Route differences and all-peer coverage are descriptive checks. Thought experiments are separate.
```
