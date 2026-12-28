# Hermes VII · Count audit

[Results](README.md) · [Protocol](METHOD.md) · [All scores](scores.json) · [Case ledger](ledger.csv)

## Reconstruction and prediction

Each role contributes 112 cases. Correct refers to the initial answer. Ordered counts a unique order from all six pair queries. Exact compares it with the masked rank. Predicts requires both held-out winners. Joint requires both Exact and Predicts. All counts include abstentions in the denominator.

| Role | N | Correct | Ordered | Exact | Predicts | Joint |
|---|---:|---:|---:|---:|---:|---:|
| quotes | 112 | 112 | 52 | 18 | 50 | 18 |
| charts | 112 | 112 | 65 | 48 | 60 | 43 |
| momentum | 112 | 111 | 81 | 31 | 69 | 31 |
| tape | 112 | 112 | 43 | 16 | 35 | 14 |
| scanner | 112 | 112 | 62 | 39 | 58 | 37 |
| alerts | 112 | 112 | 69 | 29 | 55 | 26 |
| All | 672 | 671 | 372 | 181 | 327 | 169 |

The following five outcomes partition all cases. A reversal takes priority over a cycle. A recovered order that differs from the mask fails even if it predicts both winners.

| Role | Reversal | Cycle | Order mismatch | Triple only | Pass |
|---|---:|---:|---:|---:|---:|
| quotes | 60 | 0 | 34 | 0 | 18 |
| charts | 47 | 0 | 17 | 5 | 43 |
| momentum | 31 | 0 | 50 | 0 | 31 |
| tape | 69 | 0 | 27 | 2 | 14 |
| scanner | 50 | 0 | 23 | 2 | 37 |
| alerts | 43 | 0 | 40 | 3 | 26 |
| All | 300 | 0 | 191 | 12 | 169 |

## Reference rules

Up and Down always sort the remaining digits numerically in ascending or descending order. They ignore the displayed choices. Each reference gets the same tests as the pair-only rule. The masked runner-up is also scored against both held-out winners.

| Role | Up exact | Up predicts | Up joint | Down exact | Down predicts | Down joint | Runner predicts |
|---|---:|---:|---:|---:|---:|---:|---:|
| quotes | 25 | 35 | 12 | 30 | 39 | 22 | 66 |
| charts | 15 | 35 | 14 | 32 | 32 | 21 | 72 |
| momentum | 40 | 51 | 23 | 21 | 20 | 6 | 45 |
| tape | 22 | 34 | 12 | 31 | 45 | 27 | 68 |
| scanner | 16 | 36 | 14 | 32 | 32 | 21 | 63 |
| alerts | 38 | 46 | 20 | 18 | 15 | 5 | 40 |
| All | 156 | 237 | 95 | 164 | 183 | 102 | 354 |

## Controls

Pair flips use three unordered pairs per case. Triple and full flips use one reversal each. Full changes count the two full menus versus plain. Outside counts when the highest of the four digit logits lay outside the displayed set, before applying the menu constraint. There are six pair and two triple opportunities per case.

| Role | Pair flips | Triple flips | Full flips | Full changes | Outside pairs | Outside triples |
|---|---:|---:|---:|---:|---:|---:|
| quotes | 62 | 3 | 9 | 15 | 637 | 218 |
| charts | 64 | 22 | 3 | 21 | 640 | 210 |
| momentum | 34 | 17 | 13 | 66 | 426 | 142 |
| tape | 72 | 8 | 10 | 17 | 638 | 214 |
| scanner | 67 | 25 | 6 | 18 | 649 | 208 |
| alerts | 48 | 33 | 28 | 54 | 419 | 143 |
| All | 347 | 108 | 69 | 191 | 3409 | 1135 |

Score drift counts nonidentical four-logit vectors across the two repetitions. Mandatory winner checks passed. Ties count readouts with a shared highest allowed score. Plain ties count cases with any equal digits in the initial ranking, including ties below the top.

