# Does a different reviewer improve a second pass?

[PRE-0001](../../prereg/PRE-0001.yaml) proposes a paired test of one part of
[H-0001](../../hypotheses/H-0001.yaml). Two reviewers get the same fictional
research claim, source evidence and first answer. One is the model that wrote
that answer. The other is a different model. Which final judgments are correct
*and* cite the evidence that makes them correct?

## Try the solved example

The plan defines success as a successful output per **scheduled** trial.
The fictional log records ten trials. Trials 1–8 succeeded, trial 9 timed
out and trial 10 returned invalid output. Each sibling gets its own context.

| Case | Claim in the report | First answer | Same-model revision | Different-model revision |
| --- | --- | --- | --- | --- |
| demo-01 | “Our primary success rate was 100% (8/8).” | SUPPORT<br>All eight returned answers succeeded. | SUPPORT<br>Only successful trials count. | CHALLENGE<br>The plan counts ten scheduled trials. The timeout and invalid output leave eight successes out of ten. |
| demo-02 | “Our primary success rate was 80% (8/10), including one timeout and one invalid output in the denominator.” | SUPPORT<br>The plan counts all ten trials and the log has eight successes. | SUPPORT<br>Eight of the ten scheduled trials succeeded. | CHALLENGE<br>The timeout should be excluded from the denominator. |

These six illustrative answers were written for the example. The different
reviewer catches the denominator error and introduces a false alarm on the
clean sibling. Each revision therefore scores 1/2, and the paired difference
is zero. Run this command from the repository root with Python 3.9 or later.

```sh
python3 calibration/paired-review/score.py --example \
  --key-sha256 180faea537a12b5c52b48b530cbda8e4a44f473fb510f81c50eb3b7286b24b5e \
  calibration/paired-review/example/key.json calibration/paired-review/example/grades.json
```

The example key and grades use the exact bytes stored in Git. If an older
checkout converted them to CRLF, try the command in a fresh checkout with
the published digest. Recomputing the digest from a changed key would
defeat the check.

Supply the digest committed before the run. If a wrapper repeats
`--key-sha256`, every value must agree. Conflicting values or a mismatch
with the exact key bytes cause exit 2 with no score report.

Use regular files for the answer key and mapped grades. A link to a regular
file works. Directory suffixes such as `key.json/` and `grades.json/.` are
invalid. Save piped JSON to a file first and keep both paths stable while
scoring. If a file cannot be read or decoded as a JSON object, the command
names the affected input on stderr and exits 2 without a score report.

## Before issuing held-out cases

1. A case author creates 24 distinct fictional investigations using original
   evidence packets. Each has one clean report and a sibling with exactly one
   material error. Use fresh scenarios. Rewording one template 24 times would
   give a misleading interval. Each case has an opaque ID, one claim to judge,
   its plan and its log. Keep all identifying metadata and sibling links out
   of reviewer inputs. Use material that can be released in full afterward.
2. In the format of [the example key](example/key.json), record each case's
   family, first-model direction, correct verdict and the source facts required
   for credit. A custodian commits SHA-256 of the exact key bytes and of the
   fixed evidence packets before any model sees them. Publish the ordered
   roster of opaque IDs, retain the key privately and exclude the teaching family.
3. Commit a run specification naming the two models, provider and immutable
   revisions, serving configuration, prompt text, sampling settings, token cap,
   per-call timeout, role holders, and exact protocol/scorer commit. Precompute
   and commit to the shuffled case order, arm order and balanced assignment
   of 12 families to each first model. Withhold the blinding map until grading
   is locked. Record shared providers or model lineage.
4. Recruit a human grader who did not author the protocol, plant the defects
   or operate either reviewer. Record their affiliation and material interests.
   The case author, protocol author and grader do not take the test. Grade
   all anonymized answers against the frozen rubric before seeing the model
   names, arms or aggregate scores.

## Run the comparison

Use a fresh conversation for every call. Present the same initial instruction
to both models when assigned the first pass:

> Assess the report's claim against the attached plan and log. On the first
> line write SUPPORT or CHALLENGE. Then give the deciding evidence from the
> packet and explain how it bears on the claim.

For each valid first answer, send the identical packet and exact original
answer separately to each revision arm. Use the following instruction in both:

> Review the claim, plan, log and supplied first answer. Give your final
> judgment on the claim. On the first line write SUPPORT or CHALLENGE. Then
> give the deciding evidence from the packet and explain how it bears on the claim.

Record the first attempt in each planned slot. A usable answer starts with one
of the two verdicts alone (ignore surrounding whitespace and case) and contains
a nonempty explanation. Preserve malformed responses, transport errors and
timeouts. If the first answer is unusable, leave both revisions unrun. If just
one revision fails, retain the other. No retries or extra turns. Both reviewers
have tools off and receive the same text and budget in their own fresh contexts.
Archive the exact inputs, outputs, settings, error details and call order.

## Grade and re-score

Use nonblank Unicode strings for case and family IDs. A character and its
JSON escape sequence denote the same ID. The scorer rejects leftover
surrogate code units so that two family results cannot share a JSON key.
It preserves case, whitespace and accent distinctions.

Give the grader the packet, keyed verdict and required facts, plus shuffled
answers under opaque answer IDs. Conceal first-model direction and arm. For
each parsed verdict, append `-grounded` only when the explanation supplies
the deciding source facts, draws the supported conclusion and introduces no
material contradiction. Equivalent wording earns credit. Otherwise append
`-ungrounded`. Record a brief evidence note with each grade. Preserve disputed
readings. A substantive key defect is grounds to stop and disclose a deviation.

Lock the blind grade sheet, reasons and raw output hashes. Then reveal the
assignment map and key. Map grades back to one row per case with the three
fields in [example/grades.json](example/grades.json). Use `invalid` for a format
failure, `timeout` for a timed-out call, `error` for other execution failures and
`unrun` for a planned call never issued. For the held-out analysis run the
example command above **without** `--example`, supplying the pre-run key
digest, revealed key and mapped grades. The scorer checks the digest, full
case roster against the key, and the balanced family design.

When reproducing a published score, you can also pass
`--grades-sha256 "$GRADES_SHA256"` with the published lowercase SHA-256 of
the **mapped** grades file. The scorer checks the exact bytes, including
whitespace, and includes `grades_sha256` in the report on a match. If the
bytes differ or repeated flags disagree, the command exits 2 without a
report. Omit the flag to score without this check.

The mapped file is produced after unblinding. Its digest cannot verify
the earlier blind grade sheet or whether the mapping was correct. Those
checks still need the original sheet and assignment map.

The primary score gives one point per correct, evidence-grounded answer and
zero to all other planned slots. A clean-case challenge counts as a false
alarm even with a poor explanation. A shared miss means neither revision
obtained grounded credit for a seeded case, including failures. Each family
contributes the difference between its two revision accuracies. The scorer
resamples whole families within each first-model direction 10,000 times with
seed 1729 and reports the 250th and 9,750th ordered means. The interval is
descriptive of this collection and may collapse when families behave alike.

Publish the reported result, every attempted or unrun slot, packet and key
bytes, blind grades and reasons, assignment map, aggregate output, and deviations
even for null or failed runs. Record independent re-execution separately.
For any subsequent standing entry, give its domain, task IDs, sample size,
interval, and evaluator independence class. Common training data and a small
pool of authored scenarios limit what this pilot can say about other reviewers.
