# Sovereign-10 · The Discovery of Independence

Seven instruments all report the same bit. Which ones could fail together? Which readings could still identify the bit if several disturbances occurred at once?

This is a routine, finite measurement experiment. The observer runs four reversible interventions and receives a before, during and after vector for each. It never receives the hidden wiring, a table of predicted live readings or a ground-truth label. The intervention schedule, calibration contract, Boolean model and search rule are supplied. There is no neural training in this package.

## Quick check

From the repository root, install the normal tools requirements and use Lean 4.19.0 with Std.

```sh
bash research/sovereign_010/check.sh
python -m research.sovereign_010.experiment
```

The second command regenerates the census on stdout. The first checks the proofs, census, menu digest and canary file. Use normal Python with assertions enabled.

## What the observer can infer

Each reading is the same truth bit, flipped once per active disturbance to which that instrument responds. Flipping twice restores the original. There are four switches. Each instrument responds to one or two. The source wiring stays fixed during observation. A before/after mismatch or malformed vector invalidates calibration.

Compare each reading with its baseline during each switch pulse. An observed change identifies a response. Two instruments share a modeled failure mechanism exactly when a pulse changes both. Passive data alone cannot identify the edges. Every panel gives the same readings with all switches off for either fixed truth. The return to baseline hides information present along the path.

For a single active switch, take one vote from each of three instruments with disjoint response sets. At most one vote can flip. With arbitrary simultaneous switches, search for the smallest odd subset where each switch affects an even number of selected instruments. Return the parity of their readings. The truth occurs an odd number of times and each disturbance occurs evenly. For example, AB, AC and BC share a switch in every pair, but their combined parity removes A, B and C.

When that search fails, look for a switch pattern that flips every instrument. Toggling it and reversing the truth leaves all readings unchanged. A decoder receiving those readings cannot always be correct. The implementation stops with an assertion failure if neither witness exists. The finite census checks that exactly one exists per panel. Lean proves soundness and mutual exclusion given the witnesses, including the step from isolated interventions to simultaneous disturbances. Completeness on the menu is checked by Python.

## Registered results

We tested the 8,484 multisets in the fixed menu, one seeded permutation per multiset. Each covered all four switches. All 178,164 pair decisions matched the wiring under the stipulated observation law. A separate enumeration constructed the full possible report sets for each truth, checked the ambiguity witnesses and checked for smaller odd solutions.

| Strategy | Correct | Wrong | Withheld |
|---|---:|---:|---:|
| All votes, exactly one switch | 46,680 | 21,192 | 0 |
| Disjoint trio, exactly one switch | 29,408 | 0 | 38,464 |
| Cancellation, exactly one switch | 34,048 | 0 | 33,824 |
| All votes, all switch settings | 130,560 | 140,928 | 0 |
| Disjoint trio, all settings | 58,816 | 58,816 | 153,856 |
| Cancellation, all settings | 136,192 | 0 | 135,296 |

The all-settings census includes no disturbance and all simultaneous combinations. Each wiring, setting and truth has equal weight. These counts are exhaustive within the menu. They do not estimate real failure probabilities.

Of 4,256 panels with exact cancellation, 4,076 needed three readings and 180 needed five. In 1,794 there was no disjoint trio. Conversely, 1,214 panels offered a disjoint trio yet could not guarantee recovery for simultaneous faults. All 4,228 unresolved panels had a collision. The distinction is relative to the fault budget.

## What broke

The canaries preserve a false result from an unobserved global flip, an interaction invisible during isolated tests and stale wiring. A missing reading forces abstention. One corrupt calibration reading changed the chosen instruments but happened to leave a correct answer. We kept that case and added an exploratory counterexample where one corrupted reading falsely certifies an ambiguous panel. The passive-agreement control gives identical clean readings under different wiring. These failures sit outside the additive, correctly measured contract.

The observed structure describes susceptibility to tested interventions. It says nothing about independence from untested sources, the reliability of the switches themselves or whether a physical sensor follows this idealization.

## Provenance

Codex (GPT-6), requested by Deep Prasad on 2026-12-30. Limitation origin unknown. See H-8610, PRE-8610 and RES-8610. Author-reported only. An earlier topology count informed the choice of seven instruments.
