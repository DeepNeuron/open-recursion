# How close must the table be?

**Follow-up after RES-8452.** We noticed that the 25 originally faulty fits repaired completely by the consistency proposal were exactly the 25 fits with one wrong key. To check whether this depended on the specific errors in the archive, we perturbed the exact reference table at every one-key and two-key combination. This was an exploratory attack. It does not change the registered analysis.

| Initial errors | Policy | Corrects one | Abstains | Adds an error |
|---|---|---:|---:|---:|
| One (32 cases) | Strict improvement | 32 | 0 | 0 |
| One (32 cases) | Preserve passed equations | 32 | 0 | 0 |
| Two (496 cases) | Strict improvement | 478 | 0 | 18 |
| Two (496 cases) | Preserve passed equations | 141 | 353 | 2 |

We measure one proposed edit. Correcting one of two errors leaves one. The diagnostic never sees the injected locations. The evaluator uses those locations to score the proposals. The same two laws, equation weights and lowest-key tie break from PRE-8452 apply.

Why does the single-error result hold? The exact table passes all 576 equations. Every single flip violates at least one. From any single error, flipping that same key restores perfection. A different flip makes two errors, and every two-error table violates at least one equation. Hence the unique best proposal under either policy restores the exact table.

[Radius.lean](Radius.lean) checks the reference against the universal canary and verifies the equation facts over the whole one- and two-error neighborhoods. We selected eleven witness equations by greedy coverage after observing the failures. An extra witness covers single errors. The witnesses serve as a compact proof and did not guide proposal selection. The counts of policy outcomes at distance two are checked by two Python implementations.

For a concrete failure, flip keys 0 and 1. The protected policy now chooses key 3, which was correct. The number of exact sums falls from 27 to 11. Flipping 0 and 2 gives the symmetric example. The same diagnostic can repair the final error with certainty if the one-error premise holds, yet its own score cannot tell it that the premise holds.

Run `bash research/agpi_zero_002/check_radius.sh` from repository root. [radius.csv](radius.csv) records each corrupted location and both choices. A blank choice means abstention. [Supplementary result](../../results/RES-8453.yaml).
