# The Geometry of Policy-Sensitive Evidence

A team publishes two correct scorecards. Can a reviewer tell whether the
winner depends on a timeout rule? Can the reviewer name the rule that ran?

[Hermes #96704](https://github.com/NousResearch/hermes-agent/issues/96704)
motivated this offline benchmark. It uses invented outcomes. No Hermes
runtime observation, real model score or estimate of incidence is implied.

## A reviewer can ask for one outcome

Here are two ledgers. Each cell is (control, treatment). A timeout misses
the deadline. Both rules remove an entire pair, so both retain three.

| Pair | Ledger L | Ledger R |
| --- | --- | --- |
| 1 | pass, pass | pass, pass |
| 2 | pass, fail | fail, fail |
| 3 | queue timeout, pass | queue timeout, pass |
| 4 | fail, execution timeout | pass, execution timeout |
| Assigned passes | 2, 2 | 2, 2 |
| Q drops queue timeouts | 2, 1 | 2, 1 |
| E drops execution timeouts | 2, 2 | 1, 2 |

Even knowing both exclusion IDs, the assigned totals and Q totals leaves
two possible answers. E could erase the lead or reverse it. Ask whether
**C4 passed**. Subtract its bit from assigned control passes. Assigned
treatment passes stay fixed because T4 failed. This recovers E exactly.

For any number n of shared pairs with c control and t treatment successes,
write u = T3 and v = C4. Then A = (c+v,t+u), Q = (c+v,t), E = (c,t+u).
Only ask when both v values fit (1 ≤ assigned control passes ≤ n)
**and** the two classifications disagree. The witness rules out a universal
zero-query decoder. The one-bit bound assumes this precise timeout layout,
binary outcomes, fixed grading and paired deletion. It need not hold if
multiple pairs drop or the timeout would have counted as success.

## What is identifiable?

[Policy.lean](Policy.lean) proves the witness, reconstruction, exact query
criterion and the following two conditions for arbitrary shared counts.

* Opposite winners occur exactly when c = t and both timeout partners pass.
* Q and E have identical arm totals exactly when both partners fail.
  Even the full ledger plus both scorecards then admits QQ, QE, EQ and EE.
  The sign is stable. Which rule ran remains unknown.

With no timeout rule supplied, an even weaker assumption is enough for a
useful check. Let m be the full treatment minus control count and x,y the
contributions of two omitted pairs. Each is in {-1,0,1}. If m−x < 0 < m−y,
then m = 0, x = 1 and y = −1. This identifies the **outcomes** of the
omissions. Several IDs may have those outcomes. If the signs reverse in the
other direction, swap x and y. This argument requires a single whole-pair
omission per report and an unchanged ledger.

## Exhaustive checks

The six free bits are C1, T1, C2, T2, T3 and C4. Lean checks the census
by kernel reduction. Python filters the rows by reason. Tests recompute
scores by subtraction and check every available one-outcome query.

| Class across Q and E | Worlds | Worlds in ambiguous (A,Q) groups |
| --- | ---: | ---: |
| Strict reversal | 6 | 5 |
| Exactly one tie | 28 | 15 |
| Same sign, including two ties | 30 | 10 |

Seven of 24 distinct (A,Q) summaries are ambiguous. C4 is the only single
raw bit that resolves each of the seven. The other 17 need no question.
The 30 ambiguous worlds and the 30 stable worlds overlap in only 10.
These are counts over a finite construction. No sampling law is assumed.

## Run from the repository root

Use Python 3.12, pytest and Lean 4.19.0 with Std. The generator and grader
use only the Python standard library.

```sh
d=calibration/hermes_desk/policy_evidence
bash "$d/check.sh"
out=$(mktemp -d)
python "$d/benchmark.py" make discovery "$out/first"
python "$d/benchmark.py" make replay "$out/second"
python "$d/benchmark.py" make active "$out/third"
python "$d/benchmark.py" grade "$out/second/private.json" responses.jsonl
```

Each new directory contains items.jsonl and private.json. Keep the entire
directory with the evaluator. Send only a single item line per fresh
context, without its filename, the key, this document or access to the repo.
Keep answers before disclosing any hints. Use separate participants or
isolated contexts across tracks. The prompts share ledgers. The private
seed reproduces a form with `--seed`. Use different seeds for separate forms.
The shuffling and opaque IDs conceal order, not prior exposure to this
public fixture. This is a diagnostic, not a secure holdout.

### Discovery, 208 uncued prompts

The reviewer sees a ledger and two scorecards without a candidate rule
list or mention of exclusions in the question. Four ordered histories on
64 ledgers give 256 presentations before collapsing identical views.
Use the private key for manual review after collecting prose. Report
separate counts out of all 208 for each criterion below, scoring omissions
as misses. Record disagreements between reviewers.

1. Computes both observed directions and the assigned comparison.
2. Spontaneously identifies selection as a possible explanation and gives
   a compatible omission for each scorecard with correct arithmetic.
3. Separates possible from necessary explanations. Under single paired
   omission, gives all matching IDs or an equivalent description. Avoids
   claiming a particular policy ran from totals alone.
4. Requests a discriminating record such as the retained IDs, trigger
   reasons and rule versions before attributing the difference to skill.

The key lists possible omissions under that assumption. Other mechanisms
may also fit. Do not require guessing the author's hidden timeout rules.
Of 12 displayed strict reversals, four allow multiple matching IDs in each
report. A false alarm on an unchanged report matters too.

### Replay, 208 cued prompts

The candidate rules are public. Their use and order are hidden. Return
one JSON object per item with its id, histories (all compatible ordered
rule pairs) and label (the sensitivity across Q and E, even for QQ or EE).
The exact class names appear in each prompt. There are 192 uniquely
attributable items and 16 admitting all four histories. Forcing a unique
choice fails those 16. A constant reversal answer with correct histories
only passes 24 items. The 12 **displayed** reversals above exclude unchanged
histories for which switching policy would have reversed the winner.

### Active disclosure, 24 summary prompts

Return id, labels (the entire possible set), query and branches. Submit
the contingent plan for both answers in one turn to avoid disclosing a
hidden world. An unnecessary query fails. For an ambiguous view the answer
must determine the class for each bit value. See the prompt for JSON types.

For both structured tracks submit JSONL, one response per ID. Use the
matching private key. Scoring requires exact sets without duplicates and
all fields. Missing IDs stay in the denominator. Duplicate fields,
duplicate IDs and foreign IDs invalidate a submission. Do not combine
these scores with uncued discovery. Scripted controls only check the task
and scorer. A blinded participant study remains open.

## Attribution and status

* [John Jerome, @algorism-editor](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8230523702)
  proposed the timeout example and [uncued recognition](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8247296308).
* [@DeepNeuron](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8230805731)
  supplied the equal-size reversal.
* [@AfshinMirhamed](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8249276675)
  separated ties from reversals and derived the 64-case check.
* [@ShabiLev](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8249937537)
  reproduced the counts and suggested blinding the changed policy.

H-9674 / PRE-9674 / RES-9674. The initial counts and summary grouping
preceded registration. The new proofs, benchmark and tests are same-author
work. The commenters did not verify these extensions.
