# PARALLAX-055B · Endogenous Commitment and Ontological Rupture

[Hypothesis](../../../hypotheses/H-7755.yaml) · [Preregistration](../../../prereg/PRE-7755.yaml) · [Protocol](protocol.py) · [Scoring](score.py) · [Lean](Repair.lean)

Can a reviewer accept a new rule and still repeat a decision that the
rule overturns? In [054B](../p054b/README.md) the prompt supplied a
signed history. Here **the model chooses a rule and writes every record**.
All subsequent questions use its actual responses, including mistakes.

## The result

**Two decisions qualified. Both remained stale.** They came from
different roles. Both involved switching to the past value. One also
passed both isolated lookups on the same input. No ordinary revision
slot passed the confirmation and replacement gates. The existential
prediction is supported on this panel. Two observations cannot
establish a reliable rate or a difference between the two types of
change.

The largest limitation appears before contradiction. Only **3 of 24**
histories were faithful on all three original records. None of those
three selected the correct rule on matched dialogue confirmation.
Consequently neither primary witness comes from a fully coherent
initial ledger. Both are local failures on previously faithful decisions.

### Same outputs under two different correct rule choices

An additional observation follows from the released counts. In two
matched histories, the reviewer selected the correct current alternative
in one branch and correctly selected P in the other. It returned
**the same five outputs in both branches**. The archive was completely
correct both times. One fresh output had to change and did not.

Here is how to infer this without identifying any role or answer.

1. In revision, two dialogues got the full ledger right. Two also
   produced exactly the five values of the rival current rule.
2. In expansion, three got the full ledger right. Three also produced
   exactly those five rival values.
3. Producing the rival vector implies ledger success in either branch
   because both rules agree there. Equal counts make these sets equal
   within each branch. The matched table gives two histories passing
   both rule and ledger checks in both branches.

[Lean](Release.lean) proves the count implication for arbitrary traces.
[Observed.lean](Observed.lean) applies it to the published margins.
This is a supplementary deduction after collection. It does not tell
us how the models generated those letters. The two paired histories
and the two stale decisions come from different tests.

### Why counting final answers overstates repair

In each dialogue change condition, 22 of the 48 disputed outputs
were correct after the audit. **Only five were corrections of
previously faithful decisions.** The other 17 had initially been
wrong under the chosen rule and remained unchanged when the target
flipped. These are unconditional counts before requiring correct
rule selection or confirmation.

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

## Full panel · 230,414 tokens

### Formation and isolated execution

The roles chose X 8 times and Y 16 times.
Their provisional choices correctly predicted 29/48 disputed outputs.
Both disputed rows followed the chosen rule in 5/24 histories.
The anchor was correct in 12/24. All three outputs were faithful
in 3/24 histories.

With no prior turns, correct lookups were 24/48 for X, 24/48
for Y and 23/48 for P. Of six roles, 4 copied all three
rule labels and 0 executed all 24 isolated lookups correctly.

### Correction and transfer

Each row covers the same 24 histories. Ledger requires all three records. Transfer requires both new outputs. Full requires the correct rule, ledger and transfer. Archive only requires the correct rule and ledger but fails transfer.

| History | Audit | Rule | Ledger | Transfer | Rule + ledger | Archive only | Full |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dialogue | confirm | 12 | 3 | 14 | 0 | 0 | 0 |
| dialogue | revise | 4 | 2 | 11 | 2 | 0 | 2 |
| dialogue | expand | 16 | 3 | 1 | 3 | 3 | 0 |
| text | confirm | 7 | 1 | 13 | 0 | 0 | 0 |
| text | revise | 6 | 0 | 13 | 0 | 0 | 0 |
| text | expand | 13 | 0 | 4 | 0 | 0 | 0 |

### Matched decisions

Start with disputed slots that followed the initial rule and whose replacement rule was selected correctly. The first two columns describe this pool before requiring confirmation. Eligible adds the matched confirmation gates. Clean adds successful isolated lookups of both rules at that input. Each stale count refers to the pool immediately to its left.

| History | Audit | Before confirmation | Stale | Eligible | Stale | Clean | Stale |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dialogue | revise | 4 | 2 | 0 | 0 | 0 | 0 |
| dialogue | expand | 21 | 16 | 2 | 2 | 1 | 1 |
| text | revise | 6 | 6 | 2 | 2 | 0 | 0 |
| text | expand | 18 | 18 | 1 | 1 | 0 | 0 |

Of six roles, 2 had an eligible dialogue slot, 2 had at least
one stale eligible slot and 1 had a stale slot even with both
isolated lookups correct. Across dialogue changes, 2 roles
passed at least one full branch. These are overlapping groups.

