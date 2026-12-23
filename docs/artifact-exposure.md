# Counting opportunities to compare artifact digests

For [#26](https://github.com/DeepNeuron/open-recursion/issues/26), run this
read-only inventory on each separate checkout before combining historical
records with synthetic examples. Install `tools/requirements.txt` first.

```sh
python tools/artifact_exposure.py --root /path/to/checkout
```

The tool lists the checkout root and requires the exact names `schemas/`
and `results/`. An empty `results/` gives zero counts. If only `Results/`
exists, the tool exits 2 without a report, even on a case-insensitive disk.
If both `results/` and `Results/` exist, the tool names both and exits 2.
Check the two directories before rerunning the inventory. Counting only
one could miss a conflict, and combining them could count a record twice.

The same check applies to `schemas/` and to schema filenames. For example,
if both `result.schema.yaml` and `Result.schema.yaml` are present, the tool
exits 2 without choosing which schema determines eligibility. Check the
original snapshot if your filesystem can store only one spelling.

The JSON report counts `.yaml` files in `results/`. A file contributes to
`eligible_results` and `artifact_entries` if it passes the checkout's result
schema and its ID matches its filename. Inspect `excluded` for skipped files
and reasons. Run the repository validator separately for cross-references.

The checkout's schema determines which records pass validation. If it
accepts a record without a string ID, the inventory cannot check the
filename. For a matching ID, it needs a list at `reproduction.artifacts`
with string `path` and `sha256` fields in each entry. An empty list
counts as zero entries. An incompatible layout such as `artifacts: {}`
stops the command with exit 2, the filename and field on stderr, and
no partial report.

Check `unexpected_entries` for other names directly under `results/`,
such as `RES-0001.yml` or `RES-0001.YAML`. The inventory lists these
entries without opening them. They contribute to neither `result_files`
nor `excluded`. The list appears only when nonempty. The inventory
skips a regular `README.md` file or a link to one. A directory named
`README.md` appears in the list, and its contents stay outside the
counts. If the metadata check fails, the command exits 2 without a
report. Review both fields before interpreting a zero count. A skipped
file could contain a conflict.

`results_with_repeated_paths` counts manifests where the same path string
occurs more than once. `same_path_pairs` counts unordered pairs of such
entries within each result, regardless of digest. Three entries for `a`
give three pairs. Another result listing `a` once adds zero pairs. Paths
are compared literally, so `./a` and `a` are distinct.

`entries_after_first_for_path` counts later occurrences of each path
within each eligible result. For a path listed three times, the
validator can compare two later entries with the first. The inventory
counts those opportunities even if validation never runs.

| Paths in one result | Entries after the first for each path | Same-path pairs |
| --- | ---: | ---: |
| a, b, a, c, a, d | 2 | 3 |
| a, b, c, a, b, c | 3 | 3 |

The report splits `same_path_pairs` into `matching_digest_pairs` and
`conflicting_digest_pairs` by comparing the recorded SHA-256 strings. It
does not read artifact bytes. A result contributes at most one to
`results_with_digest_conflicts`, even if several paths have conflicts.

Of the `entries_after_first_for_path`, how many disagree with the first
digest for that path in the same result? `entries_conflicting_with_first`
counts those entries. Compare it with the number of ARTIFACT findings
when the validator checks the same eligible records. The inventory reads
the manifest directly and does not run the validator.

Reordering entries can change this count even when all pair counts stay
the same. For example, B, A, A has two entries that differ from B. Moving
B to the end leaves only one entry that differs from A.

| Recorded digests for one path | Matching pairs | Conflicting pairs | Entries differing from the first |
| --- | ---: | ---: | ---: |
| A, A, A | 3 | 0 | 0 |
| A, A, B | 1 | 2 | 1 |
| B, A, A | 1 | 2 | 2 |
| A, B, A | 1 | 2 | 1 |
| A, B, C | 0 | 3 | 2 |

Zero pairs means the corpus offered no opportunity for a same-path
conflict among eligible results. Pairs can share entries and can include
real conflicts. Estimating a false-alarm rate requires separately
established clean cases.

Exit 0 means the inventory completed, including when files were excluded.
Missing required inputs or I/O errors produce exit 2.
