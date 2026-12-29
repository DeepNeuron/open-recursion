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

If your terminal cannot display the em dash, Markdown uses `--` between
fields. A declaration that would lose characters in the output encoding
appears as *Escaped* followed by a quoted Python string with ASCII escapes.
A literal backslash in an ordinary note carries no such marker. Use
`--format json` to inspect the original text including whitespace.

## Which versions of the plan and hypothesis are linked?

The analysis plan can change while a verification still matches the result.
The result names a preregistration by ID. Its digest does not cover the
contents of the linked files.

For each available link, compare the displayed SHA-256 with
`python tools/validate.py --digest FILE` on the version you expected.
JSON uses `preregistration.digest` and `hypothesis.digest`. The report also
shows the plan's declared `risk_class` and the hypothesis's `status`.
Check status separately because record digests exclude it. Missing or
invalid links have no digest. These fields describe the supplied snapshot
and cannot establish which versions were used in the experiment.

## Declared deviations from the plan

A link to a pre-registration does not establish when it was written. For
example, a result might disclose that its plan was recorded after data
collection. The trail shows the author's declarations even if the plan
itself is missing. It makes no judgment about the timing.

For an available result, JSON preserves `result.deviations_from_prereg` in
order, including repeated entries. Markdown folds whitespace for display
and flags blank entries. “No deviations declared” means the author supplied
an empty list. An unreadable or missing result makes no such declaration.

## Why was the result retracted?

For a readable result marked `retracted`, Markdown shows the recorded
reason beside the result, even if there are no verifications. JSON preserves
the original text in `result.retraction_reason`. Other statuses omit this
field from the report. A historical pin matches the content with that
field removed. It gives no evidence for the explanation itself.

## Which model versions do the records name?

```sh
python tools/evidence_trail.py RES-0001 --include-model-versions --format json
```

The option adds `record_model_version` to each result, preregistration,
hypothesis or direct verification that supplies `provenance.model_version`.
Markdown shows the version beside that record. A blank value appears as
*Blank entry*. A missing field stays absent. JSON preserves the original
string.

A human verifier might ask a model to draft the verification record.
The version belongs to the record’s provenance. It cannot establish which
model ran the experiment, who checked it or whether a review was independent.
Version strings are self-reported and may contain local identifiers. Check
them before sharing. The default output omits them. Neither mode includes
provenance notes or session links.

## What did each verifier check?

A reviewer might confirm the reported mean while leaving the variance
unchecked. Both formats show the declared verifier ID and keep optional
`findings` and `not_checked` notes with that verification. The same ID
can appear more than once. The report does not authenticate it.

The verifier may have checked the result while someone else wrote the
verification record. Both formats show the record author (`record_author`
in JSON, from `provenance.author`) and include `requested_by` and
`drafted_with` when supplied. An explicit empty list displays as *Empty
list*. An omitted list stays absent. These roles alone cannot establish
independence. The report omits provenance notes and session details.

Each verification also shows its own record date (`record_date` in JSON,
from `provenance.date`) and `limitation_origin`. The date describes the
record and may differ from the day the check ran. The limitation declaration
belongs to that record. For example, `unknown` and `none-known` remain
distinct. Neither field changes the pin status or the declared outcome.

Two verifiers can both declare `cross-provider-model`. One might report
a shared teacher while the other knows little about model lineage. Read
the justification beside each class. JSON keeps the class in
`declared_independence` and the verifier's explanation in
`independence_justification`. Both are declarations.

JSON preserves each supplied note as written. Markdown quotes it on one
line and marks a blank entry. An omitted note stays absent. Silence about
a check leaves its scope unknown.

### Did the verifier see earlier answers?

A verifier can write new code, reuse the original table and see the
original scores before running the code. Compare the method, inputs
and prior outputs separately. Model lineage describes a different
relationship. A verifier may report learning from the author's model
even when their providers differ.

JSON keeps each declared `independence.lineage` and
`independence.procedure` object as `lineage` and `procedure` on that
verification. Markdown labels their fields separately. Only a
reproduction can supply a procedure. An explicit `unknown` stays visible
and an omitted section stays absent. These declarations carry no extra
credit. See the [example](../verifications/README.md#describing-a-verification).

## Which evidence did the verifier cite?

A reproduction cites a log digest, a CI run or both. Compare these
references when several verifications confirm the same result. Two
records can cite the same log. Different digests alone cannot establish
that the work was independent.

JSON keeps each verification's `evidence` object, including any
`log_sha256`, `ci_run` and `notes`. The log digest identifies the declared
log bytes. The separate `target_sha256` pins the result that was checked.
Markdown displays the supplied evidence fields as text. The report
does not fetch logs, follow URLs or check the contents of a CI run.

## Reading a verification pin

A confirmation and a dispute can name the same result ID but refer to
different versions. Compare **Target SHA-256** under each verification
(JSON `target_sha256`) with **Result SHA-256** beside the current result
(JSON `result.digest`). Both refer to parsed record content. Markdown
omits the target digest for an unpinned verification.

If the result is missing or invalid, the command still lists readable
verifications that name the requested ID and exits 1. It leaves the
result digest, plan and hypothesis unavailable. Compare the recorded
targets with each other. Two `target-unavailable` labels alone cannot
tell you whether the verifiers pinned the same content. Mixed outcomes
describe all declarations for that ID.

For a readable result both formats use the validator's four labels.
The report adds `target-unavailable` for a supplied pin it cannot compare.

| Pin | Meaning |
| --- | --- |
| `unpinned` | The verification gives no target digest. |
| `target-unavailable` | A digest is recorded, but the result is missing or invalid. |
| `matches` | The digest agrees with the current record, including any retraction reason. |
| `historical` | On a retracted result only, the digest agrees after removing just the retraction reason. |
| `stale` | The digest differs in another way, such as a changed summary. |

Top-level status is always outside the digest. Historical pins remain visible
without supporting the current record or triggering a stale-pin violation.
A later edit to the reason makes a pin covering that reason stale. A digest
comparison alone cannot establish when someone performed the check.

## Worked example (synthetic)

The end-to-end fixture in `tests/test_evidence_trail.py` follows
`RES-0001 → PRE-0001 → H-0001` in a temporary copy. All three records are
synthetic, including the hypothesis that shares the founding record's ID.
The fixture reports one confirming reproduction with a matching pin, one disputing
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
an I/O error. If this checkout’s schemas accept a record that lacks a field
the report needs or gives it an incompatible type, the command names the
record and field on stderr and exits 2 without a report in either format.
For example, only an explicit empty list declares no deviations. Keep using
`tools/validate.py` for governance checks.
