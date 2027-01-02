---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-002 — The Geometry of Evidential Completeness

A receipt should show a $5 fee, a $5 discount and a $100 total. A test
that checks only the total catches either omission in isolation. Omit
both and the test goes green.

[REPLIT-001](https://github.com/DeepNeuron/open-recursion/pull/508)
asked whether every required check has current evidence. Here we ask a
question **before choosing the checks**. Could a wrong result satisfy
all of them? This is a worked example for the review step in Replit's
[Change Contract](https://github.com/replit/agent-skills/blob/669f943ba52f303be5f3ceda5470ca9da12b444b/skills/change-contract/SKILL.md).
It runs independently of that PR or any agent.

## Try to break the check

[receipts.py](receipts.py) projects these synthetic public outputs onto
each subset of the three fields. A dash means the line was omitted
(encoded as zero for these fixed nonzero amounts). Amounts are in cents.

| Case | Fee | Discount | Total |
| --- | ---: | ---: | ---: |
| Correct | 500 | -500 | 10000 |
| A, missing fee | — | -500 | 9500 |
| B, missing discount | 500 | — | 10500 |
| AB, both missing | — | — | 10000 |
| Incorrect arithmetic | 500 | -500 | 9999 |
| Missing fee, unchanged total | — | -500 | 10000 |
| Missing discount, unchanged total | 500 | — | 10000 |

- First three rows alone: the total distinguishes the correct receipt.
- First four rows: any two fields suffice. No single field does.
- All seven rows: every field is necessary. The final three rows each
  differ from the correct receipt in just one field.

The contract matters. If only the final amount is required, both
omissions together are harmless for that narrower obligation. One test
changes the labels accordingly and checks that the total suffices.

## Three questions with different answers

Fix one contract, environment and observation procedure. Let G and B
be the possible reports from conforming and failing cases. A report is
a whole observation. A single case may produce multiple reports.

1. **Can this report certify success?** The largest supported safe set is
   G minus B. The [audit](audit.py) gives Pass there, Fail on B minus G,
   Ambiguous on the intersection and Unmodeled outside both. It returns
   a concrete opposing pair per collision. Never turn an unmodeled output
   into a pass.
2. **Could any decision rule be exact?** Yes precisely when G and B are
   disjoint. A shared report forces any binary rule to make an error on
   at least one case. If they are disjoint, accepting just G works.
   Existence of a rule does not show that the deployed test uses it.
3. **Does rejection of all control reports alone guarantee rejection of
   the target failures?** For arbitrary decision rules, exactly when
   every target failure report is among those controls. Otherwise a
   rule can accept an uncovered report and reject every control.
   A known rule, additional structure or further tests can establish
   more. With all three receipt fields, AB has a new, distinguishable
   report. A rule rejecting just A and B misses AB. A rule accepting
   only the correct receipt catches it. They agree on every original case.

[EvidentialCompleteness.lean](EvidentialCompleteness.lean) proves these
claims in `safe_pass_iff`, `identifiable_iff` and `transfer_iff`.
`projection_iff` characterizes which reductions of a report retain exact
classification. `finite_retries` shows why no fixed retry count guarantees
separation if the same ambiguous report can recur on every attempt.
It makes no statistical claim about error rates. `extend_iff` handles
adding fault cases, `check_iff` connects the finite Boolean check to the
general result, and `cancellation` checks the receipt arithmetic.

## Offline replay

From the repository root, using Python 3.12 and Lean 4.19.0. No network,
package install or model calls are required for these commands.

```sh
python -m calibration.evidential_completeness.receipts
python -m unittest discover -s tests -p 'test_evidential_completeness.py'
lean -DwarningAsError=true calibration/evidential_completeness/EvidentialCompleteness.lean
python -m calibration.evidential_completeness.compare
```

For four possible reports, each case has 15 nonempty sets of outputs.
Assign one to each of good, A, B and AB. That gives 15⁴ = 50,625 ordered
channels, including nondeterministic ones. The [comparison](compare.py)
checks the exact-classification bit against Lean for each channel.
The [tests](../../tests/test_evidential_completeness.py) separately search
all 16 binary rules and test the transfer criterion on 225 pairs of
nonempty report sets.

| Bounded calculation | Channels |
| --- | ---: |
| Python and Lean agree | 50,625 |
| Exact rule exists for good, A and B alone | 3,810 |
| Exact rule exists including AB | 1,538 |
| Adding AB destroys separation | 2,272 |

Independent count by size of G: choosing k good symbols leaves
2^(4−k)−1 nonempty disjoint choices per failing case. For three failing
cases this gives 4×7³ + 6×3³ + 4×1³ = 1,538.

These are counts of constructed channels. No distribution over real
faults or Replit Agent behavior is inferred. Labels, report identity
and exhaustiveness are supplied assumptions. Use stable, distinct
Python keys for distinct reports. Missing cases and unobserved outcomes
cannot be discovered from a green log alone. The Lean proofs, Python
implementation and alternate oracle share an author. This is a local
self-report pending independent reproduction.
