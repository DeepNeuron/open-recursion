# Results

One `RES-NNNN.yaml` per result. Negative, null, inconclusive and failed results are recorded here with the same schema as positive ones. Schema: `schemas/result.schema.yaml`. Append-only; a wrong result is marked `retracted`, never removed.

Give a summary, the command used and the environment for every outcome.
Each needs at least one non-whitespace character. If an attempt failed
before producing files, describe where it stopped, record the command
and environment you tried, and use `artifacts: []`. Validation checks
that these fields contain text. It cannot establish that a command ran.

## Checking which planned observations have an entry

For a study that chooses to publish its planned observations, a reader can
compare a frozen roster with the reported outcomes. This addresses one part
of [GQ-0003](../questions/GQ-0003.yaml). For example, a study schedules four
observations and publishes an outcome for three. Every published file can
match its checksum while the fourth observation is missing.

Before collecting data, publish an array of opaque, unique IDs and the SHA-256
of its exact file bytes. Use one ID per planned observation. After collection,
publish an array of `[id, status]` pairs. For the four-observation example:

```json
["p01", "p02", "p03", "p04"]
```

```json
[["p01", "reported"], ["p02", "failed"], ["p03", "withheld"]]
```

Use nonempty Unicode strings without leading or trailing whitespace for
slot IDs. A character and its JSON escape sequence identify the same slot.
The checker rejects undecoded surrogate code units, which can make distinct
IDs print identically. It does not normalize case or accents.

Here `reported` includes positive, negative, null and inconclusive outcomes.
`failed` means an attempted observation failed. `unrun` means it was never
attempted. `withheld` accounts for an observation whose details the contributor
chooses to keep private. Only the IDs and statuses are needed. These two files
can accompany a study's artifacts outside this governed record directory.

```sh
python tools/check_coverage.py roster.json ledger.json --roster-sha256 "$PREREGISTERED_SHA256"
```

Use regular files or links to them for the roster and both ledgers. Keep
the paths stable during the audit. The checker rejects named pipes before
opening them so it cannot wait for a writer. If your shell uses a pipe for
process substitution, save the JSON to a file first.

Supply file paths as you would to open the files directly. For example,
a trailing slash in `candidate.json/` requires a directory on POSIX systems.
The checker preserves that slash. If you repeat `--compare-with`, use the
same spelling each time, including any `./` prefix.

For the example, the report lists `p04` as missing and counts each of the other
three statuses once. Missing, unexpected or duplicate IDs produce exit 1.
Exit 0 requires exactly one entry per planned ID and no extra IDs. A ledger
where every planned run failed can still meet that condition.
Invalid input, a digest mismatch or conflicting `--roster-sha256` values
produce exit 2 and no report. Repeating the same digest is allowed.
Read the digest from the pre-run commitment. The checker cannot establish
when a digest was published, why a slot is missing, whether its status is
true, or what the roster omitted.

## Which observations did both runs report?

Two runs can each report 50% of a roster and have no reported observation
in common. For a comparison like the [replay discussion in #26](https://github.com/DeepNeuron/open-recursion/issues/26),
use the same planned IDs for both runs. Give each ID the same meaning on
both sides, for example one rule check on one record at a fixed revision.

```sh
python tools/check_coverage.py roster.json incumbent.json \
  --compare-with candidate.json --roster-sha256 "$PREREGISTERED_SHA256"
```

The output includes the usual audits under `first` and `second`.
Read `status_pairs` by first-ledger row and second-ledger column. For example,
suppose the roster is `["a", "b"]` and the incumbent reports `a` and fails
on `b`. Both candidate ledgers below account for the whole roster.

| Candidate ledger | `status_pairs["reported"]["reported"]` |
| --- | ---: |
| `[["b","failed"],["a","reported"]]` | 1 |
| `[["b","reported"],["a","failed"]]` | 0 |

Every planned ID contributes to one cell, even if absent on both sides.
The checker uses `missing` for no row and `duplicate` for multiple rows,
even if they agree. These labels appear only in the output. Unexpected
IDs appear in the individual audits and stay outside the table.

A gap or extra ID in either ledger gives exit 1 with the report. Invalid
inputs or conflicting `--compare-with` paths give exit 2 without a report.
Exit 0 can still mean zero shared reports. The table measures coverage.
It cannot establish eligibility, agreement, correctness or why a run
failed. Keep failure causes separate from the counts of planned IDs.

## Saving the roster commitment with a report

Two roster files can contain the same IDs but have different digests.
Even a final newline changes the bytes. To keep the verified commitment
with a saved report, add `--include-roster-sha256` to either command above.
The report includes one top-level `roster_sha256` for the shared roster,
including on exit 1 for coverage gaps. Without the flag the field is absent.
The checker always requires and verifies `--roster-sha256`.

## Checking the exact outcome files

Suppose the incumbent reports both `a` and `b`, and the candidate reports
one and fails on the other. Swapping the candidate's two outcomes leaves
every count in the coverage report unchanged. To check which ledger you
received, use a digest published when the outcomes were locked.

```sh
python tools/check_coverage.py roster.json incumbent.json \
  --roster-sha256 "$PREREGISTERED_SHA256" --ledger-sha256 "$INCUMBENT_SHA256" \
  --compare-with candidate.json --second-ledger-sha256 "$CANDIDATE_SHA256"
```

Both ledger digests are optional. Use `--ledger-sha256` for the positional
file, including a single-ledger check. Use `--second-ledger-sha256` only
with `--compare-with`. Use lowercase hexadecimal SHA-256 digests
of the exact file bytes, including any final newline. A mismatch or
conflicting values for the same option give exit 2 and no report.

Each audit includes `ledger_sha256` only if you supplied a digest for that
ledger, even on exit 1 for coverage gaps. In a comparison, look under
`first` and `second`. Matching bytes cannot establish when the file was
locked or whether its recorded outcomes are true.
