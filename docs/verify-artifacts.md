# Check local artifact bytes

From a trusted checkout with `tools/requirements.txt` installed, point the
checker at one result and an unpacked, stable directory you control.
The result argument must name a file. A trailing `/` or `/.` is valid on
the artifact directory but causes an input error on the result file.

```sh
python tools/verify_artifacts.py results/RES-0001.yaml --artifact-root ./bundle
```

Use `--artifact-root .` to select the current directory explicitly. An
empty value or conflicting `--artifact-root` arguments cause exit 2
without a JSON report, including when using `--url-prefix`.

For example, a manifest path of `tables/a.csv` reads `./bundle/tables/a.csv`.
Use POSIX relative paths with no blank, dot or parent components. The tool
opens regular files under the selected directory without following symbolic
links. Use a dedicated local copy without hard links to sensitive files or
nested mounts. No downloads, archive extraction, or reproduction commands
are involved. This is an opt-in check outside validation and CI.

The result filename must match the record ID plus `.yaml` both on disk
and on the command line. The checker lists the result's parent directory
to verify that spelling, so it needs permission to read that directory.

Every directory and filename inside the bundle must match the spelling
listed on disk. If only `Proofs/Summary.csv` exists, `proofs/Summary.csv`
and `Proofs/summary.csv` are both `missing`, even on a case-insensitive
filesystem. This also applies to different Unicode spellings. The checker
lists each directory it visits once per run. Keep the bundle unchanged
until the command finishes.

For nested paths the checker opens each child relative to the current
directory, then releases the previous directory handle. It keeps the bundle
root open for later rows. Deeper paths need no extra open handles per level.

## When a manifest uses HTTPS URLs

If you already have a local copy of the files, use `--url-prefix` to
identify the exact URL directory that corresponds to your artifact root.
For example, given `https://example.org/releases/v1/tables/a.csv` in the
manifest and `./bundle/tables/a.csv` on disk, run

```sh
python tools/verify_artifacts.py results/RES-0001.yaml --artifact-root ./bundle \
  --url-prefix 'https://example.org/releases/v1/'
```

Include the trailing slash and any pinned revision in the prefix. Matching
is literal and case-sensitive. If a wrapper repeats `--url-prefix`, the
values must match exactly or the command exits 2 without a report.

The checker strips just that prefix and applies the same local file checks
to the remaining path. It preserves subdirectories and never decodes
percent escapes. Unmatched URLs, queries and fragments are unreadable.
Without this option HTTPS URLs stay unreadable. Relative paths work as
before.

Mapped rows keep the original URL in `path` and show the attempted relative
path in `local_path`. The checker cannot tell where the local copy came from
or whether the server ever served those bytes.

If a mapped URL and a relative path require different digests for one
local file, the report includes `mapping_conflicts`. For example, suppose
entries 0 and 2 name `tables/a.csv` directly and entry 1 uses its URL.
If any of the three digests differ, the report includes this group even
when the file is missing.

```json
{"local_path": "tables/a.csv", "artifact_indices": [0, 1, 2]}
```

The indices count from zero in the original manifest. Check the chosen
prefix and the declarations before replacing the file. A single file
cannot satisfy both digests. The checker omits this field when there
is no mapping conflict. Repeats of just one spelling are still checked
row by row. The validator's `ARTIFACT` rule compares literal paths.

## Reading the report

The JSON report lists each declaration in order, including repeated paths.
Each row reports the expected SHA-256 and, when readable, the actual digest
of the raw bytes. Status is `matches`, `mismatch`, `missing` or `unreadable`.
A refused path counts as unreadable. Extra files are ignored.

Within one run, the checker reuses the first successful digest for each
exact local path. If a URL maps to `sub/data` and another row lists
`sub/data` directly, both rows compare their own expected values with
the same digest. A failed read leaves later rows free to retry. Keep the
bundle stable throughout the check. The checker takes no snapshot.

* Exit 0 requires a nonempty manifest with every entry matching.
* Exit 1 covers any failed entry or an empty manifest.
* Exit 2 means the invocation, URL prefix, result schema, filename, platform
  or root is unsuitable. See stderr. The checker uses the same YAML parser
  as validation.

A match establishes agreement with the supplied manifest only. Run
`tools/validate.py` separately for cross-record checks. Review provenance,
completeness and scientific claims separately. This command writes no
records and gives no verification or status credit.
