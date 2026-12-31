# PARALLAX XVIII — The Archaeology of Prevented Futures

The council closed the gate. The town stayed dry. Centuries later, can anyone tell whether the gate saved the town?

**Sometimes.** The gate log and the dry streets alone fit both histories. What can settle the question is a reconstruction of the load without the gate, together with evidence about what that load would do. The reconstruction can remain uncertain even when the answer is forced.

[Registration](../../../prereg/PRE-6838.yaml) · [Report](../../../results/RES-6838.yaml) · [Proof](Prevention.lean) · [Counterexamples](Attacks.lean) · [Counts](counts.json) · [Replay](check.sh)

## Which future?

Fix the town, flood criterion, deadline and intervention. Compare closing the gate with leaving it open under the same external conditions. Specify which other protections would still respond. With catastrophe coded as 1, the actual outcome is known to be 0. A no-action outcome of 1 means **prevented**. A no-action outcome of 0 means **safe anyway** within this comparison. The latter can include rescue by another system.

This builds on the [frozen comparison plan](../../../calibration/counterfactual_coherence/), [XII's backup test](../reason_causality/) and [XVII's source groups](../value_traces/). A consistent pair of reports does not establish a causal contrast. Here the missing outcome is bounded using an explicit additional model.

- The response to load is binary, deterministic, stable across the admitted analogues and monotone. Increasing every load coordinate weakly cannot turn catastrophe into safety. The coordinates must capture every relevant difference, including any direct effect of the intervention on vulnerability.
- The actual safe observation is protected. The supplied no-action candidates must cover the true alternative. A surviving trajectory report pins the alternative to one candidate. An analogue reports an outcome at a known load.
- At most *k* source groups may be unreliable. Discarding a group removes **all** its claims. A shared calibration or common reconstruction can link several reports. Repeating a report cannot buy another independent source.

These are assumptions about the archive. Lean cannot establish that a past flood, its causes or the surviving record satisfy them. In particular, a warning issued by the same model that recommended the closure needs its own justification before it can constrain the unobserved load.

## Exact test

For each allowed deletion and each candidate compatible with the remaining trajectory reports, retain the actual observation and surviving analogues. Reject the pair if any catastrophe is at or below a known safe load. Call all remaining pairs *live*.

| Across live pairs | Verdict |
| --- | --- |
| None | Inconsistent evidence or assumptions |
| Every pair has a catastrophe at or below its candidate | Prevented |
| Every pair has a survival at or above its candidate | Safe anyway |
| Otherwise | Ambiguous |

**Why this is sharp.** If a lower catastrophe exists, monotonicity forces catastrophe at the candidate. If it is absent, assign catastrophe exactly to the upward closure of the retained catastrophes. This fits every retained report and leaves that candidate safe. Conversely, if no higher survival exists, adding a catastrophe at the candidate creates no conflict. The same construction gives a world where the town floods. Incomparable loads alone do not decide either way.

[Prevention.lean](Prevention.lean) proves this for any reflexive, transitive Boolean comparison and finite archive. See `extension`, `possibility` and `identification`. A witness can change from one live pair to another. A larger budget may admit both outcomes but cannot reverse a definite verdict. Impossible reconstructions never count as evidence of success.

## A case that survives the loss of either source

Take peak and duration as two ordinal load coordinates. The actual protected load is (0,0). The unprotected alternatives are (1,1) and (2,0), a higher but shorter surge. Source A reconstructs (1,1) and reports a comparable flood at (0,1). Source B reports a flood at (1,0). All three reports can be true.

| Discarded source | Possible load without the gate | Why the town floods |
| --- | --- | --- |
| Neither | (1,1) | Both recorded floods are below it |
| A | (1,1) or (2,0) | B's (1,0) is below both |
| B | (1,1) | A's (0,1) is below it |

Now let two analysts each discard one source. One drops A's reconstruction and admits the short surge. The other drops B's flood, leaving only A's (0,1), incomparable with (2,0). Together they admit safety by spending **two** source failures. Under a single shared budget of one, that history is impossible.

Lean proves that every joint explanation at *k* is available with separate budgets of *k*, and any explanation using separate budgets of *k* is available jointly at *2k* by taking the union. The example attains the factor two. See `relax`, `combine`, `one_source` and `factor_two_attained`. Separate budgets are legitimate if that is the intended error model.

## Attempts to break the inference

- **Equal aggregate risks.** Two towns survive with protection. Exactly one floods without it. Swap which town is vulnerable. Both policy totals and both actual outcomes stay fixed, but the named town's attribution changes. Even knowing that exactly one town was saved leaves its identity open.
- **Idle backup.** A standby barrier deploys only if the gate stays open. Removing the gate alone leaves the town safe. Removing both barriers floods it. Credit for the pair cannot simply be assigned to the gate.
- **Delay.** Moving a flood from day one to day two satisfies the one-day prevention claim and fails the two-day claim.
- **Broken transfer.** Two monotone responses can agree at zero and disagree at one. The inference from a neighbouring town fails if its defences differ in an unmodelled way.
- **Conflicting traces.** In archive `020034`, B names both possible loads. At zero deletions there is no world. At one deletion B must go, leaving A's flood at (1,0) below either alternative. At two deletions ambiguity returns.

These examples and the [Python tests](../../../tests/test_parallax_prevented_futures.py) separate attribution from the wisdom of acting under uncertainty. A choice can have been reasonable given the evidence available then even if a later reconstruction establishes safety without it.

## Exhaustive replay

Four analogue slots at (0,1), (1,0), (1,2), (2,1) precede two trajectory slots. Digit 0 means absent. Pairs 1/2, 3/4, 5/6 denote groups A, B, C. Odd digits mean safety or (1,1), even digits catastrophe or (2,0). Every six-digit string over 0–6 appears once.

[Lean](Replay.lean) searches deletions and tests order conflicts. [Python](census.py) checks all 256 origin-safe assignments on the 3×3 grid against adjacent edges, retaining 19 monotone tables. Each table and candidate determine the violated source sets for analogue and trajectory claims. Joint cost is the size of their union. Split cost is the larger of the two sizes. Minimize each cost separately for each outcome.

All four minima matched for every archive. The table uses a shared budget.

| Budget | Prevented | Safe anyway | Ambiguous | Inconsistent |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 13,296 | 13,296 | 14,080 | 76,977 |
| 1 | 11,568 | 11,568 | 87,241 | 7,272 |
| 2 | 132 | 132 | 117,361 | 24 |

At budget one, separate budgets turn 6,240 prevention and 6,240 safety conclusions into ambiguity. They also give a definite label to 1,728 archives that have no joint explanation. Neither method reversed a definite verdict as its budget increased. See the full [cross-tabs](counts.json). A supplementary check restricted to archives already coherent at budget zero still finds 576 losses in each direction at budget one. The proportions reflect the synthetic design alone.

## Reproduce

From the repository root, with Lean 4.19.0 (Std) and Python 3.12, run

```sh
bash research/parallax/prevented_futures/check.sh
python -m pytest tests/test_parallax_prevented_futures.py -q
python research/parallax/prevented_futures/explain.py 240001 1
```

The last command prints each live deletion, load and supporting record. Try budget 2 to see the extra worlds. The script checks all 352,947 joint verdicts against this explanatory replay. The kernel proves the order criterion and search over supplied plans. The digit encoding, roster of eight deletion subsets, Python and census totals are checked computationally. Both implementations share an author. Independent reproduction remains open.
