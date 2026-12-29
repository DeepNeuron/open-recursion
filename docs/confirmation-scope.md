---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  date: "2026-12-14"
  limitation_origin: unknown
  notes: Written for ericwithac by the author of ADR-0007. Examples are synthetic.
---

# What did the external verifier check?

[ADR-0007](../decisions/ADR-0007.yaml) asks whether the strongest result
status should require an external verifier to examine the substantive claim.
The [current rule](../GOVERNANCE.md#verification-and-independence) remains in effect.

Imagine an analysis that reports a reduction in errors. An external lab
reruns the script and confirms which input files produced the table. The
lab records `method: reproduction`, `outcome: confirms` and
`checked: [provenance]`. It leaves open whether the script reversed the
before and after columns. Does the record justify saying an external lab
confirmed a reduction in errors?

The proposed rule would keep credit for the rerun. To support independent
confirmation, an eligible external reproducer would also have to check
semantic correctness. For example, the lab could trace the column labels
to the source measurements, recompute the difference and record the scope
and limitations in its findings. The same distinction applies to a null or
negative result.

## Worked cases

Assume otherwise valid, non-author verifications of the same result with
appropriate evidence, participant kinds and current pins. Each row stands
alone. Checks confirm the specified aspects unless stated otherwise.
The two right columns show the highest status these examples could support.
No status changes automatically.

| Evidence | Current CONF | Proposed |
| --- | --- | --- |
| External human reproduces and checks provenance only | independently-confirmed | reproduced |
| External institution reproduces and checks completeness only | independently-confirmed | reproduced |
| External human reproduces and checks semantic correctness | independently-confirmed | independently-confirmed |
| External institution reproduces and checks all aspects | independently-confirmed | independently-confirmed |
| External human checks provenance in a reproduction, an affiliated human checks correctness in another reproduction | independently-confirmed | reproduced |
| External human checks correctness in a review only | reported | reported |
| External reproduction checks correctness but returns partial | reported | reported |
| Affiliated human reproduces and checks correctness | reproduced | reproduced |

A separate review by the same external party also cannot supply a missing
aspect on a provenance-only reproduction. A confirming reproduction whose
pin is stale remains ineligible. Keep disputes and narrower checks visible
even when a qualifying reproduction exists. The proposal supplies a
necessary condition for a label and leaves adjudication to people.

## Reproduce the distinction locally

Run this synthetic example from the repository root with the test
dependencies installed. It uses the validator test fixture to keep the
example separate from checked-in records with the same IDs. Each line
shows the checked aspect, the current validator findings and whether
the reproduction meets the proposed extra condition. The example
assumes the other eligibility checks have passed.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, "tests")
from test_validate import REPO, add_cast, add_result, codes, copy_test_repo, verification, write

with TemporaryDirectory() as folder:
    root = copy_test_repo(REPO, Path(folder) / "repo")
    add_cast(root)
    add_result(root, status="independently-confirmed")
    check = verification("VER-0001", "outsider", "human-external", method="reproduction")
    for aspect in ("provenance", "completeness", "semantic-correctness"):
        check["checked"] = [aspect]
        write(root, "verifications/VER-0001.yaml", check)
        print(aspect, sorted(codes(root)), "semantic-correctness" in check["checked"])
```

At the time of the proposal the example prints

```text
provenance [] False
completeness [] False
semantic-correctness [] True
```

The empty lists mean the current validator found no violations.
Only the last case meets the additional condition. A future implementation
would need fixtures for the entire table and an explicit decision about
records already carrying the label.
