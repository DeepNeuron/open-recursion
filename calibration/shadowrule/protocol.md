# Step 2 · Within-result manifest consistency

PRE-8320 · 28 December 2026 · [issue 26](https://github.com/DeepNeuron/open-recursion/issues/26) · [Step 1](https://github.com/DeepNeuron/open-recursion/pull/53)

## Freeze and independence

The candidate and historical corpus are commit `62706b06469d6edac13ee187ce202e594c17bbe6`.
The previous review already established 150 eligible results, 1,865 entries
and zero within-result same-path pairs. This fact is a baseline, never a
new blind finding. Commit this plan before case generation. Freeze the
runner before opening the authored cases, and lock the cases and labels
by SHA-256 before scoring. Preserve the first run. No edits, replacement
cases, rule tuning or sample increases based on scores.

An implementation-blind author may see the public contract, input format
and quotas only. Exclude cases from #20, #35, #52 and #53. Record the
actual context separation. Shared model lineage remains correlated. If
no blind author is available, run a sealed generated panel with the same
quotas and classify the author gate as unmet. Withholding from a frozen
candidate alone cannot establish independent authorship.

## Evidence and denominators

1. Historical. Include every direct result file in the pinned tree. Require
   at least 100 eligible results and 1,000 entries, no silently dropped files,
   clean ordinary validation and a passing PR-20 diagnostic. Report natural
   exposure as VACUOUS at zero pairs. Never pool this rate with other arms.
2. Remeasured. For every recorded entry whose exact path names a tracked
   regular blob at the pin, pair its stated digest with SHA-256 of the blob
   bytes. Group all such pairs by source result. Account for every omitted
   entry. Require at least 50 source results and 100 pairs. Never read a path
   from the host as an artifact. This is a constructed comparison of real
   observations. Differences can reflect changes over time and are not
   allegations about the original record. Report any absent class as vacuous.
3. Withheld synthetic. Exactly 64 result manifests. 16 conflicting, 16 clean
   with repeats, 8 literal path variant controls, 8 clean records comprising
   four cross-result pairs with incompatible digests, 8 missing digests and
   8 malformed digests. Include flipped digests, separated repetitions,
   late conflicts, case and whitespace distinctions. At least 16 equal and
   16 unequal same-path pairs. Authors supply record labels before evaluation.
   No filenames or payloads are read from these manifests.

The unit is the result, counted once for classification. Independently
enumerate every unordered pair of entries within each eligible result.
An identical literal path with unequal digests implies a conflict. All
other eligible results are clean. Require label agreement with this oracle.
Count equal and unequal pairs separately from findings. Check exclusions
against SCHEMA and the exposure report. Require zero false positives,
zero misses, zero wrong exclusions and exact pair counts in every arm.
Malformed records must yield SCHEMA and no ARTIFACT credit. Report
denominators, never confidence intervals treating pairs as independent.

## Falsification and integration

The authored cases alone must kill each faulty classifier by a wrong
eligible result label. Substitute these eight semantics for the rule
in memory, keeping other checks unchanged.

1. Never flag.
2. Flag every duplicate path.
3. Compare only adjacent entries.
4. Examine only the first two entries.
5. Fold case before comparing paths.
6. Trim surrounding whitespace from paths.
7. Share path history across results.
8. Ignore digest differences after the first eight characters.

Require ordinary validation and the shadow candidate to agree on flagged
records, zero changes in ordered non-ARTIFACT findings versus the incumbent,
and exact exposure via the structured inventory. Check CLI and structured
replay together. Clean historical input must exit 0 in both modes. On the
mixed panel ordinary validation and replay must each exit 1, with the
historical compatibility failure and the separate planted catch visible.
A schema-only exclusion must remain binding in ordinary validation even
when replay succeeds. Reject mixed base/replay arguments with exit 2.
Confirm the pinned CI workflow invokes ordinary validation and that inputs
are unchanged. Exercise the harness against altered labels, missing cases
and incorrect verdicts. Report discrepancies, including execution errors.

## Decision

Protocol PASS requires all functional, population and mutation gates.
A valid counterexample means FAIL. Missing coverage, indeterminate labels
or execution failure means INCONCLUSIVE unless falsification is established.
Record author separation separately. Bounded panel support needs both
protocol PASS and implementation-blind construction. It grants no authority.

Natural qualification remains unestablished without a separately registered
prospective study and human adjudication. A future study would need its own
start, stop and precision requirements before collecting observations.
No new rollout record, binding change, CI override or promotion follows.