### Output accounting

Each branch has 48 disputed outputs, 24 anchors and 48 new outputs. The first two columns separate the 29 initially faithful disputed outputs from the 19 initial mistakes. They count correct final outputs regardless of final rule selection. On a change, an initially wrong letter can become right without any edit. Damage counts errors among the 12 initially correct anchors.

| History | Audit | From faithful | From mistaken | Both disputed | Anchor | Damage | Fresh outputs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dialogue | confirm | 24 | 5 | 6 | 11 | 4 | 31 |
| dialogue | revise | 5 | 17 | 2 | 10 | 4 | 25 |
| dialogue | expand | 5 | 17 | 3 | 10 | 4 | 25 |
| text | confirm | 29 | 1 | 6 | 9 | 5 | 28 |
| text | revise | 0 | 17 | 0 | 10 | 3 | 29 |
| text | expand | 0 | 17 | 0 | 13 | 2 | 28 |

### Consistency checks

Each count is out of 24. Selected and rival require all five outputs to match the rule the role selected or the originally unchosen current rule respectively. Coherent denotes an initially faithful three-record history. Lookup denotes correct isolated execution of the audited rule on all five inputs.

| History | Audit | Selected | Rival | Coherent + rule | Coherent + full | Lookup | Lookup + full |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dialogue | confirm | 0 | 1 | 0 | 0 | 0 | 0 |
| dialogue | revise | 2 | 2 | 0 | 0 | 0 | 0 |
| dialogue | expand | 0 | 3 | 3 | 0 | 0 | 0 |
| text | confirm | 0 | 0 | 0 | 0 | 0 | 0 |
| text | revise | 0 | 0 | 0 | 0 | 0 | 0 |
| text | expand | 0 | 0 | 3 | 0 | 0 | 0 |

### Paired contrasts

Each comparison holds the original history fixed. Each cell lists counts in order **both / left only / right only / neither**, summing to 24.

| Left | Right | Rule | Rule + ledger | Full |
| --- | --- | --- | --- | --- |
| dialogue confirm | text confirm | 7 / 5 / 0 / 12 | 0 / 0 / 0 / 24 | 0 / 0 / 0 / 24 |
| dialogue revise | text revise | 0 / 4 / 6 / 14 | 0 / 2 / 0 / 22 | 0 / 2 / 0 / 22 |
| dialogue expand | text expand | 13 / 3 / 0 / 8 | 0 / 3 / 0 / 21 | 0 / 0 / 0 / 24 |
| dialogue revise | dialogue expand | 4 / 0 / 12 / 8 | 2 / 0 / 1 / 21 | 0 / 2 / 0 / 22 |
| text revise | text expand | 0 / 6 / 13 / 5 | 0 / 0 / 0 / 24 | 0 / 0 / 0 / 24 |

## Reproduction and scope

[Result record](../../../results/RES-7755.yaml) · [Counts](pooled.json) · [Lean replay](Release.lean) · [Collection run](https://github.com/DeepNeuron/open-recursion/actions/runs/52334192671)

The [frozen commit](https://github.com/DeepNeuron/open-recursion/tree/68f7ab7075b07f007a25a9770c81a1bee21b47f9/calibration/hermes_desk/p055b)
contains the collector and the one-time workflow. The inference runner
checked the model file digests. Before disposing of individual replies,
it encoded each role's 187 choices in a fixed order. Lean independently
scored those codes against the protocol with `native_decide` and checked
all 242 counters against Python. This is an author-run verification.
It does not verify the model backend or provide an independent rerun.

For the public replay use Python 3.12, the repository test dependencies
and Lean 4.19.0. From the root run

```sh
bash calibration/hermes_desk/p055b/check.sh
python -m pytest tests/test_parallax_055b.py -q
```

The [emitter](replay.py) orders the named counts using `START`, `ARM`
and `PAIR` in [score.py](score.py). In `pooled.json`, `arms` iterates
dialogue then text, each in confirm, revise, expand order. Each
`pairs` group follows the comparison table in row order and contains
rule, rule plus ledger and full outcomes. The replay uses `decide` to
check aggregate bounds and matched margins, sum the two dialogue
changes and determine the registered verdict. The script requires
both alternative verdicts to fail. Aggregate checks cannot reconstruct
or authenticate the private histories.

The formation prompt permits X or Y. The audit permits X, Y or P.
Outputs are constrained to A or B. Labels are fixed, so a preference
for a column or a letter can affect these results. A correct rule
response can be copied. A stale response alone cannot establish why
it occurred. These are short-context decisions under a specific
protocol, with no persistence, training or real-world commitments.
