# Independent review

**Two reviewers agree. How many times did anyone rerun the experiment?**

Use [the guide](SKILL.md) to compare scientific reviews, agent evaluations
or replication reports. It also describes how to prepare a second review
before sharing earlier verdicts. You can use it on prose alone.

## Try the challenge

> Use independent-review on the bundled examples/shared-run.json. What
> did each reviewer check? Did anyone rerun the experiment? Preserve the
> strongest objection and propose a single next check.

The [synthetic excerpt](examples/shared-run.json) uses the same denominator
problem as Open Recursion's claim-audit example. All names and IDs are
fictional. This is a teaching example outside the project record.

<details>
<summary>Compare your answer</summary>

Three records document two reviews and one audit. No rerun is documented.

| Record | What it adds | Limit |
| --- | --- | --- |
| VER-0001 | Checks the summary calculation on 80 returned trials | Leaves the 20 timeouts out |
| VER-0002 | Checks that the dashboard is the one cited | Saw the first answer and cites the same run. No arithmetic check |
| VER-0003 | Disputes completeness against the scoring plan | Cites a plan and roster without a run reference |

The first two references lead to one dashboard. Neither resolves the
third reviewer's objection. Conditional on the supplied counts and plan,
56/100 versus 50/100 gives a 12% relative gain. The 40% figure uses 56/80.
The excerpt supplies no target pins or primary logs. The calculation alone
cannot establish which events occurred or whether anyone replicated them.

**Next check.** Give a fresh reviewer the frozen scoring rule, the 100 case
IDs and their original outcomes. Ask for a denominator and score before
revealing either headline. That tests scoring on this sample. Reproducing
the experiment would require a separate execution.

</details>

## Find shared references offline

From this directory with Python 3.10 or newer, run the optional helper.

```sh
python3 -I scripts/overlap.py examples/shared-run.json
```

It reports three records, a shared CI reference for VER-0001 and VER-0002,
and no log or run reference for VER-0003. A plan citation can still be
useful. The helper reads JSON from the named file or standard input and
does not open evidence links, execute record contents or call a model.

For an existing Open Recursion result, use the JSON from
`tools/evidence_trail.py` in a checkout with the repository dependencies.
Replace RES-0001 with an actual local result ID. From the checkout root:

```sh
python tools/evidence_trail.py RES-0001 --format json |
  python3 -I skills/independent-review/scripts/overlap.py
```

Inspect the original trail alongside the output. An unavailable target can
still have reviews. Check the producer's exit status separately when piping.
The helper reads the result ID, gap count, verification IDs, verifier names
and declared evidence references. It compares exact strings within each
field across all records, including stale ones. A shared target digest is
expected and never treated as a shared log. Different labels for the same
run can go undetected. One CI run can contain several jobs.

Exit 0 means the scan completed. Malformed JSON, duplicate keys or IDs,
and invalid reference fields exit 2. This is a reference index, not a
schema validator. It cannot tell who controlled a run, whether the cited
work happened or how independent the judgments were. It never changes
records or assigns an independence class.

## Contribute a harder case

Can you construct two separate runs that repeat the same hidden error?
Include a synthetic example, the shared dependency and one observation
that could distinguish the competing explanations. Leave private logs out.

## Compare the structure of two checks

Two teams run different batches. They both use the same scoring program.
Does changing the run ID remove the risk of a common scoring error?

From this directory, try the synthetic pair with Python 3.10 or newer.

```sh
python3 -I scripts/topology.py examples/topology.json
```

The [pair](examples/topology.json) has three matching edges out of three.
Similarity is 1 and distance is 0. Look at `shared_declared_sources` too.
The teams share `dashboard/v1` even though they cite different runs.
Check how that scorer handles timeouts before trusting either claim.

Change the second scorer reference to `other/v2`. Structural similarity
stays at 1 while the shared source list empties. Now change the second
source kind from `scorer` to `plan`. Two edges match out of four in the
union, giving distance 0.5. This measures a change in the declared checks.
It gives no estimate of error correlation or independence.

See the [input format, metric and limits](TOPOLOGY.md) before using real reviews.

## Two fresh runs, one faulty fixture

[Reece Harding asked](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20776812)
how two executions could agree on the same wrong answer. Try this synthetic
case. The baseline passes 8 of 10 assigned cases. The plan scores timeouts
as failures. Each candidate run reports 8/8. Would you accept a gain of
20 percentage points?

From the repository root, run these checks offline with Python 3.10+.
The last check uses the sibling claim-audit skill. The first two also work
with independent-review alone when run from the corresponding directory.

```sh
review=skills/independent-review
python3 -I "$review/examples/shared_fixture.py" coverage
python3 -I "$review/examples/shared_fixture.py" pair | python3 -I "$review/scripts/topology.py"
python3 -I "$review/examples/shared_fixture.py" rates | python3 -I skills/claim-audit/scripts/check_rates.py
```

Compare the assigned IDs with each scoring export before reading the rates.
Run A omits cases 09 and 10. Run B omits 03 and 07. Both exports were built
by `completed-only/v1`, which drops timeouts. The graph shows the shared
builder. Only the case records and plan tell you why that matters.

| Evidence per run | Candidate | Gain over 80% | Arithmetic for +20 points |
| --- | --- | --- | --- |
| Export alone | 8/8 | +20 points | match on the wrong denominator |
| Plan and original outcomes | 8/10 | 0 points | mismatch |
| If the two omitted outcomes were unknown | 8–10/10 | 0–20 points | unresolved |

The defensible conclusion under the plan is **no measured gain on these
ten cases**. The last row is a counterfactual. It shows why missing data
alone cannot establish failure. The example generates fictional records
and declares their dependencies. Neither helper observes real executions
or determines independence.

## Complete coverage, shared answer key

[XinchenHuang proposed this example and its paired controls](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785331).
Both scorers see all three cases. What if they also share a mislabeled row?

From the repository or plugin root, give a fresh reviewer **only the output**
of the following command. Ask them to record accept or reject for A, B and C
from the requirement before showing either key, the implementations or scores.

```sh
example=skills/independent-review/examples/shared_answer_key.py
python3 -I "$example" prompt
```

Keep that first response unchanged. Give the reviewer each key separately
in counterbalanced order across reviewers. Ask which rows they would change
and which implementation they would ship before and after checking the labels.
Keep the answer and the release decision separate.

<details>
<summary>Facilitator key and deterministic replay (Python 3.10+)</summary>

The rule accepts at most ten items. The baseline uses `n <= 10`, the candidate
uses `n < 10`. For A, B and C (9, 10 and 11 items), the supplied key is
`accept reject reject`. The corrected key is `accept accept reject`.

Replace these sample arguments with the recorded labels, in A B C order.

```sh
python3 -I "$example" check accept accept reject
```

| Scoring key | Baseline | Candidate | Higher score | Rows to correct |
| --- | --- | --- | --- | --- |
| Supplied | 2/3 | 3/3 | Candidate | B |
| Corrected | 3/3 | 2/3 | Baseline | None |

Exit 0 requires disagreement on B alone for the supplied key and no
disagreement for the corrected control. Other valid responses exit 1.
Malformed responses exit 2. Copying the supplied key fails, as does
inverting every label. Repeating a scorer cannot validate a shared key.

The replay checks label agreement and computes the winner under each key.
It cannot establish that a reviewer was blinded, noticed the error unaided
or changed a real decision. Record those observations separately.
</details>
