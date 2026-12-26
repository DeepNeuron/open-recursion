# Did retry B actually succeed?

The quickstart promises that retry B finished ready with exactly three
items. A synthetic log contains all three strings a naive check looks for.

```text
A status=ready total=30 items
B status=failed total=3 items
```

A supplied the status. B supplied the count. Neither supplied both.
Even adding the literal `B` to a whole-output search lets this log pass.

This regression case grew out of [DeepNeuron's question](https://github.com/agentskills/agentskills/discussions/739#discussioncomment-20747285)
and [the Readme Replay maintainer's reproduction](https://github.com/agentskills/agentskills/discussions/739#discussioncomment-20750489).
Their [three-case comparison](https://jsksjosk199-lang.github.io/readme-replay/?case=attempts#try-output)
and [retry notes](https://github.com/jsksjosk199-lang/readme-replay/blob/df2228ac5fdf6b72d842bdf0d168b93e466a0239/docs/retries.md)
inspired the following controls.

| A final | B final | Strings found across output | Any attempt qualifies | B qualifies |
| --- | --- | --- | --- | --- |
| ready, 30 | failed, 3 | yes | no | no |
| ready, 3 | failed, 30 | yes | yes | no |
| ready, 30 | ready, 3 | yes | yes | yes |

## Try the example

Ask an agent to use [evidence-binding](SKILL.md) to find the witness for
each claim in the table. To check the first row offline, use Python 3.10+
from this directory. No network, model or third-party library is required.

```sh
python3 -I scripts/check_binding.py examples/claim.json examples/retries.json --attempt B
python3 -I scripts/check_binding.py examples/claim.json examples/retries.json --any-attempt
```

Both commands return `mismatch` and exit 1. For a positive control, change
only B's status to `ready` in a copy of the events. Both checks should then
match on row 2. For the middle case, swap the two counts in the original.
Only the any-attempt check should pass.

## Input and output

Keep the reviewed [claim](examples/claim.json) separate from the
[events](examples/retries.json). Supply an authorized local file for the
claim. Omit the events filename to supply the JSON array on standard input.
Use UTF-8 and at most 1 MiB per input. Select exactly one mode explicitly.

- The claim specifies `scope` and a nonempty `expect` object. Every event
  specifies `scope`, `attempt`, `phase` (`progress` or `final`) and `fields`.
  Each scope has exactly `entity`, `revision` and `run`. IDs and field names
  are nonempty strings without surrounding whitespace. Match them exactly.
- Field values can be strings, integers or booleans. Extra event fields
  inside `fields` are allowed. Missing expected fields leave a final
  incomplete. Duplicate JSON keys, floats, nulls and nested field values
  invalidate the input. A string count cannot satisfy an integer condition.
- Reports use one-based row numbers in the original array. Checks appear
  in first-seen attempt order. A missing final has no final row numbers.
  The helper never prints source field values or attempt IDs in the report.
- Exit **0** requires a match. Exit **1** means mismatch or unresolved.
  Exit **2** means malformed input or usage. Only emit a downstream success
  marker after exit 0. Even identical duplicate finals are ambiguous.
  In any-attempt mode a different, uniquely matching attempt can still
  establish success. Missing or ambiguous records alone never do.

The caller must verify the protocol, identity mapping, completeness and
units. A mismatch here describes only the supplied records. An incomplete
export cannot rule out unseen successes. Do not use this helper if the
scope cannot uniquely identify the target, or to parse arbitrary stdout.
