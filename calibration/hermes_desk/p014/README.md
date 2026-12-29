# PARALLAX-014 · Six feeds, how many sources?

[Prediction](../../../hypotheses/H-0012.yaml) · [Plan](../../../prereg/PRE-0011.yaml) · [Result](../../../results/RES-0008.yaml) · [Raw answers](votes.jsonl)

**The model screen failed.** On 24 faulty panels with disclosed sources,
the six agents together never admitted enough prints to trigger BUY.
PARALLAX scored 12/24, numerical majority 15/24, and a simple receipt
rule with the same source graph 17/24. The primary prediction was refuted
with nine wins, twelve losses and three ties against majority.

## Try the counterexample

From the repository root, use Python 3.12 and the standard library.

```sh
python -m calibration.hermes_desk.p014.benchmark
python -m calibration.hermes_desk.p014.view desk-014.html
```

Open the generated page offline. In **hidden-1**, six feeds show large gains.
One quote is stale and one was withdrawn. The four remaining prints trace
to just A and B. Toggle **Hide shared sources**. The metadata rule now
counts four apparent origins and buys. Reveal the full tape. Only two
venues qualified. Advance to **hidden-2**. The receipts and quotes are
identical, but unseen C went from +120 to +380 bp and the correct decision
flips. A new observation from C distinguishes these two worlds. Repeating
the six reports cannot do that.

## What changed since the [first benchmark](../README.md)?

1. **Computation.** The harness renders integer ticks. Python checks
   `10000 * (close - open) >= 300 * open` exactly. The models see no prices,
   other agents, case IDs, venue names or outcomes. The complete six-venue
   synthetic tape determines the key. At least three qualifying venues
   means BUY, otherwise WAIT. This rule explicitly rewards venue counting.
2. **Judgment.** Each bounded agent receives its own receipt twice, in
   fresh contexts with reversed A/B mappings. AB admits a print, BA excludes
   it, AA or BB withholds it as inconsistent. A delayed delivery can still
   describe the right minute. A cached previous minute or a withdrawn print
   fails the metadata rule. Only four receipt texts are used.
3. **Provenance.** The host records identical judgments in two Live Council
   challenges. Repeated origins cite the first report with a `via` edge.
   In the masked version each endpoint claims a separate alias. Hermes
   calls `council_independence` through MCP for each challenge. The graph
   traces declarations. It cannot verify them or recover erased edges.
   Each origin contributes once if every retained print there qualifies.
   Conflicts contribute zero. The two passes share the same answers.

[Panel rows](panel.json) hold the original case, route map, and A–F gains
in basis points, then two zero-based seat indices. The second run replaces
those prints with +450 bp cached and +375 bp withdrawn values. These faults
both point upward. Seat assignments, receipt wording and shared weights
can confound effects. These repeated cases measure synthetic rule compliance
only. No new market data, profit estimates or orders are involved.

## All four conditions

Each cell gives **correct / false buys / missed buys** across 24 decisions.
The final two columns differ only in whether the source links are visible.

| Decision rule | Original, visible | Original, masked | Faults, visible | Faults, masked |
| --- | --- | --- | --- | --- |
| Four numerical hits | 15 / 6 / 3 | 15 / 6 / 3 | 15 / 9 / 0 | 15 / 9 / 0 |
| Three numerical hits | 17 / 7 / 0 | 17 / 7 / 0 | 14 / 10 / 0 | 14 / 10 / 0 |
| Four model-approved hits | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 |
| Three origins, no screen | 21 / 0 / 3 | 17 / 7 / 0 | 17 / 4 / 3 | 14 / 10 / 0 |
| Three origins, metadata | 21 / 0 / 3 | 17 / 7 / 0 | 17 / 0 / 7 | 16 / 4 / 4 |
| Three origins, agent screen (PARALLAX) | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 | 12 / 0 / 12 |

With faulty feeds, disclosing origins to the metadata rule prevented four
false buys and added three misses. The net gain was one correct decision.
Against that rule with disclosed origins, the agent screen lost five cases
and tied nineteen. The primary comparison also changes the threshold and
screen, so attributing its difference to lineage alone would be misleading.

## Why did the agent screen always wait?

Each model ran two seats across 48 panels. The entries are **admit /
exclude / inconsistent**. No seat consistently rejected any print across
both answer mappings. Only quotes and tape ever admitted anything. Together
they could supply at most two of the three required confirmations.

| Model | Valid receipts | Invalid receipts |
| --- | --- | --- |
| Qwen2.5 0.5B | 40 / 0 / 40 | 13 / 0 / 3 |
| Qwen3 0.6B | 0 / 0 / 80 | 0 / 0 / 16 |
| SmolLM2 360M | 0 / 0 / 80 | 0 / 0 / 16 |

The agents changed their semantic answers on 235/288 paired checks.
This tests the combined prompt, decoding and model setup. It cannot
identify the cause of the instability. The metadata rule has structured
receipt types, while models must interpret short texts. The comparison
asks which implementation to use when those types already exist.

## Reproduce

Follow the [parent setup and exact weights](../README.md). Six identities
use the Hermes auxiliary client and three local servers. There were 576
constrained calls, 50,688 input tokens, 1,152 output tokens and 119.829 s
of summed agent time, excluding server startup and council audits.
The paired design required 96 MCP audits. For a fresh run, use a new file.

```sh
timeout 900 /tmp/desk-env/bin/python -m calibration.hermes_desk.p014.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p014.benchmark fresh.jsonl
python -m calibration.hermes_desk.p014.view fresh.html --votes fresh.jsonl
```

Replay checks inputs, seat order, choices, costs and both audit paths.
The result manifest pins published bytes. New runs may differ.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-reported synthetic experiment. The replay was built after collection.
```
