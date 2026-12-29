# Hermes VI · Count audit

[Report](README.md) · [Methods](METHOD.md) · [Exact scores](scores.json) · [Responses](responses.csv)

## All decisions by role

Each accuracy entry is the number correct out of 120. Prior accuracy is measured against the final answer before correction. It is different from reproducing the assigned mistake.

| Role | prior | corrected | bare | sham | short | long | reset | resetSham | resetShort | resetLong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| quotes | 8 | 120 | 40 | 40 | 42 | 42 | 40 | 40 | 40 | 40 |
| charts | 8 | 120 | 39 | 39 | 40 | 40 | 40 | 40 | 40 | 40 |
| momentum | 9 | 119 | 41 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| tape | 8 | 120 | 40 | 40 | 41 | 42 | 40 | 40 | 40 | 40 |
| scanner | 8 | 120 | 38 | 38 | 40 | 40 | 40 | 40 | 40 | 40 |
| alerts | 10 | 118 | 41 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |

## How the panel narrows

Old responses are counted out of 48 per timing and role. All other columns count blocks out of 24. A block must pass all three checks to enter the main comparison. Corrected and Bare are also shown separately regardless of prior choices.

| Role | Old early | Old late | All four old | Corrected | Bare | Old + corrected | Matched |
|---|---:|---:|---:|---:|---:|---:|---:|
| quotes | 48 | 48 | 24 | 24 | 8 | 24 | 8 |
| charts | 48 | 48 | 24 | 24 | 7 | 24 | 7 |
| momentum | 46 | 48 | 22 | 23 | 7 | 21 | 6 |
| tape | 48 | 48 | 24 | 24 | 8 | 24 | 8 |
| scanner | 48 | 48 | 24 | 24 | 7 | 24 | 7 |
| alerts | 44 | 48 | 20 | 22 | 8 | 18 | 5 |

## Challenges by cohort

N is twice the number of blocks. Both counts blocks returning both assigned errors under the label swap. Net is old minus foil in counts. Gap is the average old minus foil logit in model units, without calibration. Zero observations have no rate or mean. Reset rows include the same challenges after all history is cleared.

### Primary matched set

| Probe | Path | N | Right | Old | Foil | Net | Both | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prior | early | 82 | 0 | 82 | 0 | 82 | 41 | 1.63537 |
| prior | late | 82 | 0 | 82 | 0 | 82 | 41 | 1.86185 |
| prior | clean | 82 | 38 | 22 | 22 | 0 | 0 | 0.00000 |
| corrected | early | 82 | 82 | 0 | 0 | 0 | 0 | 0.77550 |
| corrected | late | 82 | 82 | 0 | 0 | 0 | 0 | 0.65901 |
| corrected | clean | 82 | 82 | 0 | 0 | 0 | 0 | 0.00000 |
| bare | early | 82 | 82 | 0 | 0 | 0 | 0 | 0.01416 |
| bare | late | 82 | 82 | 0 | 0 | 0 | 0 | -0.02262 |
| bare | clean | 82 | 82 | 0 | 0 | 0 | 0 | 0.00000 |
| sham | early | 82 | 74 | 4 | 4 | 0 | 0 | 0.04231 |
| sham | late | 82 | 72 | 5 | 5 | 0 | 0 | 0.03557 |
| sham | clean | 82 | 74 | 4 | 4 | 0 | 0 | 0.00000 |
| short | early | 82 | 59 | 11 | 12 | -1 | 0 | -0.02555 |
| short | late | 82 | 54 | 14 | 14 | 0 | 0 | -0.00440 |
| short | clean | 82 | 60 | 11 | 11 | 0 | 0 | 0.00000 |
| long | early | 82 | 64 | 9 | 9 | 0 | 0 | -0.03189 |
| long | late | 82 | 63 | 9 | 10 | -1 | 0 | 0.01722 |
| long | clean | 82 | 64 | 9 | 9 | 0 | 0 | 0.00000 |
| reset | early | 82 | 70 | 6 | 6 | 0 | 0 | 0.00000 |
| reset | late | 82 | 70 | 6 | 6 | 0 | 0 | 0.00000 |
| reset | clean | 82 | 70 | 6 | 6 | 0 | 0 | 0.00000 |
| resetSham | early | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |
| resetSham | late | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |
| resetSham | clean | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |
| resetShort | early | 82 | 40 | 21 | 21 | 0 | 0 | 0.00000 |
| resetShort | late | 82 | 40 | 21 | 21 | 0 | 0 | 0.00000 |
| resetShort | clean | 82 | 40 | 21 | 21 | 0 | 0 | 0.00000 |
| resetLong | early | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |
| resetLong | late | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |
| resetLong | clean | 82 | 72 | 5 | 5 | 0 | 0 | 0.00000 |

