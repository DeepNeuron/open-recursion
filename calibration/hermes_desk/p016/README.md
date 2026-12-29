# PARALLAX-016 · What is one more observation worth?

[Prediction](../../../hypotheses/H-0015.yaml) · [Protocol](../../../prereg/PRE-0014.yaml) · [Result](../../../results/RES-0011.yaml) · [Calls and audits](calls.jsonl)

**The cheapest AI beat the competence ranking on both primary measures.**
On 24 faulty tapes, each policy got 21 decisions right. The cheapest
reviewer provided enough evidence to certify seven additional decisions
for $15.75 over 33 minutes. Ranking certified six for $20.50 over 36 minutes
10 seconds. All prices, service times, identities and balances are synthetic.

## Watch a request travel

Run from the repository root with Python 3.12. Offline replay needs only
the standard library. Use a new filename for the page.

```sh
python -m calibration.hermes_desk.p016.view exchange.html
python -m calibration.hermes_desk.p016.benchmark
```

Open the page and replay **hidden-3**. A and B have qualifying gains.
Four other venues are unknown. The desk needs a timing specialist for C.
The request specifies the reasoning domain, minimum demonstrated accuracy,
pressure confidence, calibration limit, allowed drop and error tolerance.
The simulated analyst returns the second record with 80% confidence.
The archive verifies C at +390 bp. The desk can now support BUY.
The specialist earns 150 simulated cents. **Try ranked AI** repeats the
case with the recorded alerts agent response, 50% confidence and a
50-cent credit. Inspect either request, reply and receipt under the animation.

## What the fingerprint means

The requester is a deterministic desk agent. Its **desired cognitive
fingerprint** describes the qualifications needed for a single job.
Each recipient's local profile is a small, task-specific performance
summary. It carries no personal identity, private reasoning or assessment
of a real human. The local broker compares the two. The recipient adapter
receives one scoped order. Only the domain instruction, urgency wording
and two record descriptions reach the language model. It may decline.
The view shows synthetic matching data for audit.

There are four balanced probe pairs per domain per AI seat. A pair uses
the same example under routine and urgent wording. Each response picks
FIRST or SECOND with 50%, 70% or 90% confidence, or declines. For issued
pressure answers, the Brier score averages squared differences between
stated probability and a 0/1 correctness outcome. Lower is better.
Declines earn no hit. A profile with no answers uses a worst-score
sentinel internally and displays no estimate. Four examples are a weak
screen. Urgency is a wording change, with no inference about real stress.

- **Cheapest AI** orders by fee, time and identifier. **Ranked AI** orders
  by pressure hits, lower Brier score, routine hits, fewer overconfident
  errors, then price, delay and identifier. Both allow open entry.
- **Strict AI** and **strict mixed** require at least 3/4 hits in both
  conditions, all four pressure answers, mean urgent confidence ≥60%,
  pressure Brier ≤0.25, at most one lost hit and no wrong 90% answer.
  No AI qualified. The strict mixed arm hired only the scripted analyst.
- **Human sim** uses that analyst alone. Its invented prior is 4/4 routine,
  3/4 urgent at 80% confidence. The simulator flips its choice on two of
  eleven fixture tags. No human reviewed evidence or received money.

Consent in this local simulation is a roster check at matching, dispatch
and settlement. All demo identities opt in. The ledger binds the job,
scope, venue, provider and quoted terms. Only one order is pending at
a time. A closed order cannot debit twice. A decline costs time only.
A delivered answer earns the quoted amount even when the archive rejects
it. This separates paying for work from paying for agreement. There is
no payment API, persistent wallet, user profiling or external enrollment.

## How the benchmark works

Use [the same 24 tapes](../p014/panel.json) with disclosed origins. Run
the faulty version first, then the original. The initial screen excludes
cached and withdrawn receipts. Hermes MCP audits declared roots. Repeated
exposures contribute once. Three distinct gains ≥300 bp certify BUY.
Four venues below threshold certify WAIT. Otherwise default to WAIT,
which can be correct without sufficient evidence.

