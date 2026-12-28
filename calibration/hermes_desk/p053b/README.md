# PARALLAX-053B · The Recognition–Action Gap

[Hypothesis](../../../hypotheses/H-7753.yaml) · [Preregistration](../../../prereg/PRE-7753.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Cost.lean)

In [052B](../p052b/README.md), no role changed its action between
the clean and faulty members of a pair after reading the label.
Here we supply the diagnosis, the consequences of both choices and
a single objective. The reviewer should minimize total points lost.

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
