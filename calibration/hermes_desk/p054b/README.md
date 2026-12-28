# PARALLAX-054B · The Economics of Epistemic Repair

[Hypothesis](../../../hypotheses/H-7754.yaml) · [Preregistration](../../../prereg/PRE-7754.yaml) · [Protocol](protocol.py) · [Scoring](score.py) · [Lean](Thickness.lean)

Does a reviewer require more help to correct a rule when more prior
decisions bear its signature? We call the number of signed copies
**commitment depth** in this study. It is a proxy for one aspect of
belief thickness. The histories are supplied in prompts. No role
actually formed an identity, signed a record or paid a real cost.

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

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p054b/check.sh
python -m pytest tests/test_parallax_054b.py -q
```
