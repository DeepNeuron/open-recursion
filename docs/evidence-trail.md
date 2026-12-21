# Inspect a result's evidence trail

From the checkout, install `tools/requirements.txt` and run:

```sh
python tools/evidence_trail.py RES-0001
python tools/evidence_trail.py RES-0001 --format json
```

Use `--root PATH` for another local record tree using this checkout's schemas.
Markdown links are relative to that tree. The report lists the recorded result
status and outcome, the preregistration and hypothesis, and direct verification
records in filename order. Both formats show each verification’s `checked`
list beside its outcome: confirming provenance does not confirm semantic
correctness. The report does not inspect reviews of the preregistration or
hypothesis, open referenced artifacts, or execute reproduction commands.

## Reading a verification pin

Markdown and JSON use the same four labels as the validator's comparison.

| Pin | Meaning |
| --- | --- |
| `unpinned` | The verification gives no target digest. |
| `matches` | The digest agrees with the current record, including any retraction reason. |
| `historical` | On a retracted result only, the digest agrees after removing just the retraction reason. |
| `stale` | The digest differs in another way, such as a changed summary. |

Top-level status is always outside the digest. Historical pins remain visible
without supporting the current record or triggering a stale-pin violation.
A later edit to the reason makes a pin covering that reason stale. A digest
comparison alone cannot establish when someone performed the check.

## Worked example (synthetic)

The end-to-end fixture in `tests/test_evidence_trail.py` follows
`RES-0001 → PRE-0001 → H-0001`, using the public founding hypothesis as a
link target only. It does not assert any result about that hypothesis. The
fixture reports one confirming reproduction with a matching pin, one disputing
reproduction with a stale pin, and one partial reproduction without a pin.
It retains all three and flags the mixed recorded outcomes, leaving the reader
to inspect the checked aspects, methods, and pins rather than treating the report as a vote.

```sh
python -m pytest tests/test_evidence_trail.py -q
```

The pin comparison uses the validator's canonical record digest, which
excludes top-level status. A matching pin does not verify artifact bytes or
authenticate the reviewer. An independence class is a recorded declaration.
Missing or invalid records appear under gaps; the scan can encounter an invalid
verification whose intended target cannot be determined. The report cannot
detect unrecorded evidence or determine which claim is true.

When reviewing a partial checkout, look for `Missing verifications/` under
gaps. A readable empty directory produces no such gap. If the directory
disappears after the tool sees its name, the listing fails. A failed
listing or broken directory link exits 2 with an error on stderr and no
report.

Keep the snapshot stable throughout the scan. The command compares the
verification directory’s identity and modification time before listing it
and after reading the reviews. An observed change stops the report with
exit 2. For example, a dispute added after the listing could otherwise go
unreported. This check can miss changes within one timestamp interval
and edits to existing files. It cannot establish that separate files
came from the same snapshot.

The result, preregistration and hypothesis must have the exact filenames
shown in the report. If the only copy is `results/res-0001.yaml`, the
report lists both gaps, even on a case-insensitive filesystem.

- `Skipped results/res-0001.yaml (expected RES-0001.yaml)`
- `Missing results/RES-0001.yaml`

The scan also names copies with a `.yml` extension, such as `RES-0001.yml`.
It reads only the exact `.yaml` filename. When both spellings exist,
the skipped copy still appears under gaps. A matching pin applies only
to the record read.
Check the original archive for conflicting copies if your
filesystem can store only one spelling. The command needs permission to
list the checkout root and the record directories it visits.

Directory names also count. If one review is in `verifications/` and
another is in `Verifications/`, the report reads only the first directory
and lists the skipped spelling under gaps. It cannot tell whether the
skipped directory contains a dispute. Check that directory before drawing
conclusions from the listed reviews.

Only `VER-NNNN.yaml` entries are read as reviews. The scan skips the
optional `README.md` file or a link to a regular file with that name.
A directory named `README.md` produces a gap. The scan does not descend
into it. If the metadata check fails, the command exits 2.

Other names appear under gaps, including a review saved with a `.yml`
extension. Unexpected names use percent encoding for special characters
so each gap stays on one line.

A verification must target the exact result ID. A YAML block such as
`target: |` can retain a final newline, making the target `"RES-0001\n"`.
If removing surrounding whitespace would yield the requested ID, both
formats name the skipped file under gaps. Its outcome and pin stay out
of the report. Check the original record before interpreting the omission.
When writing a new review, use `target: RES-0001` or a block with `|-`.

Exit 0 means the requested result was readable, not that the trail is complete.
Exit 1 means the result was missing or invalid. Exit 2 means invalid input or
an I/O error. Keep using `tools/validate.py` for governance checks.
