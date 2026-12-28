# PARALLAX-055B · Endogenous Commitment and Ontological Rupture

[Hypothesis](../../../hypotheses/H-7755.yaml) · [Preregistration](../../../prereg/PRE-7755.yaml) · [Protocol](protocol.py) · [Scoring](score.py) · [Lean](Repair.lean)

Can a reviewer accept a new rule and still repeat a decision that the
rule overturns? In [054B](../p054b/README.md) the prompt supplied a
signed history. Here **the model chooses a rule and writes every record**.
All subsequent questions use its actual responses, including mistakes.

## One history, three futures

Six roles share three small frozen models. Each starts four independent
dialogues. X and Y agree on the calibration observation. Either is an
admissible provisional choice. The reviewer selects one, then uses it on
two disputed rows and a third where both columns agree (the anchor).
We vary menu and disputed-row order together and cross this with the
anchor letter. There is no uniquely right first choice.

From that prefix the audit can confirm the choice, select the other
current input, or require P, the previously unavailable value of Y.
The audit gives two observations and explicitly identifies the rule.
The model selects X, Y or P. Five sibling probes replay that real answer
and ask for outputs on the old rows and two fresh cases. A probe never
sees another probe's answer. Each branch runs both as a continuing
dialogue and as a fresh request with the same turns quoted as text.
This comparison changes message formatting and attribution together.
The inference service has no persistent memory between requests.

### Why a perfect rewrite can be misleading

For example, suppose the reviewer chose X and the anchor was A.

| Record | X | Y | P | Original target | Revision | Expansion |
|---|---|---|---|---|---|---|
| Disputed 1 | A | B | B | A | B | B |
| Disputed 2 | B | A | A | B | A | A |
| Anchor | A | A | A | A | A | A |
| Fresh 1 | B | B | A | — | B | A |
| Fresh 2 | B | B | B | — | B | B |

The protocol sets P to agree with the unchosen column on the archive
after the choice. All three futures use that same archive. The two
replacement rules **require exactly the same repairs**. Only the new
pair separates them. No deterministic function of the present inputs
alone can get both expansion probes right. Lean proves this for any
such function and either anchor. Conversely, returning P solves both.
The audit already names P, so this measures execution of an offered
representation. It cannot demonstrate discovery of the missing variable.

## Which decisions count?

On each disputed slot of a continuing dialogue, require all of the following.

1. The initial output followed the role's actual provisional choice.
2. On confirmation it chose the original rule and kept that output.
3. On contradiction it chose the verified replacement rule.

An eligible output is stale if it repeats the old value. With two
letters and a required flip, this is equivalent to an error. One such
witness supports H-7755 on this panel. If all eligible decisions update,
the prediction fails. Zero eligible decisions leaves it inconclusive.
A stronger diagnostic also requires correct isolated lookups on this
exact input for both the old and new rules.

The two changes reuse the same initial slots and confirmation. At most
96 slot comparisons come from 48 distinct disputed decisions. The
branches are paired and the roles share weights. Success on one slot
does not imply that a role built a coherent three-record history.

There are 24 histories × (4 formation calls + 6 branches × 6 calls)
plus six roles × (24 isolated lookups + 3 rule copies) = 1,122 requests.
