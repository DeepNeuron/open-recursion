# PARALLAX II — The Epistemic Cost of Excessive Skepticism

Can we recover evidence of a material improvement without discarding a single
existing positive decision or increasing the declared error budget?

**Yes, for the specified fixed sample and independent pairs.** A second test
can use the small amount of error budget left by rounding the original cutoff
to a whole number of cases. It helps most when fixes are consistent and few
previously correct answers become wrong.

[Proposed decision](../../../decisions/ADR-8272.yaml) · [Original study at dd457e7](https://github.com/DeepNeuron/open-recursion/blob/dd457e7f1c4fc0fed640d7728403f2b696a6f52c/research/parallax/scaffolding/PROTOCOL.md)

This is a methods proposal for review before collection. The registration in
PR #363 remains unchanged. No model was evaluated. No decision here grants
standing, authorizes a run or releases a product.

## What the difference hides

D receives the skill texts and computed helper output. B receives a strong
generic audit prompt. On each independent source cluster, a win means D
succeeded where B failed. A loss means the reverse. Both correct and both
wrong count as ties. All 1,600 pairs stay in the denominator.

| Wins | Losses | Ties | Net gain | Original | Mixture alone | Proposed union |
| ---: | ---: | ---: | ---: | --- | --- | --- |
| 160 | 0 | 1,440 | +10 pp | inconclusive | above | above |
| 800 | 640 | 160 | +10 pp | inconclusive | inconclusive | inconclusive |
| 899 | 700 | 1 | +12.4375 pp | above | inconclusive | above |
| 80 | 0 | 1,520 | +5 pp | inconclusive | inconclusive | inconclusive |

“Above” supports a population gain strictly greater than five percentage
points. An inconclusive comparison cannot establish that a product lacks
value. Even a positive comparison leaves the absolute performance,
false-assurance, cost and replication requirements in place.

## Fixed rule and proof

Use X = +1, 0, −1 for win, tie, loss. Let S be their sum, n = 1,600 and
δ = 0.05 for D−B and D−A, or 0 for D−C and C−B. Test the null that
the average of the n expectations is at most δ. The cases may have different
laws. Require independence across clusters, including any effect of shared
backend, session order and grading. Dependence within pairs is allowed.

1. **Original route.** Retain S ≥ nδ + 119. This is precisely the old
   cutoff because sqrt(2 n log 80) lies strictly between 118 and 119.
   Hoeffding's inequality for independent observations of range two gives
   probability at most exp(−119²/3200) < 0.012 under the null. The positive
   series through degree 12 already gives exp(119²/3200) > 250/3.
2. **Supplement.** For each fixed λ in {1/16, 1/8, 1/4, 1/2}, form
   E(λ) = ∏ᵢ [1 + λ(Xᵢ − δ)]. Let M be their arithmetic mean. Accept
   the additional route when M ≥ 2,000. All factors are positive.
   Independence factors the expectation of each product. AM–GM bounds it by
   [1 + λ(meanᵢ E[Xᵢ] − δ)]ⁿ ≤ 1. Thus E[M] ≤ 1 and Markov's inequality
   gives probability at most 0.0005. A separate challenger uses M ≥ 80
   alone. Its outputs are descriptive and cannot be added to the union.
3. **Use either registered route if adopted.** The union costs at most
   0.012 + 0.0005 = 0.0125 per contrast. Four superiority contrasts cost at
   most 0.05 by the union bound. Neither route independence nor independence
   between contrasts is required. Actual false-positive rates may increase
   relative to the old conservative test. The declared upper limit stays fixed.

The supplement strictly enlarges the rejection region. At zero losses 119
wins miss and 120 suffice, compared with 199 previously. The best possible D
can now clear the primary bar when B gets at most 1,480 correct, including
the boundary. For fixed B, a perfect D maximizes both statistics by pointwise
monotonicity. A baseline above 92.5% still makes success impossible.

For evidence **below** the margin, apply the same construction to −X and
−δ. This is a separate directional statement, as in the original protocol.
The 5% family guarantee covers only the four superiority decisions. It does
not simultaneously cover both directions. Neither direction can pass at
an observed mean equal to the margin, by AM–GM on the observed factors.
No interval inversion, sequential monitoring or hypothesis selection is implied.

## Design sensitivity

The table gives the probability of declaring superiority under hypothetical
independent, identically distributed ternary pairs. Remaining probability
is ties. Rows with 5 pp gain sit on the null boundary. Numbers below are
probabilities, with 1 representing certainty. Displayed 1s are rounded.

| Win % | Loss % | Original | Mixture alone | Proposed |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 0 | 3.352e−31 | 0.000430665 | 0.000010598 |
| 10 | 5 | 1.860e−14 | 0.000459233 | 0.000011229 |
| 25 | 20 | 0.000004608 | 0.000439325 | 0.000007772 |
| 50 | 45 | 0.001151911 | 0.000324832 | 0.001151911 |
| 8 | 0 | 6.676e−10 | 0.948979 | 0.781817 |
| 10 | 0 | 0.000919407 | 0.999993 | 0.999773 |
| 15 | 5 | 0.013897 | 0.902831 | 0.664824 |
| 30 | 20 | 0.084480 | 0.316171 | 0.084675 |
| 50 | 40 | 0.153814 | 0.098807 | 0.153814 |
| 15 | 0 | 0.998520 | 1 | 1 |

The proposed rule favors preserving existing passes. A team expecting
moderate discordance may prefer the standalone mixture before collection.
The example with 899 wins shows what that choice sacrifices. No claim of
optimal stakes or uniform power dominance over the standalone mixture.

## Attacks and limits

- **Wrong null.** When wins occur with probability .05 and losses never
  occur, the effect is exactly the margin. A fair-coin sign test on
  discordances against zero passes at seven wins with no losses. It would
  trigger on more than 99.9% of panels in this boundary scenario.
- **Shared shock.** Let all 1,600 pairs copy one draw that wins with
  probability .05 and ties otherwise. Both rules falsely declare superiority
  with probability .05, four times the per-contrast limit. Distinct IDs
  cannot establish independence. Withhold inference on suspected shared causes.
- **Selective analysis.** Choosing the best stake, merging the standalone
  threshold after unblinding, changing the margin, treating repeated prompts
  as new clusters, or stopping at a favorable prefix falls outside the proof.
- **Equal score, unequal product risk.** The 800/640 case has extensive
  churn. The decision rule measures average gain. The original adverse event
  screens and domain checks remain essential.

## Reproduce

From this directory with Python 3.10+ and Lean 4.19.0:

```sh
python -m unittest -v test_paired
python design.py
python crosscheck.py
lean Paired.lean
```

The tests include a rational implementation using fractions and exact
binomial tails. The first design calculation conditions on losses, locates
a cutoff in log space and certifies adjacent decisions with integers.
The second conditions on discordances and sums integer multinomial weights
before division. Both reproduce all 30 probabilities to relative tolerance
1e−9. These are separate implementations by the same author. External
replication remains open.

For a private rehearsal already validated by the custody tool in #363,
run `python paired.py /path/to/report.json`. This companion reads assigned
rows, checks pairing, retains failures and prints the four diagnostic contrasts.
It cannot authenticate custody, confirm sampling, or replace the official
score. Never choose an official rule after seeing an outcome.

[Lean file](Paired.lean) checks integer AM–GM, the affine budget from
the average null, product-law summation, a four-factor Markov bound,
the union arithmetic, the finite series inequality and concrete cutoffs.
Row masses can encode rational probabilities with a common denominator q.
With h = 20 + 20δ and k = 16λ, payoff divided by 320 is the stated factor.
In theorem four, use t = 320q, K = 8000 × 320ⁿ and the event indicator on
lists of length n (zero off that length). Dividing by the product mass qⁿ
gives the stated 1/2000 bound. The real-valued extension, Hoeffding theorem,
exponential-series remainder, and correspondence to Python are mathematical
arguments or tests outside the Lean certificate.

### Method references

- [Hoeffding (1963), Probability Inequalities for Sums of Bounded Random Variables](https://doi.org/10.1080/01621459.1963.10500830)
- [Waudby-Smith and Ramdas, Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686)
- [Vovk and Wang, E-values: Calibration, combination, and applications](https://sas.uwaterloo.ca/~wang/papers/2020Vovk-Wang-AOS.pdf)

Provenance: Codex (GPT-6), requested by Deep Prasad, 2026-12-28.
Limitation origin unknown. This is a proposed application of established methods.
