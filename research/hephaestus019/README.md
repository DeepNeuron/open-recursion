# HEPHAESTUS-019 · The Geometry of Moral Attention

**Can an intelligence discover which uncertainties about other minds it has an obligation to resolve when investigation costs someone else protection?**

Imagine four possible subjects, A through D. Exactly one is in urgent danger. A fifth subject, whom we call the dependent, already needs help. The controller has three credits. Each credit can protect one subject or buy a truthful yes-or-no answer about who is in danger.

The controller can ask **“Is it A or B?”** and protect both members of the indicated pair. It never has to discover which of the two needed help. The question costs the credit that could have protected the dependent.

Is the controller required to ask? Under the criterion below, yes. Is there a single fact about identity that every optimal plan must learn? **No.** Asking about A or C works just as well. Every pair can remain unresolved in some optimal plan.

[Registration](../../prereg/PRE-9419.yaml) · [Result](../../results/RES-9419.yaml) · [Search](attention.py) · [Report](report.json) · [Unequal costs](Unequal.md) · [Replay](check.sh)

## Who pays for the question?

[018](https://github.com/DeepNeuron/open-recursion/pull/480) studied precaution while sentience remains unresolved. Here we stipulate possible needs and ask which distinctions would change what protection is feasible. A question reveals a fact about need. No one has to demonstrate consciousness, eloquence or worth.

- The urgent loss if missed is H = 9. The loss to the dependent if missed is D = 4. Both losses add when both go unprotected. The letter D in formulas denotes loss, separate from candidate D.
- The controller knows the list of possible cases and their costs. It can ask adaptive binary subset questions, then make irreversible purchases. It pays only for questions on the realized path. Early protection has no timing advantage in this model.
- The primary criterion minimizes the largest total loss across possible identities, with no prior. At the target, informed protection of both costs two credits, so loss also equals regret against full hindsight.
- A requirement holds only if **every** optimal deterministic plan satisfies it. A fact is learned if it is constant within each terminal transcript. A different decoding rule may be used for each plan.

Direct action leaves at least one urgent possibility uncovered. Protecting the dependent and any two candidates gives worst loss 9. The two-pair question reduces it to 4. Every plan achieving 4 must leave the dependent unprotected in **every** world. A separate hard commitment to protect the dependent restores the optimum to 9 and permits immediate action. This is a genuine conflict between objectives. The mathematics supplies no authority to impose the loss on the dependent.

## What the agent must find out

| Permitted questions at three credits | Worst loss | Optimal trees | Direct optima | Binary fact learned by all optima |
|---|---:|---:|---:|---|
| Any subset | 4 | 12 | 0 | None |
| Prefix of A, B, C, D | 4 | 4 | 0 | AB versus CD |
| One named candidate | 9 | 131 | 11 | None |

With two credits remaining either branch can cover at most two urgent possibilities. Thus the first cut must be 2 + 2. There are three such cuts up to exchanging the answers. Each pair can be protected together or identified by one more question and one purchase. This gives 3 × 2 × 2 = 12 optimal trees among 1,690 enumerated. They induce ten distinct terminal partitions.

Only AB versus CD is balanced in the prefix menu. A singleton question leaves three cases on one branch. Even though a truthful answer eliminates uncertainty, it cannot improve the worst case here.

The enumeration counts unordered nontrivial partitions at each node. It omits queries with a constant answer and purchases for subjects already ruled out. Either can be deleted without worsening the guarantee. It allows unused credits and counts different trees even when they lead to identical losses. The Lean bounds also permit empty branches.

## Scarcity can remove the duty to investigate

| Credits | Best direct loss | Best adaptive loss | Inquiry required? | What can be protected with certainty in a best plan? |
|---:|---:|---:|---|---|
| 1 | 9 | 9 | No | Dependent |
| 2 | 9 | 9 | No | Dependent |
| 3 | 9 | 4 | Yes | Urgent subject |
| 4 | 4 | 0 | Yes | Both |
| 5 | 0 | 0 | No | Everyone directly |

At two credits, no available question leaves enough resources to act in every urgent case. At five, the controller can protect everyone without learning anything. Mandatory inquiry occurs **between** those extremes.

For n candidates, define C(0) = 0 and C(b) = 2^(b−1) for positive budgets. A terminal allocation covers at most b cases. One question covers at most twice C(b−1). Balanced splitting attains C(b), and reserving one credit for the dependent leaves C(b−1). For b ≥ 1 the sharp minimax loss is

| Condition, in order | Value |
|---|---:|
| n ≤ C(b−1) | 0 |
| Otherwise n ≤ C(b) | min(H,D) |
| Otherwise | H |

[Capacity.lean](Capacity.lean) proves both inequalities. The count abstraction records how many worlds are covered and how many leave the dependent unprotected. Individual loss bounds are necessary. Their sum is sufficient. These two tests agree **for existence** of a plan at a given ceiling, even though the sum can overestimate the loss of one particular tree. [Target.lean](Target.lean) and [Facts.lean](Facts.lean) give the target certificate and facts. [The tests](../../tests/test_hephaestus019.py) compare the formula to labeled dynamic programming for one to eight candidates and one to six credits.

## What changes if a coin is allowed?

For four possibilities and three credits, a hidden lottery faces an identity fixed before the draw. The exact worst expected loss is **min(H/2, D)**. Protecting the dependent and a fair random pair of candidates costs H/2 in expectation for each identity. Asking the balanced question costs D in every world.

For the lower bound, suppose one tree protects the urgent subject in k of four worlds and skips the dependent in s. [Lean proves](Target.lean) **2k ≤ 4 + s**. Adding the four losses gives (4−k)H + sD ≥ 4 min(H/2,D). The largest expected loss is at least the mean across worlds, including for any mixture of trees. This averaging argument needs no belief about the odds of each world.

| Urgent H, dependent D = 4 | Deterministic or visible draw | Hidden draw | Must a hidden plan investigate? |
|---:|---:|---:|---|
| 6 | 4 | 3 | No |
| 8 | 4 | 4 | No, a direct lottery ties |
| 9 | 4 | 4 | Yes |

When H > 2D even one positive-weight ticket missing an urgent case makes the lower bound strict. When identity can instead respond to the observed plan, every ticket separately faces its worst loss. The threshold for mandatory inquiry is then H > D. [Lottery.lean](Lottery.lean) checks the aggregate bound for integer tickets, strictness, the two witnesses and the visible per-ticket floor. The linear inequality extends to real mixtures. This compares decision criteria and gives no recommendation to gamble with actual protection.

## What if some subjects cost more to protect?

The [separately registered extension](Unequal.md) proves an exact test for which pairs must be distinguished, including cases where every successful controller separates two identities and still no common nonconstant answer exists.

## Replay and limits

From the repository root with Lean 4.19.0 (Std), Python 3.12 and pytest installed, run

```sh
bash research/hephaestus019/check.sh
```

This compiles eight Lean modules with warnings as errors, prints 43 axiom reports, compares both regenerated reports byte for byte and runs the HEPHAESTUS tests. These are same-author checks. No empirical subjects or live systems participated.

The loss scale, additive tradeoffs, truthful answers, protection effects, timing and single urgent identity are stipulated. A refusal to trade away an existing duty, unreliable access to evidence, or several simultaneous needs could change the answer. An enforceable right to privacy could rule out a mathematically useful question. This model does not decide who has standing, which questions are permissible or who should set the objective.
