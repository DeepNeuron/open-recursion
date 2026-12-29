# Can an unchanged line hide a changed result?

A read hook recorded line 1 of a benchmark report. The heading stayed the
same while the count on line 2 fell from 8 to 6. Try both snapshots from
this directory with Python 3.10+ and the standard library.

```sh
python3 -I scripts/revision.py capture examples/before.txt --lines 1:1 |
  python3 -I scripts/revision.py compare - examples/after.txt
```

```json
{"file": "changed", "lines": "matched", "review_coverage": "unknown"}
```

Exit **1** is expected. Repeat with `--lines 2:2` to see the changed
count, or compare against `examples/before.txt` for an unchanged control.
Read [the guide](SKILL.md) for how to interpret these results.

## Use across two reviews

Run `capture FILE [--lines FIRST:LAST]` on the exact snapshot used for the
read. Keep its JSON output in a trusted location outside the edited tree.
At review time run `compare RECEIPT FILE` with the intended current file.
Use `-` for a receipt on standard input. The caller chooses both paths.
A receipt contains no path, source text, timestamp or reviewer identity.
Keep it private because digests and lengths can identify predictable text.

- **0** means capture succeeded or both whole-file fingerprints match.
- **1** means the file differs, regardless of the line comparison.
- **2** means usage or input error. Treat the comparison as unknown.

The helper reads the entire file even for a range. It hashes raw bytes
including line endings. Lines are one-based, inclusive and split at LF,
with the terminator retained. A final LF adds no empty line. A range must
exist at capture. At comparison it can be `matched`, `changed` or
`unavailable`. Omitting the range yields `unspecified`.

Use stable ordinary files up to 8 MiB and UTF-8 JSON receipts up to 4096
bytes. Final symlinks are rejected. Use trusted directories. The helper
does no locking, authentication or continuous monitoring. It cannot detect
a change that was reverted between samples, establish a Git commit or tell
what reached a model. Concurrent writes can invalidate a sample. For a
decision that depends on a specific revision, review and use the same
immutable snapshot.
