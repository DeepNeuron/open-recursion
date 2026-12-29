# Summarize a locked pilot

This offline prototype implements the [proposed comparison](README.md).
It makes no model calls. Only a separate evaluator with the disclosed key
and the locked logs should score an actual study. No study is registered here.

From the repository root on Python 3.12, after disclosure, run

```sh
python -m calibration.correlated_review.study plan.json responses.json \
  --plan-sha256 "$PRECOMMITTED_PLAN_SHA256" --run-status completed > summary.json
```

Use regular files for the plan and responses. Links to regular files work.
Directory suffixes such as `plan.json/` or `responses.json/.` are invalid.
Save piped data to a file first and keep the paths stable during the check.
If the command encounters an unreadable file or a named pipe, it names
the input on stderr and exits 2 without a report. The command checks
the plan digest, family IDs, totals and balance before opening responses.

## Checking the locked response file

Two files can cover the same slots and give different results. If you
recorded the SHA-256 of `responses.json` when locking the responses, add
`--responses-sha256 "$RESPONSES_SHA256"` using that saved lowercase
hex digest. The check covers the exact file bytes, including whitespace
and row order. A mismatch exits 2 before scoring and produces no report.

A matching check adds `responses_sha256` to the JSON. Without this
option the tool makes no such check. Computing a fresh digest from the
file being scored cannot establish which version was locked.

## Plan and responses

The plan is a JSON object containing `salt` (32 secret random bytes encoded
as 64 lowercase hex characters) and `families` (an array of 24 objects).
An example family looks like this.

```json
{"id":"f01","rule":"replacement","truth":13,"claim":17,"focal":"A1"}
```

Use opaque IDs containing ASCII letters, digits, hyphens or underscores.
The rule is `replacement`, `cutoff` or `eligibility`. The altered claim is
above the truth for an extra entry and below for an omission. The clean
claim always equals truth. Each rule and direction needs two A1 and two B1
families. Publish the SHA-256 of the exact salted plan bytes before collection.
Keep the file secret until logs are locked. Preserve the separate commitments
to prompts, packets and runtime settings. The script checks byte agreement,
and cannot attest to publication time, entropy or the quality of the key.

Supply one JSON array with 384 rows like these illustrative entries.

```json
[
  ["f01/altered/A1","reported","17"],
  ["f01/clean/B2","failed",null],
  ["f01/altered/cited","reported","13"]
]
```

Each family has both `clean` and `altered` reports. Each report has A1, A2,
B1, B2, reread, bare, cited and misleading slots. Use the original text for
`reported`, including malformed answers. Use null for `failed` (including
timeouts and truncation), `unrun` and `withheld`. Preserve stop reasons, raw
logs, timing and deviations separately. An unusable focal answer requires
four unrun revisions. Other unusable answers still earn zero correctness
credit. No retry or deletion is implied.

* Exit 0 means a summary is available. Read `primary.interpretation` for
  the direction of the contrast. Even a fully accounted set of failed
  attempts can yield an inconclusive comparison with no usable pairs.
* Exit 1 retains the coverage audit and lists issues. The report sets
  `primary` to null and omits both `clean` and `altered` summaries.
  Even if some rows are missing, repeated or extra, `issues` retains
  operator-declared failure and `unusable` lists failures, malformed
  answers, unrun slots and withheld data for planned IDs recorded exactly
  once. The coverage audit lists ambiguous and unexpected IDs separately.
  Scheduling checks use only planned slots recorded exactly once. For
  example, if a focal answer failed and a revision was reported, the
  warning remains even if another row is missing. A missing or repeated
  revision cannot establish whether it ran. A missing or repeated focal
  answer leaves its revision schedule unknown. Use
  `--run-status failed-execution` for interrupted or compromised collection
  even with complete logs.
* Exit 2 signals invalid input or a plan hash mismatch. Conflicting values
  for the plan hash or run status stop the command before scoring.
  Repeating the same value is allowed.
  JSON decoding errors name the plan or responses on stderr. This
  includes nesting beyond the decoder limit. No report is written.

The primary contrast uses only altered siblings. The 10,000 draws resample
whole families within sorted (rule, direction, focal) cells using direction
labels `extra` and `omitted`. Every paired difference is included. Secondary
summaries show counts and rates for each sibling type, rule and focal model.
Zero denominators give null rates. Descriptive counts cannot establish
independence, assess a reviewer or change standing.

## Which pairs gave the same wrong answer?

Add `--by-pair` to the command above or pass `by_pair=True` to `study`.
Each `overall`, rule and focal summary then includes `by_pair` alongside
the pooled `within` and `across` counts. For example,
`altered.overall.by_pair["A1-A2"]` covers the two first passes by A on
the 24 altered reports. The other pairs are B1-B2, A1-B1, A1-B2, A2-B1
and A2-B2.

A pooled count of 24 identical mistakes in 48 within-model pairs could
mean 12 for each model or 24 for one and zero for the other. Check
`usable` alongside `planned`. If either answer is unusable, the pair
contributes only to `planned`.

`both_wrong` counts pairs where both answers were wrong. `same_wrong`
counts those that gave the same wrong number. Both rates divide by
`usable` and are null when it is zero. Pairs share answers and cannot
be counted as independent observations. The option leaves the primary
contrast and interval unchanged. Runs with issues have no breakdown.

For reproducible synthetic controls, run
`python -m pytest tests/test_correlated_study.py -q`.