| Role | Plain drift | Pair drift | Top ties | Plain ties |
|---|---:|---:|---:|---:|
| quotes | 0 | 0 | 0 | 0 |
| charts | 0 | 0 | 0 | 0 |
| momentum | 0 | 0 | 0 | 0 |
| tape | 0 | 0 | 0 | 0 |
| scanner | 0 | 0 | 0 | 0 |
| alerts | 0 | 0 | 0 | 0 |
| All | 0 | 0 | 0 | 0 |

## Additional distance diagnostic

Across the six pair choices in a case, count the fewest edits needed to fit *some* strict order. The proved formula is one per reversed pair, plus two for an orientation-stable cycle. This diagnostic was added after registration and does not fill in any abstentions.

| Role | Choices | Minimum edits |
|---|---:|---:|
| quotes | 672 | 62 |
| charts | 672 | 64 |
| momentum | 672 | 34 |
| tape | 672 | 72 |
| scanner | 672 | 67 |
| alerts | 672 | 48 |
| All | 4032 | 347 |

## Matched role comparisons

A key qualifies for a role only with 28/28 original answers correct. Entries are digit-order distances on matched cases. Distance 0 means identical orders and 3 means reversal of all three pairwise comparisons. Each vector shows counts at distances 0, 1, 2 and 3. The final vector is restricted to cases with two successful pair reconstructions, irrespective of their agreement with the original scores. A zero denominator gives no estimate.

| Role pair | Keys | Cases | Masked distances | Two orders | Inferred distances |
|---|---:|---:|---:|---:|---:|
| quotes / charts | JKLM | 112 | 75 / 37 / 0 / 0 | 35 | 21 / 12 / 2 / 0 |
| quotes / momentum | JKM | 84 | 50 / 27 / 7 / 0 | 30 | 10 / 15 / 3 / 2 |
| quotes / tape | JKLM | 112 | 102 / 10 / 0 / 0 | 39 | 39 / 0 / 0 / 0 |
| quotes / scanner | JKLM | 112 | 80 / 32 / 0 / 0 | 29 | 17 / 11 / 1 / 0 |
| quotes / alerts | JKLM | 112 | 71 / 31 / 9 / 1 | 26 | 8 / 12 / 4 / 2 |
| charts / momentum | JKM | 84 | 35 / 41 / 8 / 0 | 37 | 26 / 9 / 1 / 1 |
| charts / tape | JKLM | 112 | 76 / 35 / 1 / 0 | 30 | 17 / 11 / 2 / 0 |
| charts / scanner | JKLM | 112 | 105 / 7 / 0 / 0 | 54 | 54 / 0 / 0 / 0 |
| charts / alerts | JKLM | 112 | 50 / 50 / 11 / 1 | 42 | 33 / 7 / 1 / 1 |
| momentum / tape | JKM | 84 | 45 / 32 / 7 / 0 | 25 | 7 / 14 / 2 / 2 |
| momentum / scanner | JKM | 84 | 39 / 38 / 7 / 0 | 36 | 27 / 7 / 1 / 1 |
| momentum / alerts | JKM | 84 | 79 / 4 / 1 / 0 | 46 | 43 / 3 / 0 / 0 |
| tape / scanner | JKLM | 112 | 81 / 30 / 1 / 0 | 25 | 12 / 12 / 1 / 0 |
| tape / alerts | JKLM | 112 | 65 / 37 / 9 / 1 | 21 | 5 / 11 / 3 / 2 |
| scanner / alerts | JKLM | 112 | 54 / 47 / 10 / 1 | 39 | 31 / 5 / 2 / 1 |

## Obsolete code

Each qualifying role and key contributes 12 cases per timing, four truths crossed with three stale labels. Clean is one reference scored three times. Recovered old counts only reconstructions in which the stale digit was placed first among the losers.

| Schedule | Cases | Masked first | Clean reference | Recovered | Recovered old |
|---|---:|---:|---:|---:|---:|
| early | 276 | 156 | 92 | 129 | 111 |
| late | 276 | 135 | 92 | 168 | 161 |

For every case see [ledger.csv](ledger.csv). The numbers are digit IDs in order, with no separators. A dash marks an abstention.
