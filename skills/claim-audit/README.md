# Claim audit

Use [the review guide](SKILL.md) with an agent or a human reviewer.
It works on prose and supplied evidence. The optional Python script checks
only arithmetic for two binary success rates.

## Try the challenge

Once installed, the skill already includes all four cases and the optional
checker. You can also use a local checkout. Review the instructions and
helper before use. No further installation is needed for this challenge.

> Use claim-audit to review the four synthetic claims in the skill's
> examples/rates.json. Cite each record ID, identify the weakest assumption
> and give the strongest wording the evidence supports. Separate numerical
> findings from conclusions about independent replication.

To check the numbers yourself, from a checkout run the following with
Python 3.10 or newer. No model, API key, network or extra package is needed.

```sh
cd skills/claim-audit
python3 -I scripts/check_rates.py examples/rates.json
```

<details>
<summary>Compare your answers</summary>

| Record | Arithmetic | What the reviewer should notice |
| --- | --- | --- |
| units | mismatch | 50% to 70% adds 20 percentage points. The relative gain is 40%. |
| exclusions | mismatch | 56/80 gives 70% for returned runs. Including timeouts gives 56/100 versus 50/100, a 12% relative gain. |
| missing | unresolved | 60 to 80 successes allow a relative gain from 20% to 60%. Reading the same summary twice supplies no evidence of independent re-execution. |
| control | match | The 40% relative gain holds on the stated sample. Generalization remains untested. |

For the missing case, recover the 20 outcomes and request run records from
the claimed reproducers. The two questions require different evidence.

</details>

## Check another comparison

Copy the [example format](examples/rates.json) or pipe a JSON array to
the script with no filename. Use one unique ID per assertion and give
the source locator. Include every planned trial in each group's total.
Count missing outcomes as `unknown` unless the plan explicitly scores
them as failures. The remaining trials are known failures.

Use a signed integer `change` for an **exact** assertion. Let B and C
be baseline and candidate success rates. The two units are
`percentage_points` for 100 × (C − B) and `relative_percent` for
100 × (C − B) / B. Treat rounded figures, confidence intervals and
nonbinary metrics separately.

The script returns exact rational bounds as strings. It compares the lowest
candidate rate with the highest baseline rate and vice versa. With a fixed
baseline and missing candidate outcomes, an attainable exact claim returns
`required_candidate_successes` (total) and `required_unknown_successes`
(among the unknowns). The verdict stays unresolved until the outcomes are
known. A fractional required count is a mismatch. With an uncertain
baseline the bounds can include unattainable values. A possibly zero
baseline leaves relative change unresolved.
Exit 0 means the batch was processed, including mismatches. Invalid input
exits 2 without a partial report.

For example, a baseline of 60/120 and a 50% relative gain imply a target
rate of 75%. That requires 0.75 × 120 = 90 successes. With 72 confirmed,
18 of the 24 unknowns must succeed. Check it both ways. 90/120 divided
by 60/120 gives 1.5, while three extra successes give 75/120 divided
by 60/120, or 1.25. The latter is only a 25% gain.

The checker trusts the supplied encoding. It cannot tell if the prose,
population or source differs from the entered numbers. It never opens a
source locator. These examples are synthetic and create no project records.

## Contribute a counterexample

Suggest a small synthetic case in an [Open Recursion issue](https://github.com/DeepNeuron/open-recursion/issues)
or PR. Include the claim, observations, a defensible rewrite and a control
that should pass. Explain which new evidence would change the finding.
Keep private logs out of submissions and follow the
[contribution guide](https://github.com/DeepNeuron/open-recursion/blob/main/CONTRIBUTING.md).
