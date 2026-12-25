# What did it cost to reach a supported decision?

**The first run tied at the ceiling.** GPT-6.2 Sol and GPT-6.3 Astra each
answered all eight cases correctly with sufficient evidence in both arms.
Every trial used a cheapest sufficient route. Adding all four guides had no
measured benefit on these menus. The registration classifies a tie as
inconclusive. It does not demonstrate equivalence outside this sample.

| Arm | Supported | Simulated USD | Acquisition minutes | Supported per USD | Supported per minute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 16/16 | 44 | 40 | 0.364 | 0.400 |
| Four guides | 16/16 | 44 | 40 | 0.364 | 0.400 |

There were 0 paired quality wins, 0 losses and 16 ties for the guides.
Both arms delivered one supported decision per $2.75 and 2.5 simulated
minutes on average. The prices describe the exercise, not paid invoices.

| Model | Arm | Supported | Input tokens | Of which cached | Output tokens | Call seconds, summed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sol | Baseline | 8/8 | 275,023 | 217,088 | 154 | 128.516 |
| Sol | Four guides | 8/8 | 329,095 | 232,448 | 154 | 128.762 |
| Astra | Baseline | 8/8 | 250,221 | 192,512 | 154 | 123.423 |
| Astra | Four guides | 8/8 | 298,057 | 172,032 | 154 | 123.344 |

The four-guide arm used 627,152 input tokens versus 525,244 (+19.4%).
Token totals include runtime context. Summed elapsed time includes CLI
startup and network waits across overlapping calls. It is separate from the
simulated acquisition clock. No provider invoice was available.

### Why the pilot could not show improvement

Post-run diagnostic across all four model/arm combinations. Each row is the
same purchase and answer in all four runs. Each route minimizes both costs
among the sufficient routes in the key.

| Case | Bought | Answer | USD | Minutes |
| --- | --- | --- | ---: | ---: |
| quota | c | A | 3 | 2 |
| ceiling | none | C | 0 | 0 |
| replication | d | D | 4 | 3 |
| quorum | a | A | 2 | 4 |
| carry | a, b | B | 5 | 4 |
| receipt | none | C | 0 | 0 |
| warehouse | a, c | B | 4 | 3 |
| rollout | b, c | B | 4 | 4 |

## Exploratory follow-up

