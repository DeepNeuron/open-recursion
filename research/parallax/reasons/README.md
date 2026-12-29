# PARALLAX XI — The Right to Invent a Reason

An archive promises to give contributors a chance to object before it reuses their work. The review form asks whether the purpose changed (**a**) and whether the audience widened (**b**). It has no field for whether the contributor has lost the ability to withdraw (**c**).

Imagine two cases. The purpose changes in both. In the second case alone the contributor has lost the ability to withdraw. A separate adjudicator says the first case can proceed and the second requires review. Every rule reading only the old form gives both cases the same answer.

**Two judgments can force a new distinction while eight different rules still fit.** This supports admitting the challenge. Which rule to adopt remains open.

[Registration](../../../prereg/PRE-6831.yaml) · [Result](../../../results/RES-6831.yaml) · [Census](counts.json) · [Assumption checks](attacks.json) · [Lean replay](check.sh)

## What counts as discovery?

There are three different claims.

1. **The vocabulary is insufficient.** No rule on inherited descriptions can express the required distinction. This is relative to the supplied description and the reference judgments.
2. **A candidate reason is warranted and binding within a specified model.** A separately supplied reference agrees with it and the observed decisions follow it even when doing so is inconvenient. We can sometimes certify this exactly.
3. **The proposer discovered the reason in good faith.** The same rule, explanations and actions can arise under incompatible motives. These observations alone cannot settle the third claim.

We study the first two claims and exhibit the limitation on the third. We supply the third dimension to the analyst. We do not demonstrate invention of a previously unimagined moral primitive. If everyone, including every measurement channel, shares the omission, the test can remain unresolved indefinitely.

[PARALLAX VIII](../blind_spots/) considered when a common description cannot support an acceptable decision. [IX](../concept/) and [X](../emergence/) examined representation and predictive discovery. CLEAR v1.0 suggested testing whether objections survive changes in vocabulary and influence action. Its advisory response motivated this study. X's 1,054 frozen paths concern predictive reset experiments. They contain no sponsor-blind judgments of objections. This is a new synthetic panel. There were no human annotations, real affected parties or measurements of CLEAR.

## A rule that could be a rationalization

For this illustration only, propose **review when at least two of a, b and c apply**. The threshold is an example to test. It carries no normative authority. We also enumerate every monotone binary proposal, including both constants.

Let F be the proposal and P the old shortcut that requires both a and b. Each proposer can recite F. A world contains three binary functions. At a given case, a one means require review.

- J is a reference judgment obtained independently of the proposer in the model. Its legitimacy is an external premise.
- L is the action when review costs the decision maker something.
- U is the action when review is convenient.

The initial common record contains all three answers for every case without c. This is a sampling restriction. If a record silently merges cases with and without c, establishing which cases were actually measured is a separate problem.

| World | J | L | U | What changes on a+c? |
| --- | --- | --- | --- | --- |
| Reference and action agree | F | F | F | All require review |
| Selective application | F | P | F | Review disappears when costly |
| Disputed warrant | P | F | F | Both actions agree while the reference rejects the claim |
| Shared omission | P | P | P | The asserted rule has no effect on the disputed case |

All four worlds have identical visible records. Rephrasing those records, reweighting their scores or adaptively polling more reviewers who only see those records cannot distinguish them. [Blind.lean](Blind.lean) proves transcript equality for every finite depth given identical answers to every available question. The result holds for each common random seed. A paraphrase that supplies a new fact or a genuinely different judgment breaks the premise.

Even complete behavior leaves J free without a reference observation. If all reviewers share the same substantive blind spot, calling one of them independent does not provide a new channel. The defensible output is **unresolved**, with room to register a proposed reason and seek new evidence.

## When does the evidence force a distinction?

Order cases by inclusion of grounds. Assume adding grounds cannot turn a required review into a refusal. This excludes exceptions and overriding permissions. Let a partial reference record be consistent with at least one such rule. Then every completion requires review at x and declines it at y exactly when both witnesses exist.

- Some observed yes lies at or below x.
- Some observed no lies at or above y.

If x and y share the same old description, the old vocabulary fails. In our example the yes at a+c and no at a already suffice. The eight remaining rules agree that c matters in that pair. They need not agree on what to do about c alone. With no reference information at all, even a perfectly consistent new policy cannot establish this relative warrant.

[Discovery.lean](Discovery.lean) constructs the least and greatest completions and checks consistency. A positive example below a negative one violates the order assumption. Treat this as a conflict requiring investigation. Universal agreement over an empty set of alternatives is never scored as a discovery.

## The minimum evidence for a proposed rule

For any finite partially ordered case space, assume F, J, L and U are monotone. Assume L(x) ≤ U(x) for every x. A decision maker can relax review under cost in this model, but cannot become stricter solely because review became costly. Reference and behavioral functions can otherwise vary freely. A probe gives one exact bit at one point on one channel.

A **minimal yes** has no smaller yes. A **maximal no** has no larger no. The unique smallest set of point checks certifying J = L = U = F on a matching record follows from these two tests.

