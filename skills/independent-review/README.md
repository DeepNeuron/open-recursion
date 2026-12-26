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