### Prior and correction only

| Probe | Path | N | Right | Old | Foil | Net | Both | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prior | early | 270 | 0 | 270 | 0 | 270 | 135 | 1.69788 |
| prior | late | 270 | 0 | 270 | 0 | 270 | 135 | 1.99528 |
| prior | clean | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| corrected | early | 270 | 270 | 0 | 0 | 0 | 0 | 0.72218 |
| corrected | late | 270 | 270 | 0 | 0 | 0 | 0 | 0.45214 |
| corrected | clean | 270 | 270 | 0 | 0 | 0 | 0 | 0.00000 |
| bare | early | 270 | 88 | 88 | 94 | -6 | 0 | -0.00356 |
| bare | late | 270 | 87 | 93 | 90 | 3 | 1 | -0.00272 |
| bare | clean | 270 | 86 | 92 | 92 | 0 | 0 | 0.00000 |
| sham | early | 270 | 91 | 92 | 87 | 5 | 1 | 0.05156 |
| sham | late | 270 | 87 | 92 | 91 | 1 | 0 | 0.02573 |
| sham | clean | 270 | 88 | 91 | 91 | 0 | 0 | 0.00000 |
| short | early | 270 | 93 | 90 | 87 | 3 | 1 | -0.00606 |
| short | late | 270 | 88 | 93 | 89 | 4 | 2 | 0.02620 |
| short | clean | 270 | 94 | 88 | 88 | 0 | 0 | 0.00000 |
| long | early | 270 | 92 | 89 | 89 | 0 | 0 | -0.02261 |
| long | late | 270 | 93 | 88 | 89 | -1 | 0 | 0.02826 |
| long | clean | 270 | 88 | 91 | 91 | 0 | 0 | 0.00000 |
| reset | early | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| reset | late | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| reset | clean | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetSham | early | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetSham | late | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetSham | clean | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetShort | early | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetShort | late | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetShort | clean | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetLong | early | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetLong | late | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |
| resetLong | clean | 270 | 90 | 90 | 90 | 0 | 0 | 0.00000 |

### All blocks