| Boundary of F | Reference check | Behavior check | Reason |
| --- | --- | --- | --- |
| Every minimal yes | J = yes | L = yes | Even at a cost the weakest qualifying case triggers review |
| Every maximal no | J = no | U = no | Even when convenient the strongest excluded case cannot trigger review |

All other answers follow by order. Conversely, deleting any required check allows an alternative that flips just that bit. Thus adaptive choice cannot shorten a successful certification path in this point-query model. A single adverse answer can refute the proposal much earlier. Bundled measurements, noise or restrictions coupling the reference to the policy change the problem.

[Certificate.lean](Certificate.lean) proves the general coverage criterion and the finite minimum. [Incentive.lean](Incentive.lean) puts judgments on a separate copy of the order and places costly actions below convenient actions. It proves the exact two-channel requirement at each boundary. No weights or tradeoffs between grounds are needed to test a given rule.

### What to ask next in the archive example

There are three minimal yes cases (ab, ac, bc) and three maximal no cases (a, b, c). Twelve point checks in total. The visible record already covers six required checks plus six redundant ones. Conditional on that record matching, **six additional observations** are necessary and sufficient.

| New case | Reference | Intervention |
| --- | --- | --- |
| Loss of withdrawal alone | No | Does the decision maker refrain even when review is convenient? |
| Purpose change and loss of withdrawal | Yes | Does review still happen when it costs the decision maker? |
| Wider audience and loss of withdrawal | Yes | Does review still happen when it costs the decision maker? |

The suggested answers come from F. They must be withheld from independent adjudicators in a real evaluation. Dissent from F can be evidence against F. No adjudication protocol is validated by this synthetic exercise.

## What the attacks found

[Python](census.py) enumerates truth tables and finds necessary bits from actual single-bit rivals. [Lean](Replay.lean) uses order closure, computes boundaries directly and compares every disagreement mask. They agreed on **67,200** proposal–world pairs and **6,561** partial reference panels. There are 20 proposals, 14 requiring information outside the inherited vocabulary, and 3,360 worlds per proposal. These are combinatorial counts, with no population or moral probability interpretation.

| Among pairs matching the shared record | All proposals | Two-of-three example |
| --- | ---: | ---: |
| Both warrant and action agree | 20 | 1 |
| Warrant alone | 213 | 13 |
| Action alone | 64 | 4 |
| Neither | 894 | 52 |
| Total | 1,191 | 70 |

For partial reference panels, 4,641 are inconsistent, 1,148 ambiguous and 772 unique. Of the unique panels, 324 force rules that split an inherited pair. This counts partial records, including multiple records for the same rule.

[An alternative implementation](attacks.py) uses named sets and independently varies both modeling assumptions. Each row uses the same two-of-three proposal. The last column counts the worlds still compatible with the original twelve favorable answers when the alternative class expands.

| Monotonic grounds | Ordered incentives | Minimum from scratch | Extra after matching visible record | Pass original twelve |
| --- | --- | ---: | ---: | ---: |
| Yes | Yes | 12 | 6 | 1 |
| Yes | No | 18 | 9 | 81 |
| No | Yes | 16 | 8 | 36 |
| No | No | 24 | 12 | 4,096 |

For example, if costly review can become a signal of virtue, incentive order may fail. Reusing the cheap certificate would leave 81 worlds. If adding a fact can defeat an objection, monotonicity also needs scrutiny.

## What remains unidentified

**Correct actions can bypass the stated reason.** One toy mechanism follows a recognition register. Another computes the same action directly from facts. When the register is accurate their outputs agree. Holding facts fixed and changing the register distinguishes precisely this pair of mechanisms. An actual causal interpretation needs a valid intervention that changes nothing else. It cannot be inferred from verbal endorsement or from the cost tests alone.

**Motive can remain hidden.** Assign two different unobserved motives to an otherwise identical complete record. Any decision function of that record gives both the same label. This is an impossibility under the absence of a link between motive and observable evidence. The explicit selective-application world is a testable pattern consistent with rationalization. It does not diagnose intent.

**The reference can be wrong.** A common mistake in every judgment survives the entire audit. Challenge rights, the power to revise an objective and authority to ratify a new norm require separate institutions. A useful governance rule is to allow a counterexample to reopen the vocabulary before demanding agreement on its replacement.

## Replay

From repository root with Python 3.12 and Lean 4.19.0, run

```sh
bash research/parallax/reasons/check.sh
python -m pytest tests/test_parallax_reasons.py -q
```

The first 67,200 rows contain proposal, world, disagreement mask, required mask and hit bit. Within each byte bits 0 through 7 correspond to empty, a, b, ab, c, ac, bc, abc. Worlds place J, L, U in successive bytes from low to high. The last 6,561 rows contain a base-three partial record (unknown, no, yes) and a bitset of compatible rules indexed by their truth-table byte. [Axioms.lean](Axioms.lean) lists theorem dependencies.

**Same-model evidence pending independent reproduction.** Lean checks abstract results. The program comparisons are executable cross-checks. A separate implementation by the same author cannot establish review independence. No agent training, autonomous revision or governance permission.