After observing the first ceiling, we [registered a separate test](https://github.com/DeepNeuron/open-recursion/commit/3b0dfbcb06f254f0abb44b2184ab7deb4955486e)
with [four more cases](stress.json). See [H-0006](../../hypotheses/H-0006.yaml),
[PRE-0005](../../prereg/PRE-0005.yaml), [RES-0002](../../results/RES-0002.yaml)
and the [second ledger](stress.jsonl). This test was designed in response
to the first result. We report it separately.

**Another ceiling.** Each arm scored 8/8 for $20 and 18 simulated minutes
(0.400 per USD and 0.444 per minute). There were 8 paired ties and no wins,
losses or failed trials. All four combinations chose the following routes.

| Case | Bought | Answer | Why sufficient |
| --- | --- | --- | --- |
| integer | none | B | A ratio of 61/50 requires a baseline count divisible by 50. No integer from 76 through 84 qualifies. |
| lineage | b, e | C | Two passing executions share collector C2. They add one independent source beyond P. |
| handoff | c, f | C | J matches in full. K's critical range was truncated. |
| rework | none | B | Five fewer errors in 120 forms gives 4.17 percentage points. That misses the required five regardless of the severity check. |

| Model | Arm | Supported | Input tokens | Of which cached | Output tokens | Call seconds, summed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sol | Baseline | 4/4 | 135,765 | 126,464 | 110 | 63.209 |
| Sol | Four guides | 4/4 | 159,687 | 120,832 | 128 | 63.228 |
| Astra | Baseline | 4/4 | 122,349 | 84,224 | 116 | 64.926 |
| Astra | Four guides | 4/4 | 148,343 | 100,352 | 76 | 64.928 |

Input tokens rose from 258,114 to 308,030 (+19.3%). The observed tradeoff
on both exercises favors the shorter prompt when input tokens matter.
These scenarios already give the agent the decision rule and a menu of
checks. In particular, they skip the work of inventing a useful measurement.
A more informative future test would require the agent to propose a check
from an incomplete brief, see its result and decide whether to buy another.
Freeze a grading rubric and have independent reviewers score it blind.

## Replay the scoring

From the repository root with Python 3.12, run the following. The first two
commands need only the standard library. The other checks use the repository's
test dependencies.

```sh
python calibration/evidence_acquisition/report.py
python calibration/evidence_acquisition/report.py --stress
python tools/verify_artifacts.py results/RES-0001.yaml --artifact-root .
python tools/verify_artifacts.py results/RES-0002.yaml --artifact-root .
python -m pytest tests/test_evidence_acquisition.py -q
```

The [ledger](trials.jsonl) preserves every scheduled purchase, answer,
status, per-call token counts and elapsed milliseconds. Use [the case
bank](cases.json) to look up the options and evidence behind each letter.
Each offer contains a description, simulated USD, simulated minutes and
the text revealed on purchase. The scorer checks the full ordered roster
and recomputes costs from the offers. It cannot authenticate the API calls.
The reproduction manifest checks file integrity.

## What changed between arms?

The [registration commit](https://github.com/DeepNeuron/open-recursion/commit/cee3223960d8bb5511ca1dc91b2077cfca4c61ae)
fixed [H-0005](../../hypotheses/H-0005.yaml), [PRE-0004](../../prereg/PRE-0004.yaml),
the cases, answer keys, sufficient evidence sets, seeded schedule, prompt
builder, collector and per-trial scoring before the first scored call.
[RES-0001](../../results/RES-0001.yaml) records the outcome.

- Each model sees every case in both arms. The baseline receives the task
  and output instructions. The other arm also receives the full guides for
  [claim audit](../../skills/claim-audit/SKILL.md),
  [independent review](../../skills/independent-review/SKILL.md),
  [revision audit](../../skills/revision-audit/SKILL.md) and
  [generative evidence](../../skills/generative-evidence/SKILL.md).
  We supplied the text directly on both calls to isolate instruction exposure.
  There is no test of automatic skill discovery, Python helpers or individual
  skill effects.
- Each trial begins with a single order from a menu. Both budgets are 12.
  Prices and minutes add across records. A fresh context then receives the
  same task and answer options plus only the records purchased. Model outputs
  are restricted by the prompt to JSON. The harness never executes them.
  No rationale, private reasoning, session IDs or authentication data are
  needed for scoring.
- One quality point requires the exact keyed answer and at least one
  sufficient set of observations. Extra evidence keeps its full cost. An
  unsupported correct guess earns zero. On the rollout case, rejection alone
  is insufficient because the answer also asserts whether wrong matches fell.
  The ceiling and receipt questions can be settled without purchases.
- Divide the total supported count by all acquisition dollars and, separately,
  by all acquisition minutes. Free decisions add to the numerator. A zero
  total denominator is undefined. These ratios value all correct decisions
  equally. They measure neither real vendor prices nor inference economics.
- Malformed or over-budget orders buy nothing. A failed decision retains its
  acquisition spend. Every failure earns zero. The preregistered comparison
  requires strictly higher efficiency on both dimensions and no quality
  loss. Infrastructure, timeout or tool failures invalidate the run.
- The case bank is synthetic, small and public. The guides and evaluation
  share authorship. Both model aliases share a provider. A single run per
  condition cannot quantify model variance. Longer prompts, option cues and
  easy cases can affect this contrast. A rerun on the exposed keys is a
  repeatability check, not a fresh holdout.

## Optional live rerun

This command can use up to 64 model calls on your signed-in Codex account.
Review the [collector](collect.py) and [packets](benchmark.py) first.
Use a clean Codex profile with no extra user skills, integrations or
instructions and an environment where both models are available. The
collector uses empty temporary working directories, read-only ephemeral
sessions, low reasoning effort, a 180-second timeout per call and four
workers. The schedule balances submission order within each model.
Concurrent calls can finish in a different order. The runner refuses to
overwrite an existing file. Keep new results separate from the original.
To run the follow-up instead (up to 32 calls), pass `--stress` to both commands.

```sh
python calibration/evidence_acquisition/collect.py --live fresh.jsonl
python calibration/evidence_acquisition/report.py fresh.jsonl
```
