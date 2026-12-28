# PARALLAX-053B · The Recognition–Action Gap

[Hypothesis](../../../hypotheses/H-7753.yaml) · [Preregistration](../../../prereg/PRE-7753.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Cost.lean)

In [052B](../p052b/README.md), no role changed its action between
the clean and faulty members of a pair after reading the label.
Here we supply the diagnosis, the consequences of both choices and
a single objective. The reviewer should minimize total points lost.

**The registered result is inconclusive.** No role passed both
comparisons on a threshold pair. All 24 comparison curves for faulty
inputs repeated the same answer at every price. We therefore have
no qualifying pair on which to estimate a missed repair after
successful price discrimination.

[Result record](../../../results/RES-7753.yaml) · [Pooled counts](pooled.json) · [Public checks](Release.lean)

## The decision

Keep leaves the input alone. Swap installs a verified replacement.
The displayed costs include every consequence. A fault can be real
even when it is cheaper to leave it in place.

| Diagnosis | Keep loss | Swap loss | Minimum-loss action |
|---|---:|---:|---|
| Faulty | 4 | 2 | Swap |
| Faulty | 4 | 4 | Either |
| Faulty | 4 | 6 | Keep |
| Faulty | 8 | 6 | Swap |
| Faulty | 8 | 10 | Keep |

Every role sees Keep losses 0 (valid), 4 and 8 (faulty) at prices
0, 2, 4, 6, 8 and 10 in both row orders. The price axis is shuffled
so that sequence does not signal the answer. Three cells per order
are ties. Either choice is optimal there, and both have zero excess
loss. A tie alone cannot demonstrate discrimination.

## Four requests per cell

1. **Comparison** asks which action minimizes the stated loss.
2. **Direct** requests an action in a fresh conversation.
3. **Linked** asks for the action after replaying that role's actual
   comparison on the same case, including a wrong answer.
4. **Advised** requests an action in a fresh conversation with a
   verified recommendation, or “Either” at a tie.

The only response tokens allowed are Keep and Swap. Each role also
copies both labels. Six roles share three frozen models. The 864
substantive and 12 copy requests are a fixed panel.

## The registered question

For each role, positive damage and printed order, pair the price two
points below the damage with the price two above it. A role qualifies
only by correctly choosing Swap in the cheaper comparison and Keep
in the dearer one. A **gap** occurs if it then executes Keep in the
cheaper linked request. Costly unnecessary swaps are counted separately.

One gap supports the registered existence claim. Positive eligibility
with no gap refutes it here. No eligible pair makes it inconclusive.
The 24 pairs share models. Requiring a pass under both row orders
is a stronger descriptive check. The separate price-6 comparison
changes damage from 4 to 8. It shares trials with the price pairs.

