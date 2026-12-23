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

Zero pairs means the corpus offered no opportunity for a same-path
conflict among eligible results. Pairs can share entries and can include
real conflicts. Estimating a false-alarm rate requires separately
established clean cases.

Exit 0 means the inventory completed, including when files were excluded.
Missing required inputs or I/O errors produce exit 2.
