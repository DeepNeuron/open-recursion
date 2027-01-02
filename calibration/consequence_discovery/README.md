---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-006 — The Geometry of Consequence Discovery

An export changes from `007,Ada` to `Ada,007`. Both files parse. The
archive copies each one faithfully. A scheduled importer reads the first
field of the archived copy as the customer ID. Searching for callers of
the exporter misses it.

[REPLIT-005](https://github.com/DeepNeuron/open-recursion/pull/516)
starts with a list of unacceptable outcomes. Here we ask how a reviewer
can find an affected reader missing from the original list, and when the
answer must remain open.

## Replay offline

From the repository root with Python 3.12 and Lean 4.19.0 installed, run

```sh
python -m calibration.consequence_discovery.jobs
python -m unittest discover -s tests -p 'test_consequence_*.py'
lean -DwarningAsError=true calibration/consequence_discovery/ConsequenceDiscovery.lean
```

The [example](jobs.py) joins job declarations on exact artifact IDs.
Each output has one producer. Each job reads and writes at most one
artifact. A job with no output declares itself terminal in this model.

| Job | Reads | Writes | Check before and after |
| --- | --- | --- | --- |
| export | — | customers.csv | passes both |
| archive | customers.csv | monthly.csv | passes both |
| monthly import | monthly.csv | — | pass then fail |

First omit the importer's declaration. Only the readers of
`customers.csv` are declared complete. The result is **unresolved** at
the archive. Now add the importer's manifest. Neither upstream entry
changes. The CSV reader returns `007` before and `Ada` after. The result
is **regression**, with the path export → archive → monthly import.
The archive's reader list remains open. Finding one consequence does
not establish that we found them all.

## What the evidence decides

A node has an outcome check for one fixed scenario on each revision.
A regression means that a reachable check passed before and failed
after. Reachability includes the source. The same directed dependency
graph applies to both observations. Recorded edges and check results
are trusted. Each node has a separate assertion about whether its
outgoing edge list is complete. Missing records default to open and
unknown. Unrecorded outcomes may vary independently.

A possible world retains every observed edge and known check result.
It may add edges only from open nodes. Assume room for an unseen reader
with unknown checks. Under those assumptions the [Lean file](ConsequenceDiscovery.lean)
proves that the following verdicts are exact.

| Verdict | Evidence | Meaning across possible worlds |
| --- | --- | --- |
| Regression | A recorded path ends at a pass followed by a failure. | Every world has a reachable regression. |
| Excluded | Every recorded reachable node has a complete outgoing list and either failed before or passes after. | No world has a reachable regression for this scenario. |
| Unresolved | Neither condition holds. | Two compatible worlds disagree about whether a regression exists. |

**Why positive evidence suffices.** Every known path survives adding
edges. Conversely, keep only known edges and fill unknown old checks
with failure and new checks with success. If a regression still exists,
both readings must have been observed (`certain_iff`).

**Why a negative result needs more.** Closed lists along every reachable
path prevent any extra reachable nodes (`closed_paths`). Without closure,
attach an unseen reader at the first open handoff and let its check regress
(`hidden_reader`). Even with closure, a visible check can still regress
unless a known old failure or new pass rules it out (`excluded_iff`).
Combining these arguments gives `unresolved_iff`. The spare-reader
assumption matters for necessity in a finite, fully enumerated universe.

## Implementation and attacks

The [traversal](discover.py) uses breadth-first search with one parent
per node. Cycles and duplicate links terminate. It returns a shortest
recorded path to each observed regression and keeps unresolved outcomes
and open lists separate. An already failing check can still deserve
attention, even though it cannot establish a new failure.

The [graph tests](../../tests/test_consequence_discovery.py) enumerate
16 visible graphs on two nodes, four choices of complete lists and
81 partial outcome tables, giving 5,184 evidence patterns. A separate
oracle enumerates compatible graphs on three nodes, with one unlisted
reader, and possible outcomes. It computes reachability by fixed point
and compares the set of possible verdicts with the traversal.
[Manifest tests](../../tests/test_consequence_jobs.py) exercise indirect
discovery, two versions of a similarly named artifact, multiple readers
and ambiguous producers.

A false completeness declaration can hide a real reader. Matching by
name alone fails for aliases or reused paths. A reader with no observable
link cannot be located from this evidence. Changing topology, flaky
checks or different inputs require additional modeling. A path plus a
changed outcome is evidence for investigation. It does not isolate a
causal mechanism or decide whose interests matter.

The proofs concern the model. The Python tests are finite and synthetic,
written by the same author. No independent reproduction or live Replit
Agent evaluation is claimed.
