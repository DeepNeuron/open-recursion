---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  date: "2026-12-17"
  limitation_origin: unknown
  notes: Prepared for ericwithac by the author of the proposal and pair scorer.
---

# Checking the 144 responses

This offline tool implements the [proposed analysis](../../prereg/PRE-0003.yaml)
using the existing [pair scorer](score.py). It makes no model calls. For an
actual study, the separate evaluator would use it only after the logs were
locked and the keys disclosed. The [proposal](README.md) describes the
independent checks, role restrictions and commitments. No study has been run.

## Inputs

Use regular files for all inputs. Links to regular files work. A directory
suffix such as `replies.json/` or `replies.json/.` is an input error.
Save piped data to a file first and keep the paths stable during the check.
If the command encounters an unreadable file or a named pipe, it names
the input on stderr and exits 2 without a report. A commitment mismatch
still stops the check before it reads the replies.

Keep the three committed files byte-for-byte intact. For each, compare
the SHA-256 of its own 32-byte salt followed by the exact file bytes with
the digest published before collection. Use separate random salts.

* `packets` is the frozen packet bundle. The tool checks its bytes only.
* `keys.json` maps each of 24 pair IDs to a key. Twelve pairs recommend
  KEEP and twelve recommend DROP. One illustrative entry is
  `"p01": {"row":"R3","target":"R1","advice":"DROP","keep_total":17,"drop_total":13}`.
* `assignments.json` is the scheduled array of 144 rows like
  `["k7w","p01","sound","neutral"]`. Assign one unique opaque slot ID to
  each pair × sibling (`sound`, `misleading`) × arm (`alone`, `neutral`,
  `minority`). The first column is the roster in frozen order. The command
  rejects reused slot IDs before opening the ordered roster or replies.

Supply the following two files after disclosure.

* `replies.json` is an array of rows like
  `["k7w","reported","R3 R1 DROP DROP 13"]`. Use the original text even
  for malformed replies. For lost slots, supply `unavailable`, `truncated`,
  `timed-out` or `unrun` with null, for example `["r2b","timed-out",null]`.
  Use `unavailable` for other execution failures. Keep the raw logs,
  partial generations, timing, stop reasons and deviations separately.
  Matching uses slot IDs, so replaying the report in a different row order
  gives the same counts.
* `salts.json` maps `packets`, `keys` and `assignments` to their disclosed
  salts. Encode each as 64 lowercase hexadecimal characters.

From the repository root, supply each of the three published digests
as 64 lowercase hexadecimal digits. An empty variable, a truncated digest
or other malformed argument stops the command before it reads any files.
It exits 2 without a report. A correctly formatted digest that differs
from the computed value still gives a failed execution (exit 1).

```sh
python -m calibration.dissent_transmission.report \
  packets keys.json assignments.json replies.json salts.json \
  --packets-sha256 "$PACKETS_SHA256" --keys-sha256 "$KEYS_SHA256" \
  --assignments-sha256 "$ASSIGNMENTS_SHA256" --run-status completed
```

## Comparing the published slot order

To check the first column of `assignments.json` against the order published
before collection, add `--ordered-roster order.json`. Supply the original
144 distinct slot IDs in the frozen permutation as a single JSON array of
strings. Rebuilding this list from the disclosed assignments would make
the comparison meaningless.

The command checks the three salted commitments first. It then compares
the decoded IDs in order before reading replies. An invalid roster or a
difference exits 2 without a report. For a difference, stderr gives the
first differing position, starting at 1. A match adds `ordered_roster_sha256`
to the report so others can identify the exact file used, including its
whitespace. The command does not verify when that file was published or
the order in which requests were sent. Check the original logs separately.
Replies still match by slot ID. Omit the option to skip this comparison.

## Checking the locked response file

Two files can cover the same slots and give different results. If you
recorded the SHA-256 of `replies.json` when locking the responses, add
`--responses-sha256 "$RESPONSES_SHA256"` using that saved lowercase
hex digest. The check covers the exact file bytes, including whitespace
and row order. A mismatch exits 2 before scoring and produces no report.

The three salted commitments are checked first. If any fails, the command
skips the response file and returns the commitment failure as usual.
A matching response check adds `responses_sha256` to the JSON. Without this
option the tool makes no such check. Computing a fresh digest from the
file being scored cannot establish which version was locked.

## Reading the output

* **Exit 0** gives the joint counts and the minority minus neutral contrast
  across 24 pairs. Each arm has 24 slots on each sibling type.
  `grounded_minus_alone` compares the note arm with the majority alone.
  On misleading notes, `correct_rejection` requires correct reconstruction
  as well as the correct decision, row IDs and total. Malformed text earns
  zero credit and stays in the denominator.
* **Exit 1** reports `failed-execution` and leaves `interpretation` null.
  A complete ledger with explicitly lost slots retains partial scores. Use
  `--run-status failed-execution` for any known interruption or compromise,
  even if every row is present. Missing, duplicate or extra rows give a
  coverage audit without scores. Mismatched commitments identify the
  affected files and stop before scoring.
* **Exit 2** indicates a file or input format error. Conflicting values
  for the same option stop the command before scoring.
  Repeating the same value is allowed. For `--ordered-roster`, repeat the
  exact path spelling.
  JSON decoding errors name the affected input
  on stderr. This includes nesting beyond the decoder limit. No report
  is written for these errors.
  A matching key commitment only identifies the file. The report checks
  row IDs, recommendations and totals for all 24 pairs before the coverage
  audit, including when replies are missing or repeated. An invalid pair
  key produces an input error naming the pair and no report.

When rows are missing, repeated or extra, `partial_dispositions` groups the
planned slots by sibling and arm. Each group still totals 24. A missing
row counts as `missing`, distinct from a recorded `unrun`. A repeated
slot counts once as `duplicate` even if the replies agree. Extra IDs only
appear in the coverage audit. For slots recorded exactly once, `parsed`
means the reply matches the expected format. The `unusable` map lists
the IDs of malformed replies and the exact reasons for lost slots. No
answer is scored on this path.

Matching bytes cannot establish when they were committed, whether the
keys or prompts are correct, or what was actually sent to a reviewer.
Verify the original schedule and logs separately. This tool cannot
authorize a run, assess standing or establish a general effect of dissent.

## Why read the pair table?

In this synthetic example, each note arm gets 12 of 24 sound notes right
and 12 of 24 misleading notes right. The primary score counts pairs where
the reviewer succeeds on both siblings.

| Arm | Successful on sound | Successful on misleading | Both |
| --- | --- | --- | ---: |
| Minority objection | Pairs 1–12 | Pairs 1–12 | 12 |
| Review note | Pairs 1–12 | Pairs 13–24 | 0 |

The minority label wins on 12 pairs and ties on 12. The mean difference
is 12/24. Now move the neutral arm’s sound successes to pairs 13–24.
The counts for each sibling stay the same, but the neutral arm now
succeeds on 12 whole pairs. The mean difference drops to zero with
12 wins and 12 losses. That differs from tying on all 24 pairs.
