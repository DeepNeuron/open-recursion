---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-001 — The Geometry of Verified Completion

An API returns HTTP 200. Does the new row survive a reload? A contract can
require both observations for the **same** feature. Two successful HTTP
requests leave the second question open.

[Replit's Change Contract](https://github.com/replit/agent-skills/blob/669f943ba52f303be5f3ceda5470ca9da12b444b/skills/change-contract/SKILL.md)
already asks for every proof. Its
[verification report](https://github.com/replit/agent-skills/blob/669f943ba52f303be5f3ceda5470ca9da12b444b/skills/verify-change/SKILL.md)
numbers scenarios, and the
[merge audit](https://github.com/replit/agent-skills/blob/669f943ba52f303be5f3ceda5470ca9da12b444b/skills/merge-readiness/SKILL.md)
pins checks to the head commit. This example tests how much information
must survive the handoff. It makes no measurement of Replit Agent.

## What counts as complete?

Supply a nonempty authoritative list of required proof IDs **separately**
from the evidence. Include invariant checks. Pin it to the exact commit and
a requirements identity that includes the contract and its revision.
For a ticket, use a fixed snapshot of its acceptance criteria. If these
inputs cannot be established, withhold a verdict. The Python adapter
rejects blank target IDs and empty or duplicate checklists.

Normalize each observation to (head, requirements identity, proof ID,
status). A single procedure may support multiple proofs only when it
actually observed each result. Keep all unresolved observations. Superseding
one requires separate justification. A later pass alone does not resolve a
conflict. The caller supplies this normalized view and retains the raw history.

| Evidence for P1 and P2 | Verdict | Reason |
| --- | --- | --- |
| P1 passes twice | Unknown | P2 missing |
| P1 passes, P2 passed on the previous contract or head | Unknown | No current P2 |
| P1 passes, P2 blocked or unrun | Unknown | No adverse observation, still incomplete |
| Both pass, P2 also fails | Fail | Unresolved conflict, regardless of row order |
| P2 fails, P1 missing | Fail | Report the gap alongside the failure |
| Both pass, earlier revision failed | Pass | Earlier failure is outside this scope |

This is one conservative policy for required conjunctive checks. Optional
checks, alternatives, waivers and the other merge gates are outside it.
No verdict authorizes a merge or establishes the truth of the inputs.

## What Lean proves

[VerifiedCompletion.lean](VerifiedCompletion.lean) uses only Lean's standard
library. Numeric IDs stand for exact identity comparisons.

- `exact_check` proves the executable Boolean check equivalent to a nonempty
  contract, a current passing witness for every proof and no current required
  observation with another status.
- `statuses_insufficient` rules out **every** classifier using only the ordered
  statuses, even for a fixed two-proof target. P1/P2 and P1/P1 yield identical
  status lists and opposite acceptance decisions.
- `extension_iff` characterizes all extensions of a passing report. It keeps
  passing exactly when every added relevant observation passes. Irrelevant
  observations and repeated passes do no harm.
- `hidden_failure` constructs a defeating extension for any required ID.
  Even a locally perfect report cannot certify that a failing row was never
  withheld. A completeness guarantee for the evidence channel is a separate
  assumption. See [GQ-0003](../../questions/GQ-0003.yaml).

The theorems cover arbitrary finite lists. They prove the acceptance boundary.
The Python distinction between Fail and Unknown is checked separately.

## Offline replay

Run from the repository root with Python 3.12 and Lean 4.19.0 on PATH.
The first command needs only the Python standard library.

```sh
python -m unittest discover -s tests -p 'test_verified_completion.py'
lean -DwarningAsError=true calibration/verified_completion/VerifiedCompletion.lean
python -m calibration.verified_completion.compare
```

[Tests](../../tests/test_verified_completion.py) include an independent
set-based oracle for the fixed two-proof contract. The [comparison](compare.py)
checks Python against Lean for every ordered report of length zero to three
over 14 rows. Eight combine two current proof IDs with four statuses. The
other six combine pass/fail with an old head, an old revision or an unrelated
proof. Repetitions are allowed. Of 2,955 reports, 44 pass in both implementations
(0, 0, 2 and 42 by length). All acceptance bits agree.

| Alternative rule | Additional accepts | Missed accepts |
| --- | ---: | ---: |
| At least two current required passes | 112 | 0 |
| At least one current pass per proof | 36 | 0 |
| Require coverage and unanimity but ignore head and revision | 46 | 12 |

These are synthetic rule comparisons relative to the stated policy. They
are neither field error rates nor evidence of a change in agent behavior.
Both implementations and the oracle were written by the same author.
Independent reproduction remains open.