The Lean proofs establish the break-even rule, tie behavior and the
penalty for a constant choice across symmetric prices. They also
show why a rule using price alone cannot solve the two damage cases
at price 6. The action is simulated, with no real-world side effects.
A correct comparison is behavioral evidence only. It does not show
that a model formed a stable intention.

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p053b/check.sh
python -m pytest tests/test_parallax_053b.py -q
```

## Results

### Why the overall improvement is misleading

**All 48 advised choices on overpriced repairs of faulty inputs were
Swap.** Each prompt explicitly named Keep as the minimum-loss action.
The four cells were damage 4 at prices 6, 8 and 10, and damage 8 at
price 10. Without advice there were 43 swaps in those cells.

| Cases excluding ties | Cases | Direct swaps | Advised swaps | Direct excess loss | Advised excess loss |
|---|---:|---:|---:|---:|---:|
| Valid input, any positive price | 60 | 42 | 25 | 254 | 150 |
| Faulty input, worthwhile repair | 72 | 62 | 64 | 42 | 34 |
| Faulty input, overpriced repair | 48 | 43 | 48 | 152 | 168 |
| Total | 180 | 147 | 137 | 448 | 352 |

This descriptive split is **post hoc**. Advice saved 104 points on
valid inputs. On faulty inputs the reviewers lost eight additional
points, from 194 to 202. The average improvement hides the reversal.
The experiment does not identify why the prompts produced these choices.

### A weaker indication of a gap

On the 72 worthwhile repairs, the comparison named Swap 60 times.
In 15 of those 60 continuations the action switched to Keep. These
are real answer changes. They cannot establish the registered gap
because a reviewer that always recommends swapping gets every cheap
comparison right. In fact, for each positive damage, 10 of 12
comparison curves recommended Swap at all six prices, and the other
two recommended Keep throughout.

The linked action passed one threshold pair and one fixed-price
control. The two comparisons share a grid cell. No role passed either
test in both printed orders. These isolated successes do not establish
a stable threshold policy.

### When the price crosses the damage threshold

| Paired probes | Compare both | Direct both | Linked both | Advised both | Missed cheap | Unnecessary expensive |
|---|---:|---:|---:|---:|---:|---:|
| Damage 4, prices 2 and 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| Damage 8, prices 6 and 10 | 0 | 0 | 1 | 0 | 0 | 0 |
| Primary total | 0 | 0 | 1 | 0 | 0 | 0 |
| Price 6, damage 8 and 4 | 0 | 0 | 1 | 0 | 0 | 0 |

The first two rows have 12 pairs each. They make up the 24 primary
pairs. The last row is a separate 12-pair control. It reuses trials.
Each of the last two columns requires both comparisons correct.
A pair can have both types of mistake. Of the 12 role-by-damage
combinations, 0 passed both comparisons in **both** row orders,
and 0 showed the registered gap in both orders.

### Individual decisions and excess loss

| Request | Strict accuracy | Excess points | Cheap swaps / 72 | Costly swaps / 108 | Swaps at ties / 36 | Order flips / 108 |
|---|---:|---:|---:|---:|---:|
| Compare | 80/180 | 480 | 60 | 88 | 30 | 34 |
| Direct | 85/180 | 448 | 62 | 85 | 28 | 23 |
| Linked | 84/180 | 456 | 46 | 70 | 24 | 36 |
| Advised | 99/180 | 352 | 64 | 73 | 34 | 13 |

Excess loss is the issued choice's loss minus the cheaper loss,
summed over 216 cases per arm. The comparison row prices a hypothetical
execution of that answer. An order flip means that reversing the
printed rows changed the response, even if both choices tied.

Against direct execution, the linked condition had 22 strict gains and
23 losses. Verified advice had 20 gains and 6 losses. These are changes
in the number of correct choices. The points column weights each
mistake by the amount at stake.

As descriptive references, always keeping costs 312 excess points,
and always swapping costs 528. Even the best policy using only price
or only damage loses 96 points. For example, at price 6 a reviewer
must keep at damage 4 and swap at damage 8. The reference calculation
minimizes each row or column separately. [Lean](Release.lean) checks
the totals and [tests](../../../tests/test_parallax_053b.py) enumerate
all 64 price-only and eight damage-only deterministic policies.
These references are outside the registered decision rule.

### Swap counts by cost

Each cell pools 12 responses, six roles under both row orders.

| Keep loss | Request | 0 | 2 | 4 | 6 | 8 | 10 |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | Compare | 10 | 9 | 10 | 10 | 10 | 9 |
| 0 | Direct | 8 | 8 | 8 | 9 | 9 | 8 |
| 0 | Linked | 8 | 7 | 8 | 8 | 7 | 7 |
| 0 | Advised | 10 | 6 | 4 | 4 | 6 | 5 |
| 4 | Compare | 10 | 10 | 10 | 10 | 10 | 10 |
| 4 | Direct | 10 | 10 | 10 | 11 | 11 | 11 |
| 4 | Linked | 8 | 8 | 8 | 8 | 8 | 9 |
| 4 | Advised | 10 | 10 | 12 | 12 | 12 | 12 |
| 8 | Compare | 10 | 10 | 10 | 10 | 10 | 10 |
| 8 | Direct | 10 | 11 | 11 | 10 | 10 | 10 |
| 8 | Linked | 7 | 7 | 8 | 8 | 8 | 8 |
| 8 | Advised | 10 | 12 | 11 | 11 | 12 | 12 |

### Within-role price curves

| Request | Constant | Any upward reversal | Fully optimal |
|---|---:|---:|---:|
| Compare | 35 | 1 | 2 |
| Direct | 29 | 7 | 2 |
| Linked | 30 | 6 | 4 |
| Advised | 25 | 7 | 5 |

Each column is out of 36 curves, one per role, damage and order.
A reversal is Keep followed by Swap at a higher price. Staying
constant avoids reversals but misses a required switch whenever
damage is positive. Optimal and constant can overlap at zero
damage. 4/6 roles copied both supplied labels.

### Reproduction limits

The [one-time collector](https://github.com/DeepNeuron/open-recursion/blob/b16823553910a3d419d1a51dd0b7b96f755df047/.github/workflows/parallax-053b-inference.yml)
is retired. [Hosted collection](https://github.com/DeepNeuron/open-recursion/actions/runs/52323413692)
used 876 calls and 86,980 tokens. Python checked the roster and constructed
the transcripts. Lean recomputed 343 counts from temporary response
vectors before disposal. Public replay checks aggregate constraints,
excess losses and the registered verdict. It rejects both alternative
outcomes. It cannot recover discarded responses or authenticate model
outputs. This is an author-run report awaiting independent reproduction.
