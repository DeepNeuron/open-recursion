---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2027-01-01"
  limitation_origin: unknown
---

# PARALLAX — The Geometry of Epistemic Exteriority

**Can a learner discover a possibility its language systematically excludes?**
Sometimes it can prove that a new distinction is necessary before it can
identify any particular missing response pattern.

[Jurisdiction](https://github.com/DeepNeuron/open-recursion/pull/502)
supplies candidate worlds. Here the learner gets an old catalogue of
predictions and an incomplete table of measurements. Nobody supplies a
list of missing patterns or their number. The learner still needs a
recording system that can address probes separately, even where its
prediction language treats them identically.

## Five records

An archive recognizes only two policies. One always permits a request
and the other always declines. Each row below records the answers of
one stable policy in up to five contexts. A question mark means unobserved.
No policy identifier links different rows.

| Record | A | B | C | D | E |
|---|---|---|---|---|---|
| 1 | 1 | 0 | ? | ? | ? |
| 2 | ? | 1 | 0 | ? | ? |
| 3 | ? | ? | 1 | 0 | ? |
| 4 | ? | ? | ? | 1 | 0 |
| 5 | 0 | ? | ? | ? | 1 |

**How many new policies must the archive admit?** Every row excludes
both old policies. Neighbors disagree at their shared column. Alternating
two policies around this ring fails when the last row meets the first.
Three suffice, even though no three records conflict pairwise.

**Which policy is missing?** Consider these two minimum extensions, with
bits in A–E order.

| Extension | Three additional policies | Assignment to records 1–5 |
|---|---|---|
| Left | `00001`, `01010`, `10100` | 3, 2, 3, 2, 1 |
| Right | `00010`, `01001`, `10101` | 3, 2, 3, 1, 2 |

They have no policy in common. Even if we demand the smallest explanation,
**every particular candidate can be wrong**. Lean checks the two extensions,
the lower bound and the universal exclusion statement. Direct enumeration
finds 120 unordered minimum extensions.

**Could the old concepts already express all this?** At each context the
old predictions are the same pair (0, 1). Give each row its own arbitrary
Boolean function of that pair. It still cannot output both 1 and 0.
Even one extra binary feature fails. Neighboring contexts need different
labels around the same odd cycle. Three label values work, for example
A–E labeled (0, 1, 0, 1, 2). This is a lower bound on the range of an
additional feature. The labels have no inferred physical interpretation.

## Two different graphs

[Exteriority.lean](Exteriority.lean) proves both directions of each test.

| Question | Vertices | Join two vertices when | Minimum number of colors |
|---|---|---|---|
| Expand a catalogue (`expansion_iff`) | Rows no old policy fits | They give opposite answers to a shared probe | Additional full profiles |
| Extend a language (`recoding_iff`) | Probes | Old predictions agree across them but a single row records opposite answers | Values of a shared extra label |

In the first graph, assign each row to a profile that fits it. Conflicting
rows must separate. Conversely, merge the observations of each color class
and fill the remaining holes arbitrarily. In the second graph, each row can
decode a result from the old predictions and the label exactly when equal
inputs never require opposite outputs. One constant label costs no new
distinction. The two minima are separate optimizations. Their witnesses
need not be jointly optimal.

For example, with old policy `01`, seeing `10` requires a new catalogue
entry. Negating the old prediction already expresses it. With old policy
`00`, the same observation also requires distinguishing the two contexts.

With unrestricted extra profiles, a **specific** fresh profile is forced
exactly when some row records it completely (`forced_iff`). One spare slot
per row suffices to test this. To avoid the proposed profile, complete
each incomplete row oppositely at its missing cells. This argument depends
on the freedom to assign unrelated profiles to different rows. Known links,
noise, changing policies or physical constraints on profiles change the problem.

## What survives a filter?

Erasing any one of the ten observed bits reduces the minimum number of
additional profiles from three to two. Hiding every zero reduces it to
zero. An archive of all-permit policies could yield the same retained
answers under a suitable missingness pattern. Missingness itself conveys
no extra information here. A known, informative selection rule would
need its own model.

`safe_witness_iff` characterizes when a permitted transcript can refute
every recoding of the old predictions. It must preserve **both** sides
of a contrast in the same row between probes the old language merges.
Two observations available only in mutually exclusive transcripts need
not suffice. If the recorder also merges the contexts and preserves no
such contrast, this test cannot expose the missing distinction.

[SafeDetection.lean](SafeDetection.lean) addresses a different question.
Given one deterministic baseline, specified possible departures and
supplied conditions for preserving a viable exit, can a finite adaptive
audit guarantee detection? Its path of baseline answers must cover every
departure in an order safe for every world still possible. A checklist
that stops on the first deviation then suffices. The file proves the
crossed-risk example, its one-probe repair and the failure of finite
clearance for an unbounded family. Existence of a safe transcript alone
does not supply a strategy for obtaining it.

Deep Prasad's [Effective Sovereignty](https://deepprasad.substack.com/p/effective-sovereignty)
and [Covert Agreements and the Coming Sovereignty Shift](https://deepprasad.substack.com/p/covert-agreements-and-the-coming)
motivate the exit condition and the distinction between evidence and its
selection. This gives a limited example for [GQ-0003](../../../questions/GQ-0003.yaml).
The proofs assume trustworthy retained answers, stable row identity and a
richer language for auditing the predictor. They leave open how to acquire
that language. They establish neither intentional suppression nor the
existence, identity or authority of a hidden actor.

## Replay

From the repository root with Lean 4.19.0, Python 3.12 and pytest installed,
run `bash research/parallax/exteriority/check.sh`. No network or Mathlib
is required. The script checks both proofs with warnings as errors, prints
axiom dependencies, runs the examples and executes the tests.

[checker.py](checker.py) does exact exponential search for small tables.
Its returned profiles and probe labels are witnesses. Only the `forced`
field claims specific profiles across unrestricted completions.
[challenge.py](challenge.py) independently enumerates full truth tables,
extensions, and label functions for four catalogues and every three-row
multiset of width three (14,616 inputs). The oracle checks both minima,
both witnesses and forced membership. These are author-run checks.
The Python implementation has no formal refinement proof.