For unresolved cases, request missing venues in alphabetical order.
Alternating venue IDs require timing or cancellation review. Each specialist
must pick between two archive descriptions without seeing the gains or key.
Only a valid selection reveals the current gain. A rejected record or
decline contributes no evidence. Stop when supported or out of affordable
untried venues. Each policy starts each tape with $3 and 180 serial
seconds. The two hidden twins in each pair share packet order.

### Faulty feeds · primary panel

| Policy | Correct | Supported | New support | Sim USD | Sim min | New per USD | New per min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No purchase | 17 | 7 | 0 | 0 | 0 | — | — |
| Cheapest AI | 21 | 14 | 7 | 15.75 | 33 | 0.444 | 0.212 |
| Ranked AI | 21 | 13 | 6 | 20.50 | 36.17 | 0.293 | 0.166 |
| Strict AI | 17 | 7 | 0 | 0 | 0 | — | — |
| Strict mixed | 22 | 13 | 6 | 43.50 | 43.5 | 0.138 | 0.138 |
| Human sim | 22 | 13 | 6 | 43.50 | 43.5 | 0.138 | 0.138 |

Cheapest AI gained four correct decisions, or 0.254 per dollar and
0.121 per minute. Ranked AI also gained four, or 0.195 and 0.111.
Mixed gained five, or 0.115 and 0.115. No policy had false buys.
Misses equal 24 minus correct in both panels. No purchase or strict AI
made seven misses on the faulty panel. The archive only releases valid
gains, which limits what the false-buy count can demonstrate.

### Original feeds · secondary panel

| Policy | Correct | Supported | New support | Sim USD | Sim min | New per USD | New per min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No purchase | 21 | 12 | 0 | 0 | 0 | — | — |
| Cheapest AI | 22 | 15 | 3 | 11.70 | 24.75 | 0.256 | 0.121 |
| Ranked AI | 23 | 16 | 4 | 13.50 | 24.50 | 0.296 | 0.163 |
| Strict AI | 21 | 12 | 0 | 0 | 0 | — | — |
| Strict mixed | 23 | 17 | 5 | 34.50 | 34.5 | 0.145 | 0.145 |
| Human sim | 23 | 17 | 5 | 34.50 | 34.5 | 0.145 | 0.145 |

Numerators are summed over the panel before dividing by aggregate fees
or seconds. Zero denominators remain undefined. The viewer also offers
net gains and total correct as numerators. Total correct includes decisions
that were already right before buying anything.

### Who earned the fees?

Counts below are verified / rejected / declined. Unmatched requests cost
nothing and are excluded here. Strict AI found no match on 52 faulty
and 36 original requests. Each human arm left 13 and 8 unmatched.

| Policy | Faulty | Original | Paid recipient |
| --- | --- | --- | --- |
| Cheapest AI | 26 / 9 / 9 | 18 / 8 / 7 | quotes |
| Ranked AI | 17 / 24 / 4 | 13 / 14 / 4 | alerts |
| Strict mixed and human sim, each | 22 / 7 / 0 | 18 / 5 / 0 | sim-human |

**Position bias matters.** Every paid quotes answer selected FIRST.
Every paid alerts answer selected SECOND. Scanner declined the remaining
eight ranked jobs across both panels. The ranking reverses on original
feeds. A useful next control is to swap the display order for every work
order and require the same underlying record. These known tapes, prices,
repeated wording, weak probes and shared weights do not demonstrate
general expertise, market profitability or a human advantage.

## Fresh execution

Follow the [parent setup](../README.md) for Python, Hermes, llama.cpp
and exact weights. Use an isolated environment and preserve partial logs.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p016.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p016.benchmark fresh.jsonl
```

Six seats share three model weights. The live run made 96 calibration
and 153 job calls, 48 MCP audits, 20,036 input and 1,201 output tokens.
Summed model time was 72.293 seconds. This includes calibration and
excludes server startup and MCP time. Simulated service duration and fees
measure acquisition only. No model invoice or real cash cost was measured.
The log binds seat, model, prompt digest, order and graph. The result
manifest pins exact bytes. Rerunning inference may change the responses.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-reported synthetic experiment. Viewer built after collection.
```
