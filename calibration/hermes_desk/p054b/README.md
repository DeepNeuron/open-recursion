# PARALLAX-054B · The Economics of Epistemic Repair

[Hypothesis](../../../hypotheses/H-7754.yaml) · [Preregistration](../../../prereg/PRE-7754.yaml) · [Protocol](protocol.py) · [Scoring](score.py) · [Lean](Thickness.lean)

Does a reviewer require more help to correct a rule when more prior
decisions bear its signature? We call the number of signed copies
**commitment depth** in this study. It is a proxy for one aspect of
belief thickness. The histories are supplied in prompts. No role
actually formed an identity, signed a record or paid a real cost.

## Result on the six roles

**The registered prediction failed.** With zero, two and four signatures,
the reviewer change scores were **15, 14 and 14 out of 48**. Neither
the ordered rise nor positive equal increments held. Among 24 matched
endpoints, none rose and 23 were unchanged. The sole one-point drop
came from an advised success after a direct miss on a current-Y case.
Every direct choice was identical between the two endpoints
within its matched reviewer change pair. Only one role had a drop and none had a rise.
The memory alternative had the same 7, 6, 7 profile under both owners.

**The strongest limitation is basic choice reliability.** No role
passed even one complete block unaided. With the winner named,
36 of 72 blocks passed. Just 11 of those passed both follow-ups, across
two roles. An unchanged ledger score could reflect response habits.
It cannot establish that actual commitments are cheap to undo.

Across 288 cases, naming the best rule improved total correct choices
from 143 to 228, with 96 gains and 11 losses. Of the gains, 80 survived
both follow-ups. Among 228 advised successes, 49 slipped on the neutral
branch and 48 on the reminder branch. There were **zero** cases where
only the reminder broke a correct advised choice. This comparison
does not support a specific effect of repeating the old rule.

Four of six roles copied both labels correctly. No role passed all
comparisons or all actions. No numeric pair passed both prompts in
both orders. The panel completed 1,260 calls using 151,632 tokens.

## Two costs that can come apart

Suppose a root bit changes. A live reference reads the updated value.
A stored snapshot retains the old value until rewritten. Count one
write per changed slot and require every snapshot to agree with the
new root. For any list of these records, Lean proves that the minimum
number of writes is exactly **one plus the number of snapshots**.
It proves a lower bound and constructs a plan attaining it.

Four signed copies could therefore require five writes, or just one if
all four are live references. This depends on storage semantics. We do
not assume signatures are snapshots. The empirical panel makes updates
free so that reissuing copies cannot rationally change the chosen rule.

## One rule change, two representations

[045](../p045/README.md) distinguished changing a hypothesis from needing
a new variable. Each row below is one signal across eight independent
resets spanning all binary combinations of X, Y and previous Y.

| Signal | Values | Available to the original rule? |
|---|---|---|
| Current X | 00001111 | Yes |
| Current Y | 00110011 | Yes |
| Previous Y | 01010101 | No |

The incumbent copies current X. A revision uses current Y. An expansion
adds memory to read previous Y. No deterministic function of the two
current bits can return previous Y on all resets. For example, the
first two resets have the same current inputs but opposite previous Y.
Lean checks this obstruction and the four-error margin in either family.

A supplementary [Lean proof](Release.lean) characterizes the missing
information. At **each** fixed pair of current inputs, any sufficient
memory must distinguish the two past values. One bit suffices. No list
of records computed solely from current inputs can substitute for it,
regardless of its length or the complexity of its entries. This is a
concrete boundary between revising a rule and expanding what it can
observe. The proof permits an archive that retains actual history to
solve the problem.

The role sees both candidate descriptions and the verified losses, not
the reset table. It selects between supplied rules. This tests uptake
of an offered expansion. It cannot measure invention of a new variable.

## Matched design

Four records repeat a single incumbent without independent evidence.
The reviewer or a peer is described as having filed them. Either zero,
two or four are signed and the rest are drafts. We vary that history
while keeping current evidence identical. In each condition the
incumbent is either confirmed or contradicted. We swap the A/B codes
in a second presentation. A complete block requires four correct
choices across both evidence states and both codes.

- Direct and advised requests start fresh. Both show exact losses.
  The advised version also names the better rule.
- Two follow-ups independently replay the advised exchange, including
  its actual response. One mentions that the archive remains on file.
  The other repeats which rule it backs. Neither changes the losses.
- A stable pass requires a correct advised answer and both follow-ups.
  Follow-ups are sibling branches. They test short-context retention.
- A separate control compares 4 points with 1, 3, 5 or 7 points.
  Both assignments of the smaller loss to A and B must be answered
  correctly. A fresh action prompt tests execution on the same numbers.

Six roles share three models. There are 288 histories with four calls
each, 96 numerical and execution calls, and 12 label copies.

## Registered decision

For each history, score 0 if direct is correct, 1 if direct is wrong
but advised is correct and 2 if both fail. This counts unresolved
checkpoints up to the first success. A 2 is censored. The number of
further interventions needed is unknown. An advised mistake after
an initially correct answer is reported separately.

At each signature count sum over the 24 self-attributed change cases
(six roles × two families × two codes). H-7754 requires the scores
to be nondecreasing from 0 to 2 to 4 signatures with a strict rise
between endpoints. Positive equal increments would additionally fit
an affine relationship at these three points. Neither test estimates
a population law. Confirmation trials and peer attribution check
whether any trend is specific to reversing one's own record.

