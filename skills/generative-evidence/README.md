# What would change the next step?

Try this prompt with [generative-evidence](SKILL.md).

> A synthetic benchmark assigned 100 jobs. The dashboard shows 80 rows.
> Two reviewers confirmed that job J17 is missing from the dashboard.
> The scheduler team can supply a complete start ledger in two minutes.
> An independent worker archive takes half an hour to retrieve.
> Which evidence should we ask for first to decide where to investigate J17?
> How would we tell whether our fix helped?

## A worked plan

**Ask for J17's start record first.** Request the run ID, attempt ID,
frozen revision, cutoff and proof that the ledger covers that interval.
The dashboard tells us what was displayed. Repeating that check cannot
distinguish a job that never started from a result lost in reporting.

These are hypothetical branches for one attempt. Assume a start is always
logged, a stopped worker records an abort and committed results should have
appeared by the cutoff. If those assumptions fail, revisit the model.

| If the evidence shows | What changes | Next step |
| --- | --- | --- |
| No start in a complete ledger | Both worker explanations require a start | Inspect dispatch and queue expiry. Stop the worker inquiry for this attempt. |
| A start | Dispatch alone cannot explain the gap | Request the worker's terminal event for the same attempt. |
| Start and abort | The worker began and stopped early | Inspect the failure reason and preserve the failed trial. |
| Start and committed result | A completed result is absent from the dashboard | Trace the result through ingestion and display filters. |
| Incomplete coverage, mismatched IDs or conflicting events | The proposed explanations cannot be reliably separated | Repair the evidence trail or leave the cause unresolved. |

The start ledger is cheap and could spare a costly lookup. If the archive
is available immediately and covers every attempt, ask for it first.
The example's `no_worker` outcome requires an explicit reconciliation of
assigned IDs with a complete archive. A blank archive alone is inconclusive.
Close the routing question once the evidence identifies the next team.
Do not extrapolate from J17 to the other 19 missing jobs or infer a success
rate from the 80 displayed rows.

**Would a reporting fix help?** If the evidence points to reporting, propose
replaying the same frozen 100-job input through both reporter versions in
isolation. Compare correct, unique status rows against an independently
reconciled manifest for all 100 assigned IDs. Include failures and timeouts.
The 80 visible rows alone do not establish 80 correct statuses. Before the
test, agree on the proposed rule of 100 correct statuses, zero duplicate IDs
and zero false successes. Reject a candidate that fabricates a success.
If both versions pass, this replay shows no improvement. If the reference
manifest is incomplete, defer judgment. Check a fresh batch before generalizing.

## A second case where the best next step is to stop

A team wants to know whether a missing figure came from a conversion error
or a manual deletion. Its only immediate decision is whether to circulate
the incomplete report. Both explanations call for holding the report.
First check whether the figure is actually missing in the intended release
copy. If it is, restore and verify it before distribution. Save the edit
history investigation for a separate decision about preventing recurrence.

## Try the optional comparison

With permission, run from this directory using Python 3.10+ and the standard
library. The [input](examples/missing-run.json) encodes predictions, with
no observed result. No model, network or other skill is needed.

```sh
python3 -I scripts/compare_checks.py examples/missing-run.json
```

Find `started` under `start_ledger`. It leaves both `inspect_worker` and
`inspect_reporting` possible. Under `dashboard_reread`, the sole predicted
outcome rules out no action. Try adding `started` to the predictions for
`never_started` to represent an unreliable start signal. Now a positive
signal alone cannot exclude any of the three actions.

For your own plan, map each explanation to its next action in `actions`.
In `checks`, supply all plausible valid outcomes for every explanation
under each check. Use the same outcome label wherever the observation
would look identical. If two explanations imply the same action, use
the same action label. The helper reports which actions each possible
outcome would exclude under those assumptions. It compares checks separately.
It does not choose an action, weigh likelihoods, validate coverage or
establish that any predicted outcome occurred.

Use a local UTF-8 JSON file or pipe JSON on stdin. Limit input to 64 KiB,
2–16 explanations, 1–16 checks and 1–16 distinct outcomes per prediction.
Use short labels starting with a lowercase ASCII letter, followed by lowercase
letters, digits or underscores (48 characters total at most). Malformed input
exits 2 without a partial report. Never include real identifiers or secrets.
