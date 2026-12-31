# AGPI-Zero 010 — The Geometry of Becoming Larger

**When is extra memory worth building?** In this finite ecology it depends on the number of uses, the price of a state, and what can be forecast before construction. A fourth state can pay for itself even when a population rarely evolves the best rule for building it.

[Plan](../../prereg/PRE-8468.yaml) · [Hypothesis](../../hypotheses/H-8468.yaml) · [Result](../../results/RES-8468.yaml) · [Lean proofs](Growth.lean)

## What an individual inherits

One lifetime has an early or late clue, equally likely. Before seeing the true timing, an individual either builds a fixed capacity or buys a forecast of the timing and builds the capacity assigned to that prediction. It pays once for every available state, including unused ones. The forecast says nothing about the cache contents.

After construction, the environment reveals the timing. We supply the best operating table for that timing and size, then charge its loss for each of N uses. The inherited rule controls investment. It does not discover the underlying table, invent a forecast or rewrite its code. Selection ranks exact expected cost, a proxy for survival. This is an offline model of differential reproduction.

### Reconstructing the operating costs

In [009](https://github.com/DeepNeuron/open-recursion/pull/446), a history consists of two independent fair cache bits. A uniform independent clue indicates which bit will probably matter. The encoder sees the bits and, only under early timing, the clue. It writes one of K states. The update receives only that state and the clue. A shared readout predicts both bits from the final state.

Sum over four histories and two clues. Charge 1 for nonzero initial activity, 4 for nonzero final activity, 39 for an incorrect indicated bit and 2 for an incorrect other bit. The last two weights model a surprise on one query in forty with doubled damage. All costs below use this eight-row scale.

| Available states | Early | Late | Mean operating loss per use |
|---:|---:|---:|---:|
| 1 | 164 | 164 | 164 |
| 2 | 28 | 92 | 60 |
| 3 | 26 | 59 | 42.5 |
| 4 | 24 | 26 | 25 |

[Forward search](capacity.py) conditions on the shared decoder, grouping histories by the initial state and choosing the cheapest update independently in each group. [Reverse search](independent.py) starts from pairs of final maps and fits a weighted majority readout. It charges for the coarsest feasible initial partition with the largest block assigned to zero. The two searches agree without importing 009.

## Growth, stasis and shrinking

For an uninformed fixed capacity K, minimize K times the construction price P plus N times the mean operating loss. The extra state is worthwhile exactly when the lifetime reduction in operating loss exceeds its construction cost.

| Price per use P/N, N positive | Optimal fixed capacity |
|---|---|
| Below 17.5 | 4 |
| Exactly 17.5 | 2, 3 or 4 |
| Between 17.5 and 104 | 2 |
| Exactly 104 | 1 or 2 |
| Above 104 | 1 |

Three is never uniquely best here. With price 40 the fixed optimum grows from two for one use to four for four uses. Under known early timing the fourth state saves 2 per use. Under known late timing it saves 33. These are states, not bits or units of tissue. The comparison concerns new construction across lifetimes, with no demolition or sunk-cost model.

## A rule for deciding when to grow

At price 10 and one use, fixed four costs 65. The best paid policy buys a 90% reliable forecast for 2, then builds two on an early prediction and four on a late prediction. Mean construction drops from 40 to 30. Mean operating loss rises from 25 to 30.1. Total loss is **62.1**, saving 2.9 after the fee.

For reliability q at least one half and nonnegative fee F, buying can strictly improve on fixed four exactly when **62q > 46 + 2F**. Below one half, invert the labels first. At fee 2 the threshold is 25/31. At 90% reliability the most the forecast is worth is 4.9. A fee of 5 makes the best paid rule lose by 0.1. With chance forecasts the optimal fixed rule wins. Reversing reliability to 10% while freezing the old rule raises loss to 86.9. Inverting its decisions restores 62.1.

### Registered population experiment

A genotype has three digits. Buy flag zero builds the first capacity a regardless of b. Flag one uses a for an early prediction and b for a late one. Each seed starts with 64 copies of 011. Every child copies the first lowest-loss table in three draws with replacement. With probability one quarter a random locus changes by flag flip or a fair one-state step clipped at 1 and 4. Neutral ranks all parents equally. There is no elite. After 60 generations we evaluate the most frequent genotype, breaking ties lexicographically. A hit is an optimal mode, not fixation.

| Condition | Optimal modes out of 32 | Mean size across final populations |
|---|---:|---:|
| 90% reliable | 5 | 3.749 |
| Neutral, scored at 90% | 1 | 2.081 |
| Chance | 32 | 3.891 |
| 10% reliable | 32 | 3.065 |

The registered descriptive comparison passed narrowly. The majority of selected runs missed the optimum. In the primary arm 26 modes were fixed four and one was 134, a paid three/four policy. No claim of statistical significance. The mean averages the realized population and integrates over equally likely predictions.

### Exploratory attack after observing the asymmetry

Why does an equally informative reversed signal look easier? The default size shares a locus with the early response. From fixed four, turning on forecasting leaves the early response at four. Even with the best dormant setting, the switch first costs two extra units. An optimal path is 044 → 144 → 134 → 124 with losses 65 → 67 → 64.55 → 62.1. The reversed problem can use 042 → 142 directly. [Graph search](accessibility.py) checks the minimum barrier over every path from 041, allowing neutral changes. Swapping which forecast shares the default swaps the complete seeded outcomes. This is a paired identity check, not independent replication.

In a second exploratory experiment, [a fourth inherited bit](layout.py) can exchange which forecast reuses the default. It is silent when forecasting is off. This adds no new expressed investment rule. We reran both polarities from flag zero for the variable layout, against locked zero and locked one. All arms now sample mutations among four loci, ignoring attempts on a locked bit. This changes the mutation rate on the first three loci, so compare only within this table.

| Forecast | Locked default | Locked mirror | Heritable layout |
|---|---:|---:|---:|
| 90% | 2/32 | 32/32 | 32/32 |
| 10% | 32/32 | 2/32 | 32/32 |

The variable layout matched the better fixed representation in both settings. It has no advantage over the best handpicked layout in either one alone. The bit can also directly swap active decisions. This experiment cannot distinguish selection for future adaptability from ordinary selection on immediate outcomes. The allowed variation itself was designed.

## Where computation can substitute for memory

A separate exact recovery task asks for the original pair of bits. Either source bit, identified by its coordinate, will remain available. The encoder must commit before knowing which. Of 16 possible one-bit summaries only XOR and its complement suffice. Store whether the bits differ. Given either survivor, copy it if the bits agreed and invert it otherwise. This produces exactly the same output as recalling both bits.

The equivalence is observable at the output only. Reading the survivor and executing the operation have costs. Reconstruction saves resources only if those costs together are below the cost of retaining the second bit, with any encoding overhead included. Flip the surviving value and both sufficient codes fail all eight cases. Erase both sources and no decoder of a single stored bit can always recover four histories, however much deterministic computation it performs. The remaining evidence supplies the missing distinction.

## Verification and data

From the repository root with Python 3.12, Lean 4.19.0 Std and pytest, run

```sh
bash research/agpi_zero_010/check.sh
python -m pytest -q tests/test_agpi_zero_010.py
```

[report.json](report.json) contains the registered sweep and all seeds in order 0 through 31. Each row gives mode, mode count, mean capacity and loss multiplied by 20. The accuracy array runs from 0 to 10 tenths. [layout.json](layout.json) keeps the separate exploratory rows, replacing the third field with the number of carriers of the swap bit. All data are synthetic. No external model or data downloads.

Lean proves the thresholds conditional on the operating table, forecast value, inversion symmetry, the barrier and an attaining path, exact reconstruction, necessity of parity up to complementation, and impossibility after total erasure. The operating table and populations are computational results. The reverse implementation and attacks are same-author checks. Independent external reproduction is pending.
