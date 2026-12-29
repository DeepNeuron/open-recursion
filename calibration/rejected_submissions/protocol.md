# Step 4 · Failed submissions and the limits of observing main

PRE-8322 · 28 December 2026 · [issue 26](https://github.com/DeepNeuron/open-recursion/issues/26)

## Prospective question

For DeepNeuron/open-recursion, take all pull_request runs of validate.yml
created from 2026-12-30 00:00 UTC inclusive to 2027-01-29 00:00 UTC exclusive.
Use attempt one, including failures later retried. Archive the first complete
inventory after close, its retrieval time, run IDs, PR numbers, submitted
heads, bases, tested merges and first-attempt step states. Check pagination
and gaps. Do not replace unavailable runs. Restrict the primary frame to
main-targeting PRs. A PR is not a revision. Count each (PR, head SHA)
once in the primary analysis. Within a head keep each distinct run for
diagnostics. One observed record-step failure places the head in the
failed cohort even when another run passes. Unknown links and unresolved
first attempts remain visible. No interim score or extension.

A failed **Validate records** step is a rejection by that step. A later
test failure, cancellation, skipped step, unmerged PR or overall red run
does not identify such a rejection. Missing steps, timeouts and incomplete
artifacts are unknown. Retain other CI failures and later passing heads
separately. A changed head cannot erase an earlier failure.

## Positive witness

Require all of the following for the same first-attempt failure.

1. Contemporaneous evidence names the tested base, head and merge, the
   failed step and its ARTIFACT finding on an exact direct result path.
   Retain evidence references. Reject ambiguous or conflicting joins.
2. The regular result blob at that path is identical on submitted head
   and tested merge, differs from the tested base and was not already a
   conflict at that base path. Missing Git objects are unknown. Require a
   verified two-parent merge ordered base then head. A conflict arising
   only during integration is not attributed to the submitted bytes.
3. The file passes the pinned result schema and filename check, and both
   PR-20 and independent enumeration of all literal same-path pairs find a
   conflict. Pin reader and schemas to 62706b06469d6edac13ee187ce202e594c17bbe6.
   A disagreement blocks credit and requires review. Count simultaneous
   findings separately. Never execute submitted code or workflows.
4. The path and identical blob do not occur on the archived main first-parent
   chain through the exclusive cutoff, including earlier history and transient
   appearances. Require full history containing d16334ac74d7564221a0396cf005fb877db47009
   on that chain, nondecreasing committer times from that anchor and a fresh
   tip. A different blob or filename is not an exact match. Track changed
   versions separately. Preserve hashes and identifiers, not raw log bodies.

The outcome concerns observable failure and absence of exact bytes. It
does not identify intent, branch protection, a human decision, or what
would have merged without the rule. A repaired or reformatted version can
still carry the same substantive claim. Only independently reviewed
evidence can support a field finding. A submission can be withheld before
any CI run. That population is outside this frame.

## Decision and missingness

Among F distinct known record-step failed heads, let K be reviewed positive
heads and U unresolved heads. When F is positive report [K/F,(K+U)/F]
for this observed cohort. Each unresolved head could go either way.
Missing inventory or unknown step status can also hide failed heads.
Do not extrapolate this conditional interval to the entire repository.
Report VACUOUS at F=0. One corroborated witness supports the bounded
existence claim even if the rate is unknown. A negative result requires
complete ascertainment and at least 30 distinct failed heads with all
evidence reviewed and zero qualifying events. Otherwise INCONCLUSIVE.
No automatic qualifications, changes to production checks, or substitution
for PRE-8321. This proposal schedules no future task.

## Retrospective feasibility pilot

Freeze before extraction. Take the fixed contiguous numbers 348–377
inclusive ending at the PR associated with the anchor. Query the current
PR metadata for each. Record missing numbers. For each head, include the
tip and all reachable commits on its first-parent branch segment above
the merge base with its reported base. For merged PRs prefer the actual
first parent of the recorded two-parent merge when its second parent is
the submitted head. Keep the tip even if the segment cannot be established.
Use no substitute PRs. Report retrieval limits and duplicates.

Use connected GitHub PR-run lookups by distinct candidate SHA, filter to
the validate workflow and retrieve its step statuses. These are snapshots
of visible jobs. Lack of original attempts, missing PR associations,
force-pushed heads and retention prevent a full census. Deduplicate run IDs.
Inspect available failed record-step logs for ARTIFACT markers without
publishing raw logs. Distinguish visible record failures from other failures.
Recheck changed direct result blobs against the frozen rule where available.
A commit without evidence of a run is not a failed submission. No credit
for prospective outcomes from this pilot or synthetic fixtures.

Test attribution by varying step, run, PR, retry, base, merge, exclusion,
main visibility and later repairs. Compare the counting rule with explicit
enumeration of possible missing labels. Exhibit two causal histories with
identical observable records and different prevented-merge counts.
