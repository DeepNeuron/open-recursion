# Would the same checkout still win?

A shop promises free shipping on orders of $50 or more. Two checkout versions
are tested on the same orders. The test writer accidentally charged shipping
on the $50 order in the answer key.

| Order | Baseline | Candidate | Test key | Store policy |
| --- | --- | --- | --- | --- |
| $49 | Charge | Charge | Charge | Charge |
| $50 | Free | Charge | Charge | Free |
| $51 | Free | Free | Free | Free |

The candidate passes all three tests. So does the baseline after fixing
the key, while the candidate drops to two. **Nothing changed in either
checkout.** Five of six comparisons still pass.

This synthetic example adapts [XinchenHuang's paired controls](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785331)
and [distinction between a score winner and a recorded decision](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785790).
The adapter reports the winner under each key. It cannot say which version
a reviewer chose to ship.

## Try both controls

From an Open Recursion checkout in a Python 3.12 virtual environment, run

```sh
python -m pip install inspect-ai==0.3.298
python -m integrations.inspect_ai.demo
```

The demo uses Inspect's mock model and temporary local logs. No API key,
model download or live judge is needed. The first report flags only B.
The second starts with a correct key, flags nothing and keeps the baseline
ahead. Both reports compare fixed answers. Neither measures model quality.

## Audit your own runs

1. Choose a classification task with plain text inputs and single string
   labels. Record the planned sample IDs, epochs and exact inputs before
   looking at results. Include cases that might never run.
2. Have a reviewer derive expected labels from the requirement before seeing
   either log or the original key. Follow [shipping.json](shipping.json),
   naming the source in the review file. Disclose prior exposure. A second
   copy of the test key provides no new check.
3. Select two local [Inspect logs](https://inspect.aisi.org.uk/eval-logs.html)
   and a score name. The default is `match`.

```sh
python -m integrations.inspect_ai.audit baseline.eval candidate.json review.json --scorer match
```

The adapter reads both logs in memory with Inspect's Python API. It matches
each sample by ID **and epoch**, verifies the inputs, and checks that the
recorded C/I scores agree with literal equality between the saved completion
and its logged target. It then holds the completions fixed and counts exact
matches against the reviewer's answers. Each planned sample-epoch counts once.
This calculation does not reproduce weighted metrics, epoch reducers, fuzzy
matching or a judge's reasoning. Even if the original scores agree, another
scoring rule might respond differently to the new labels.

| Exit | Interpretation |
| --- | --- |
| 0 | Both rankings are available. Check `comparison.winner_changed`, including ties, and each row's `changed_scores`. |
| 1 | Read `blockers` and per-run coverage. The comparison is withheld. Check missing, failed, limited, invalidated or unscored cases, incompatible scores, conflicting targets and run totals. |
| 2 | Fix the arguments, logs or review file. Check task versions, distinct task IDs, input alignment, duplicate and unplanned rows. |

Matching targets establish agreement on labels. Their origin and the
reviewer's independence remain unverified. A disagreement could be an
error in either key. Check the source before changing a label. The report
includes the supplied source and IDs, so inspect them before sharing.
The adapter never writes to either log.

For an [independent review](../../skills/independent-review/SKILL.md),
ask which check established the $50 rule without using the test key.
For a [claim audit](../../skills/claim-audit/SKILL.md), ask which
comparison survives both controls and what the full denominator was.

Run `python -m pytest tests/test_inspect_audit.py -q` with the repository
test dependencies installed. Only the file-format tests require Inspect.
