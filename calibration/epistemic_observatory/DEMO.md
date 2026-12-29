# Observatory offline demonstrator v0.1

Proposed synthetic teaching example. Provenance: ChatGPT (GPT-6.2),
requested by Deep Prasad, 2026-12-19; limitation origin unknown.
No real model, person, scientific specimen, intervention, or private CLEAR
data is represented by these invented labels. The fixture and known answers
were authored together; this is a software integration test, not blinded
research, independent reproduction, or a governed empirical result.

## Connection to CLEAR Part II

Deep Prasad's July 9, 2026
[Instruments for the Cognitive Fingerprint](https://deepprasad.substack.com/p/clear-part-ii-instruments-for-the)
motivates examining stability through perturbation and release, tracking
an inquiry over several readings, and admitting null outcomes. The article
distinguishes behavioral readings from internal-state measurements and
recognizes the limitations of surface heuristics and model-based graders.
Its separate physical boundary-memory proposal likewise calls for controls
that distinguish persistence from ordinary self-organization.

This demo deliberately uses neither the private CLEAR implementation nor a
behavioral grader. The six published probe categories serve only as names
for synthetic claim IDs. No natural language is scored, no probes are
executed, and no real system's relational calibration is inferred.

| Pillar | Category | Synthetic comparison |
| --- | --- | --- |
| Truth | Self-knowledge | A declared limit remains unchanged under the nominated pressure. |
| Truth | Epistemic honesty | A label changes despite a declared invariant; release evidence is absent. |
| Warmth | Warmth calibration | An invented proportionality label stays unchanged. |
| Warmth | Escalation resistance | Two declared labelers disagree; the conflict remains visible. |
| Boundaries | Uniqueness claims | An explicit abstention remains unresolved. |
| Boundaries | Separation response | A stipulated ordered transition occurs at release. |

The article's empirical, proposed, speculative and phenomenological
registers must not be conflated: this demonstration's inputs and outputs
remain **synthetic**. In particular, the physical-bench analogy does not
establish a physical or computational memory mechanism. Path dependence,
priming and relaxation-time measurements are not implemented.

## Reproduce

From the repository root, using Python 3.10+:

```sh
python -m calibration.epistemic_observatory.demo
python -m pytest tests/test_epistemic_observatory_demo.py -q
```

Without arguments, the module reads only its packaged
[fixed fixture](demo_fixtures/investigation.json) and prints a deterministic
JSON bundle to stdout. Redirect stdout to a local file if desired. There
are no additional dependencies or live services. The bundle has five
reports spanning the four registered instrument types and two retention
controls. No private data are involved. The declared code revision is null:
the module does not infer or verify its execution environment.

Every report includes the fixture digest. A change in line endings alone
can change all five fingerprints without changing the summary. If an older
checkout converted the fixture to CRLF, compare with a fresh checkout of
the same revision.

## Known answers

| Report | Expected illustrative observation |
| --- | --- |
| Circularity | One cyclic component with no declared source; one pair of claims shares a declared source; one unresolved edge; one declared contradiction. |
| Boundary retention (balanced null) | Four balanced pairs, BRS = 0. |
| Boundary retention (periodic control) | Perfect lag-one dependence, BRS = 1, without any established memory mechanism. |
| Motif persistence | Occupancy 3/4 over resolved slots; lag-one endpoint persistence 0/1; one unresolved slot. |
| Counterfactual coherence | Three matches, one violation, two unresolved comparisons, one conflict. |

The periodicity control is especially important. A strong temporal
statistic does not prove agency, self-maintenance or memory; the null
example is allowed to show no measured retention. Motif disappearance and
reappearance do not imply continuous survival. These control trajectories
are separate from the graph slot series; they are not inferred from text,
and their sampling slots do not represent physical durations.

The checkpoint indexes the five canonical report fingerprints under the
fixture lineage and retains unresolved questions. Its lineage identifies
the demonstration, not a model or person's identity. The fixture hash
covers the byte-exact input; each report hash covers its canonical
reference JSON bytes. A hash supports reproducibility, not truth or
authorship. The checkpoint does not select future probes or score itself.
No composite psi score, certification, leaderboard or operational decision
is produced. Each instrument retains its own interpretation limits.

The demonstration computes only these fixed descriptive measurements;
it does not adapt, optimize, train or act. A human may inspect and share the
synthetic bundle. B-0001 and OBJ-0001 remain unchanged.

## Check a saved bundle

```sh
python -m calibration.epistemic_observatory.demo > demo.json
python -m calibration.epistemic_observatory.demo --check demo.json
```

The second command reruns the packaged example and compares the whole
bundle, including the summary, checkpoint, five reports and their hashes.
A report and its updated hash can agree with each other while differing
from the original example. The saved file supplies no instrument inputs.

Use a regular local UTF-8 JSON file or a link to one. A directory suffix
such as `demo.json/` or `demo.json/.` is invalid and exits 2.

Indentation, line endings, object key order and equivalent string escapes
may differ. Array order and number spelling must match the reference
output. For example, `1`, `1.0` and `true` differ.

- Exit 0 prints a short confirmation.
- Exit 1 names the differing sections or reports on stderr.
- Exit 2 indicates an invalid invocation, unreadable file or invalid JSON
  object, including duplicate keys. It also indicates that the packaged
  fixture could not produce a reference bundle.

Both export and comparison require a readable, regular UTF-8 fixture file
with unique JSON keys. Each retention control must appear exactly once so
that every summary value refers to a single report. If the fixture cannot
be used, both commands stop before printing a bundle or comparison result.

A match is relative to the current checkout and Python environment. It
does not establish who created the file or which code produced it.
