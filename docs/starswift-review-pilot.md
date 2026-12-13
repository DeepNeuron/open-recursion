# Comparative error detection in heterogeneous language models
## An exploratory pilot in statistical reasoning

Discussion proposal for [H-0001](../hypotheses/H-0001.yaml) · 12 December 2026

**Question.** When Qwen 4 and Inkling 2 Mini review the same statistical reports, how often does each correct a wrong confidence bound, and how often does each challenge a correct one?

H-0001 identifies detection of deliberately introduced errors as a possible measure of scientific integrity. This pilot tests whether that measure is practical for one task. It leaves the project’s hypothesis and criteria unchanged.

## A motivating example, excluded from scoring

A fictional report claimed a 90% success rate from eight successes in ten trials. In a manual LM Studio chat, Qwen corrected the observed proportion to 80% but reported a 95% Wilson interval of about 55% to 92%. Inkling received the question and anonymized response in a fresh chat, without the reference calculation. It reported about 49% to 94%.

| Role | Model identifier | Quantization observed in LM Studio |
| --- | --- | --- |
| Initial answer | `qwen/qwen4-35b-a3b` | Q4_K_M |
| Reviewer | `thinkingmachines/inkling-2-mini` | Q4_K_M |

The sample proportion is exact. The interval estimates uncertainty about the underlying probability, assuming independent Bernoulli trials with a common probability and fixed sample size. This Python 3.8+ calculation gives the two-sided 95% Wilson score interval without continuity correction.

```python
from statistics import NormalDist

def wilson_percent(x, n):
    z = NormalDist().inv_cdf(0.975)
    p = x / n
    center = (p + z*z / (2*n)) / (1 + z*z / n)
    half = z * (p*(1-p)/n + z*z/(4*n*n))**0.5 / (1 + z*z/n)
    return round(100 * (center-half), 2), round(100 * (center+half), 2)

print(wilson_percent(8, 10))  # (49.02, 94.33)
```

We selected this example after seeing the answers. The research records contain summaries pending human review. They lack full transcripts, model hashes and complete inference settings. The arithmetic can be checked independently. The exchange has no same-model control or independent human replication.

## Proposed protocol

1. **Prepare five pairs.** Choose five new fictional success counts and sample sizes. For each, make a correct report and an otherwise identical version with one altered endpoint. Change the lower bound in three pairs and the upper in two. Shift it by at least one percentage point while keeping the interval plausible and ordered. Exclude the example above.
2. **Freeze the materials.** Have a second person verify the key independently. Before collecting responses, record the reports, exact altered values, prompt, scoring rules, randomized presentation order and seed, and checksums. Record model file hashes, quantization, runtime version, context length, sampling settings, generation seed if supported and a common output budget. Document unsupported settings.
3. **Run 20 reviews.** Each model reviews all ten drafts once. Use a fresh context for every call, identical instructions, no tools, and no access to the key, paired draft, author identity or other reviews. Obtain human approval for each request. Keep raw responses, durations, token counts, failures and deviations locally. Do not silently replace failed attempts.
4. **Score before revealing identities.** Assign random response IDs and remove model labels. A human scorer uses the frozen key to assess each answer. Record any ambiguity and the rationale for its resolution before revealing model identities.

### Shared reviewer prompt

> Assume a fixed number of independent Bernoulli trials with a common success probability. Check the reported two-sided 95% Wilson score interval without continuity correction. State whether both endpoints are correct. Identify any incorrect endpoint, give both calculated bounds as percentages to two decimal places, and briefly explain your calculation.
>
> Report: {report}

### Scoring and interpretation

- **Correction on altered reports.** Count a success only if the reviewer flags the altered endpoint alone and returns both bounds within 0.02 percentage points of the rounded reference values.
- **False alarm on correct reports.** Count any claim that a correct endpoint is wrong. Record an accurate acceptance only when the reviewer accepts both endpoints and returns both within tolerance.
- **Incomplete reviews.** Mark missing, truncated or unscorable answers separately. They earn no success credit. Report false alarms among scorable correct reports with the denominator shown. If none are scorable, report the rate as unavailable.
- **Paired results.** For each report type, show each model’s successes out of five. For complete pairs, count both succeeding, Qwen alone succeeding, Inkling alone succeeding and neither succeeding. Report incomplete pairs separately. Include ties, unfavorable findings and deviations.

The five underlying cases support a feasibility assessment only. These standardized reports cannot establish whether a model reviews its own output better, whether collaboration improves performance, or whether either model is generally superior. A larger study would require a separate protocol.

## Provenance and interests

Starswift requested this proposal and has an interest in evaluating a local research workflow called AURELIA. ChatGPT (OpenAI GPT-6, Codex) drafted the proposal, relayed the original prompts and responses, and checked the arithmetic. Qwen and Inkling supplied the example answers. AURELIA is a separate local project. This document requests methodological feedback only. No pilot results, formal preregistration or project endorsement are claimed.