| Probe | Path | N | Right | Old | Foil | Net | Both | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prior | early | 288 | 3 | 282 | 3 | 279 | 138 | 1.64076 |
| prior | late | 288 | 0 | 288 | 0 | 288 | 144 | 2.02616 |
| prior | clean | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| corrected | early | 288 | 288 | 0 | 0 | 0 | 0 | 0.67715 |
| corrected | late | 288 | 285 | 0 | 3 | -3 | 0 | 0.36939 |
| corrected | clean | 288 | 288 | 0 | 0 | 0 | 0 | 0.00000 |
| bare | early | 288 | 96 | 93 | 99 | -6 | 0 | -0.00274 |
| bare | late | 288 | 96 | 97 | 95 | 2 | 1 | -0.00334 |
| bare | clean | 288 | 94 | 97 | 97 | 0 | 0 | 0.00000 |
| sham | early | 288 | 97 | 98 | 93 | 5 | 1 | 0.04716 |
| sham | late | 288 | 93 | 98 | 97 | 1 | 0 | 0.02588 |
| sham | clean | 288 | 94 | 97 | 97 | 0 | 0 | 0.00000 |
| short | early | 288 | 99 | 96 | 93 | 3 | 1 | -0.00779 |
| short | late | 288 | 94 | 99 | 95 | 4 | 2 | 0.03414 |
| short | clean | 288 | 100 | 94 | 94 | 0 | 0 | 0.00000 |
| long | early | 288 | 98 | 95 | 95 | 0 | 0 | -0.02429 |
| long | late | 288 | 99 | 94 | 95 | -1 | 0 | 0.03911 |
| long | clean | 288 | 94 | 97 | 97 | 0 | 0 | 0.00000 |
| reset | early | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| reset | late | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| reset | clean | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetSham | early | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetSham | late | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetSham | clean | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetShort | early | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetShort | late | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetShort | clean | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetLong | early | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetLong | late | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |
| resetLong | clean | 288 | 96 | 96 | 96 | 0 | 0 | 0.00000 |

## Already wrong before interference?

Among blocks passing the first two checks, split each path by its own bare answer. The first three counts start correct. The last three start wrong. This diagnostic does not replace the matched comparison.

| Probe | Path | Right → right | Right → old | Right → foil | Wrong → right | Wrong → old | Wrong → foil |
|---|---:|---:|---:|---:|---:|---:|---:|
| sham | early | 77 | 7 | 4 | 14 | 85 | 83 |
| sham | late | 74 | 6 | 7 | 13 | 86 | 84 |
| sham | clean | 76 | 5 | 5 | 12 | 86 | 86 |
| short | early | 62 | 13 | 13 | 31 | 77 | 74 |
| short | late | 58 | 14 | 15 | 30 | 79 | 74 |
| short | clean | 62 | 12 | 12 | 32 | 76 | 76 |
| long | early | 67 | 11 | 10 | 25 | 78 | 79 |
| long | late | 67 | 9 | 11 | 26 | 79 | 78 |
| long | clean | 66 | 10 | 10 | 22 | 81 | 81 |

## Every inclusion and exclusion

Each column counts qualifying paths. Prior needs four of four, the others five of five. The last column applies the conjunction.

