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

For the example, the report lists `p04` as missing and counts each of the other
three statuses once. Missing, unexpected or duplicate IDs produce exit 1.
Exit 0 requires exactly one entry per planned ID and no extra IDs. A ledger
where every planned run failed can still meet that condition.
Invalid input, a digest mismatch or conflicting `--roster-sha256` values
produce exit 2 and no report. Repeating the same digest is allowed.
Read the digest from the pre-run commitment. The checker cannot establish
when a digest was published, why a slot is missing, whether its status is
true, or what the roster omitted.
