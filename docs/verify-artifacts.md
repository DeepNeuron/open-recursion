# Check local artifact bytes

From a trusted checkout with `tools/requirements.txt` installed, point the
checker at one result and an unpacked, stable directory you control.
The result argument must name a file. A trailing `/` or `/.` is valid on
the artifact directory but causes an input error on the result file.

```sh
python tools/verify_artifacts.py results/RES-0001.yaml --artifact-root ./bundle
```

For example, a manifest path of `tables/a.csv` reads `./bundle/tables/a.csv`.
Use POSIX relative paths with no blank, dot or parent components. The tool
opens regular files under the selected directory without following symbolic
links. Use a dedicated local copy without hard links to sensitive files or
nested mounts. No downloads, archive extraction, or reproduction commands
are involved. This is an opt-in check outside validation and CI.

The JSON report lists each declaration in order, including repeated paths.
Each row reports the expected SHA-256 and, when readable, the actual digest
of the raw bytes. Status is `matches`, `mismatch`, `missing` or `unreadable`.
A refused path counts as unreadable. Extra files are ignored.

* Exit 0 requires a nonempty manifest with every entry matching.
* Exit 1 covers any failed entry or an empty manifest.
* Exit 2 means the invocation, result schema, filename, platform or root is
  unsuitable. See stderr. The checker uses the same YAML parser as validation.

A match establishes agreement with the supplied manifest only. Run
`tools/validate.py` separately for cross-record checks. Review provenance,
completeness and scientific claims separately. This command writes no
records and gives no verification or status credit.