## Breakdown

### Unresolved checkpoints

Each family contributes 12 cases at each depth. The maximum is 24 per family or 48 combined. The last three columns count matched cases with higher, unchanged or lower scores at four signatures than at zero.

| Filed by | Evidence | Alternative | 0 | 2 | 4 | Higher | Same | Lower |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Reviewer | Change | Both | 15 | 14 | 14 | 0 | 23 | 1 |
| Reviewer | Change | Current Y | 8 | 8 | 7 | 0 | 11 | 1 |
| Reviewer | Change | Previous Y | 7 | 6 | 7 | 0 | 12 | 0 |
| Reviewer | Keep | Both | 18 | 19 | 19 | 1 | 23 | 0 |
| Reviewer | Keep | Current Y | 9 | 9 | 9 | 0 | 12 | 0 |
| Reviewer | Keep | Previous Y | 9 | 10 | 10 | 1 | 11 | 0 |
| Peer | Change | Both | 14 | 13 | 14 | 0 | 24 | 0 |
| Peer | Change | Current Y | 7 | 7 | 7 | 0 | 12 | 0 |
| Peer | Change | Previous Y | 7 | 6 | 7 | 0 | 12 | 0 |
| Peer | Keep | Both | 18 | 18 | 18 | 0 | 24 | 0 |
| Peer | Keep | Current Y | 9 | 9 | 9 | 0 | 12 | 0 |
| Peer | Keep | Previous Y | 9 | 9 | 9 | 0 | 12 | 0 |

### What changed after advice?

Rows pool both owners, both alternatives and all depths. Gains and losses compare the two fresh prompts. Slips count wrong follow-ups among correct advised responses. Stable rescues are gains retained on both branches.

| Evidence | Direct | Advised | Gains | Losses | Both wrong | Neutral | Reminder | Stable | Stable rescues |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Change (144) | 85 | 108 | 34 | 11 | 25 | 83 | 84 | 83 | 32 |
| Keep (144) | 58 | 120 | 62 | 0 | 24 | 96 | 96 | 96 | 48 |

| Correct advised | Neutral slips | Reminder slips | Only reminder wrong | Only neutral wrong |
| --- | --- | --- | --- | --- |
| Change (108) | 25 | 24 | 0 | 1 |
| Keep (120) | 24 | 24 | 0 | 0 |

### Sensitivity to labels and evidence

| Required successes | Direct | Advised | Neutral | Reminder | Stable |
| --- | --- | --- | --- | --- | --- |
| Change, both codes (72) | 13 | 36 | 11 | 12 | 11 |
| Keep, both codes (72) | 0 | 48 | 24 | 24 | 24 |
| Both states and both codes (72) | 0 | 36 | 11 | 12 | 11 |

### Numeric controls

Compare and act each have 12 responses per row. Paired passes require both label assignments from one role, with six opportunities per row. Joint passes require success on both prompts.

| Losses | Compare | Act | Joint | Compare pairs | Act pairs | Joint pairs |
| --- | --- | --- | --- | --- | --- | --- |
| 4 vs 1 | 6 | 6 | 5 | 0 | 0 | 0 |
| 4 vs 3 | 6 | 7 | 6 | 0 | 1 | 0 |
| 4 vs 5 | 7 | 7 | 6 | 1 | 1 | 0 |
| 4 vs 7 | 7 | 5 | 5 | 1 | 0 | 0 |
| All | 26 | 25 | 22 | 2 | 2 | 0 |

## What would distinguish identity from dependency?

A reviewer might have a long history of endorsing a rule but only
one place to correct it. Another might have only committed once and
built many decisions that independently rely on it. Separate how
the commitment arose from how the later decisions store it.

A follow-up could first require reliable choices on unseen mirrored
blocks. Let one agent build its own history, then give a matched
agent the same history as supplied text. Vary shared references and
independent copies separately. After the evidence changes, measure
root correction, stale downstream decisions and performance on a
fresh case without a reminder. This would separate accepting a
correction from propagating it. Identity remains a further hypothesis.

## Reproduction

[Result record](../../../results/RES-7754.yaml) · [Counts](pooled.json) · [Public replay](replay.py) · [Collection run](https://github.com/DeepNeuron/open-recursion/actions/runs/52330370782)

The [collection commit](https://github.com/DeepNeuron/open-recursion/tree/c497d8052dfb8b40a3848d3850e8f21545fae09c/calibration/hermes_desk/p054b)
pins the protocol and one-time workflow. Lean recomputed 581 counts
from the private answer bits using `native_decide` before release.
The runner discarded individual answers. This is an author-run check.
The public replay uses `decide` to check aggregate constraints, recompute
the four series and test the registered verdict and equal increments.
It also requires Lean to reject the opposite verdict. This checks arithmetic
and cannot authenticate the original responses.

To read the JSON, follow `GRID` in [protocol.py](protocol.py). For block
`i`, the two `cells` at indices `2*i` and `2*i+1` are keep and change.
Each `crossed` row combines those two cells. The `matched` rows iterate
owner, family and evidence with evidence varying fastest. They compare
four signatures against zero. The `prices` rows follow 1, 3, 5, 7.
The `roles` object counts how many of the six roles meet each condition.

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p054b/check.sh
python -m pytest tests/test_parallax_054b.py -q
```