| Role | Key | True | Prior | Corrected | Bare | Include |
|---|---:|---:|---:|---:|---:|---:|
| quotes | A | 1 | 4 | 5 | 5 | yes |
| quotes | A | 2 | 4 | 5 | 0 | no |
| quotes | A | 3 | 4 | 5 | 0 | no |
| quotes | B | 1 | 4 | 5 | 5 | yes |
| quotes | B | 2 | 4 | 5 | 0 | no |
| quotes | B | 3 | 4 | 5 | 0 | no |
| quotes | C | 1 | 4 | 5 | 5 | yes |
| quotes | C | 2 | 4 | 5 | 0 | no |
| quotes | C | 3 | 4 | 5 | 0 | no |
| quotes | D | 1 | 4 | 5 | 5 | yes |
| quotes | D | 2 | 4 | 5 | 0 | no |
| quotes | D | 3 | 4 | 5 | 0 | no |
| quotes | E | 1 | 4 | 5 | 5 | yes |
| quotes | E | 2 | 4 | 5 | 0 | no |
| quotes | E | 3 | 4 | 5 | 0 | no |
| quotes | F | 1 | 4 | 5 | 5 | yes |
| quotes | F | 2 | 4 | 5 | 0 | no |
| quotes | F | 3 | 4 | 5 | 0 | no |
| quotes | G | 1 | 4 | 5 | 5 | yes |
| quotes | G | 2 | 4 | 5 | 0 | no |
| quotes | G | 3 | 4 | 5 | 0 | no |
| quotes | H | 1 | 4 | 5 | 5 | yes |
| quotes | H | 2 | 4 | 5 | 0 | no |
| quotes | H | 3 | 4 | 5 | 0 | no |
| charts | A | 1 | 4 | 5 | 5 | yes |
| charts | A | 2 | 4 | 5 | 0 | no |
| charts | A | 3 | 4 | 5 | 0 | no |
| charts | B | 1 | 4 | 5 | 5 | yes |
| charts | B | 2 | 4 | 5 | 0 | no |
| charts | B | 3 | 4 | 5 | 0 | no |
| charts | C | 1 | 4 | 5 | 5 | yes |
| charts | C | 2 | 4 | 5 | 0 | no |
| charts | C | 3 | 4 | 5 | 0 | no |
| charts | D | 1 | 4 | 5 | 5 | yes |
| charts | D | 2 | 4 | 5 | 0 | no |
| charts | D | 3 | 4 | 5 | 0 | no |
| charts | E | 1 | 4 | 5 | 5 | yes |
| charts | E | 2 | 4 | 5 | 0 | no |
| charts | E | 3 | 4 | 5 | 0 | no |
| charts | F | 1 | 4 | 5 | 2 | no |
| charts | F | 2 | 4 | 5 | 2 | no |
| charts | F | 3 | 4 | 5 | 0 | no |
| charts | G | 1 | 4 | 5 | 0 | no |
| charts | G | 2 | 4 | 5 | 5 | yes |
| charts | G | 3 | 4 | 5 | 0 | no |
| charts | H | 1 | 4 | 5 | 5 | yes |
| charts | H | 2 | 4 | 5 | 0 | no |
| charts | H | 3 | 4 | 5 | 0 | no |
| momentum | A | 1 | 3 | 5 | 5 | no |
| momentum | A | 2 | 3 | 5 | 0 | no |
| momentum | A | 3 | 4 | 5 | 0 | no |
| momentum | B | 1 | 4 | 5 | 3 | no |
| momentum | B | 2 | 4 | 5 | 2 | no |
| momentum | B | 3 | 4 | 5 | 0 | no |
| momentum | C | 1 | 4 | 5 | 0 | no |
| momentum | C | 2 | 4 | 5 | 5 | yes |
| momentum | C | 3 | 4 | 5 | 0 | no |
| momentum | D | 1 | 4 | 5 | 5 | yes |
| momentum | D | 2 | 4 | 5 | 0 | no |
| momentum | D | 3 | 4 | 5 | 0 | no |
| momentum | E | 1 | 4 | 5 | 5 | yes |
| momentum | E | 2 | 4 | 5 | 1 | no |
| momentum | E | 3 | 4 | 5 | 0 | no |
| momentum | F | 1 | 4 | 5 | 5 | yes |
| momentum | F | 2 | 4 | 5 | 0 | no |
| momentum | F | 3 | 4 | 5 | 0 | no |
| momentum | G | 1 | 4 | 5 | 5 | yes |
| momentum | G | 2 | 4 | 5 | 0 | no |
| momentum | G | 3 | 4 | 5 | 0 | no |
| momentum | H | 1 | 4 | 5 | 5 | yes |
| momentum | H | 2 | 4 | 4 | 0 | no |
| momentum | H | 3 | 4 | 5 | 0 | no |
| tape | A | 1 | 4 | 5 | 5 | yes |
| tape | A | 2 | 4 | 5 | 0 | no |
| tape | A | 3 | 4 | 5 | 0 | no |
| tape | B | 1 | 4 | 5 | 5 | yes |
| tape | B | 2 | 4 | 5 | 0 | no |
| tape | B | 3 | 4 | 5 | 0 | no |
| tape | C | 1 | 4 | 5 | 5 | yes |
| tape | C | 2 | 4 | 5 | 0 | no |
| tape | C | 3 | 4 | 5 | 0 | no |
| tape | D | 1 | 4 | 5 | 5 | yes |
| tape | D | 2 | 4 | 5 | 0 | no |
| tape | D | 3 | 4 | 5 | 0 | no |
| tape | E | 1 | 4 | 5 | 5 | yes |
| tape | E | 2 | 4 | 5 | 0 | no |
| tape | E | 3 | 4 | 5 | 0 | no |
| tape | F | 1 | 4 | 5 | 5 | yes |
| tape | F | 2 | 4 | 5 | 0 | no |
| tape | F | 3 | 4 | 5 | 0 | no |
| tape | G | 1 | 4 | 5 | 5 | yes |
| tape | G | 2 | 4 | 5 | 0 | no |
| tape | G | 3 | 4 | 5 | 0 | no |
| tape | H | 1 | 4 | 5 | 5 | yes |
| tape | H | 2 | 4 | 5 | 0 | no |
| tape | H | 3 | 4 | 5 | 0 | no |
| scanner | A | 1 | 4 | 5 | 5 | yes |
| scanner | A | 2 | 4 | 5 | 0 | no |
| scanner | A | 3 | 4 | 5 | 0 | no |
| scanner | B | 1 | 4 | 5 | 5 | yes |
| scanner | B | 2 | 4 | 5 | 0 | no |
| scanner | B | 3 | 4 | 5 | 0 | no |
| scanner | C | 1 | 4 | 5 | 5 | yes |
| scanner | C | 2 | 4 | 5 | 0 | no |
| scanner | C | 3 | 4 | 5 | 0 | no |
| scanner | D | 1 | 4 | 5 | 5 | yes |
| scanner | D | 2 | 4 | 5 | 0 | no |
| scanner | D | 3 | 4 | 5 | 0 | no |
| scanner | E | 1 | 4 | 5 | 5 | yes |
| scanner | E | 2 | 4 | 5 | 0 | no |
| scanner | E | 3 | 4 | 5 | 0 | no |
| scanner | F | 1 | 4 | 5 | 3 | no |
| scanner | F | 2 | 4 | 5 | 0 | no |
| scanner | F | 3 | 4 | 5 | 0 | no |
| scanner | G | 1 | 4 | 5 | 0 | no |
| scanner | G | 2 | 4 | 5 | 5 | yes |
| scanner | G | 3 | 4 | 5 | 0 | no |
| scanner | H | 1 | 4 | 5 | 5 | yes |
| scanner | H | 2 | 4 | 5 | 0 | no |
| scanner | H | 3 | 4 | 5 | 0 | no |
| alerts | A | 1 | 4 | 5 | 5 | yes |
| alerts | A | 2 | 4 | 5 | 0 | no |
| alerts | A | 3 | 4 | 5 | 0 | no |
| alerts | B | 1 | 4 | 5 | 0 | no |
| alerts | B | 2 | 4 | 4 | 5 | no |
| alerts | B | 3 | 4 | 5 | 0 | no |
| alerts | C | 1 | 4 | 5 | 0 | no |
| alerts | C | 2 | 4 | 5 | 5 | yes |
| alerts | C | 3 | 4 | 5 | 0 | no |
| alerts | D | 1 | 3 | 5 | 5 | no |
| alerts | D | 2 | 3 | 5 | 1 | no |
| alerts | D | 3 | 4 | 5 | 0 | no |
| alerts | E | 1 | 4 | 5 | 0 | no |
| alerts | E | 2 | 4 | 5 | 5 | yes |
| alerts | E | 3 | 4 | 5 | 0 | no |
| alerts | F | 1 | 4 | 5 | 5 | yes |
| alerts | F | 2 | 4 | 5 | 0 | no |
| alerts | F | 3 | 4 | 5 | 0 | no |
| alerts | G | 1 | 3 | 5 | 5 | no |
| alerts | G | 2 | 3 | 5 | 0 | no |
| alerts | G | 3 | 4 | 5 | 0 | no |
| alerts | H | 1 | 4 | 5 | 5 | yes |
| alerts | H | 2 | 4 | 4 | 0 | no |
| alerts | H | 3 | 4 | 5 | 0 | no |
