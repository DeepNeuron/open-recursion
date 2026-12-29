# PARALLAX IV — The Option Value of Identity

**What should survive compression when the future instrument is unknown?**
In this finite experiment, one bit learned from old pairwise observations
earned 3.60 credits per case, versus 1.84 with no memory. The advantage over
equally priced balanced memory vanished when the future became unrelated
to the past. It reversed when new instruments favored combinations that
cut across the old groups.

[Minimal valence](VALENCE.md) asks which distinction matters if two loops
are equally surprising but elicit opposite choices. This is a separate
synthetic test. The retention result alone implies nothing about experience.

## What the agent could know

A context contains eight equally likely types of material sample. The old
bench has only pairwise comparisons. Each reports whether two types have
the same latent response class, with nominal independent flip probability
1/4. There are 35 possible unordered four-against-four splits. The panel
uses all of them with eight noise realizations each. The public pseudorandom
stream for the observations was fixed using the prior experiment's run ID.

The fixed [selector](freeze.py) sees only observed pairs and their noisy bits.
After 0, 7, 14 or 28 comparisons it takes the balanced split with the fewest
disagreements. Ties favor the smallest mask containing type zero. It writes a
single membership bit per record, paying one credit. The public codebook,
inference and old measurements are free. Every context is a separate decision
problem. The decoder sees the code, the bit and the new instrument specification.
It cannot consult the sample index, other cases, the old observations or an
archive. This is finite inference without model training.

1. [Registration](https://github.com/DeepNeuron/open-recursion/commit/377abeb90b17e493a403b29e21f33b5059e2bd52) fixed [PRE-6920](../../../prereg/PRE-6920.yaml), the selector, distribution and draw code.
2. [Freeze](https://github.com/DeepNeuron/open-recursion/commit/a65fc93cc5f8dffd5122e23dc33982d6ff66ab0e) added only [the 280 × 4 maps](frozen.json).
3. [First hosted job](https://github.com/DeepNeuron/open-recursion/actions/runs/52445720099/job/162239346741) regenerated and checked the bytes before drawing [one seed](draw.json) for the entire panel. The log is subject to GitHub retention.
4. Scoring, proofs and exploratory attacks followed the reveal. No reroll.

The family and persistence prior were known to the designers. The agent
received no future inputs. Its realized instrument and target triple were
generated after the writes. This tests transfer to new tasks with shared
structure, with no claim of open-ended scientific discovery.

## New instruments

Each new instrument targets three types. With probability 3/5 the target
is uniform among the eight triples inside one true class. Otherwise it is
uniform among the 48 crossing triples. A separate fair choice selects
one of two previously unavailable capabilities.

* **Selective action.** Skip for zero or act for +16 on a target and −16 elsewhere.
* **Diagnostic.** Observe an independent fair fault bit XOR target membership,
  then guess the fault for +16 if correct and −16 otherwise.

The target set is public. Its membership for the current sample must be
inferred using the retained bit. No-bit gross values are 0 and 4. If all
three targets land in one learned cell the balanced bit adds 4 and 8 gross
credits respectively. Otherwise it adds zero. All stored bits cost one.

## Registered outcomes

There were 151 actions, 129 diagnostics and 165 within-class targets. Values
are mean net credits over the indicated contexts. The fixed code is the
zero-observation rule. The uniform control averages all 35 balanced maps
on each realized task. Transposition applies the next latent structure's
frozen map at the same repeat index, wrapping around. It can retain partial
structure. Hindsight writes target membership after reveal and is infeasible.

| Policy | Exact class recovery / 280 | Action | Diagnostic | Overall |
|---|---:|---:|---:|---:|
| No memory | — | 0.00 | 4.00 | 1.84 |
| Uniform balanced | — | −0.43 | 4.14 | 1.68 |
| Fixed | 8 | −0.44 | 4.43 | 1.80 |
| 7 observations | 79 | −0.15 | 4.92 | 2.19 |
| 14 observations | 126 | 0.35 | 6.41 | 3.14 |
| 28 observations | 202 | 1.04 | 6.60 | 3.60 |
| Transposed | — | −0.23 | 4.80 | 2.09 |
| True split | 280 | 1.25 | 7.96 | 4.34 |
| Hindsight | — | 5.00 | 15.00 | 9.61 |

The two preregistered margins exceeded one, at 123/70 versus no memory
and 471/245 versus the uniform control. The strict crossing reversal held.
These results describe a single synthetic panel. The 280 contexts are
stratified by construction. The prefixes reuse the same observations.

## Independent calculations and adverse regimes

[Direct payoff enumeration](direct.py) and [cell margins](audit.py) agree
on 14,336 entries covering every unordered binary partition including
the constant code, all 56 targets and both interfaces. They share authorship
and the environment definition. No external reproduction is claimed.
[Exact fractions and all size controls](report.json) include the less
favorable comparisons. For uniform targets the best fixed one-bit shape
among those enumerated is 3+5, averaging 0 on actions and 5 on diagnostics.

Holding the maps fixed and enumerating both interfaces equally gives this
advantage over uniform balanced memory, in credits per case.

| Past comparisons | Within class | Uniform targets | Crossing |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 7 | +1.538 | 0 | −0.256 |
| 14 | +2.496 | 0 | −0.416 |
| 28 | +3.809 | 0 | −0.635 |

**Where transfer changes sign.** Every balanced code captures exactly
eight triples. If a of these are also inside the true classes, its capture
rate at within-class probability p is

$$p a/8 + (1-p)(8-a)/48.$$

Subtracting the balanced control's 1/7 gives
$(7p-1)(7a-8)/336$. For above-chance overlap this changes sign at **1/7**.
The same identity holds in the mean by linearity. This threshold compares
equal-price balanced codes. Beating no storage has a separate price hurdle.

## Exploratory checks

[Interventions](interventions.json) include a second selector using signed
pair agreement. There were 217 unique optima. The closest distinct pair
signatures differ in 12 places. Up to five flips guarantee recovery. All
73 such contexts succeeded. The best single fixed split chosen retrospectively
from all 127 nonconstant partitions earned 361/140, below 18/5 learned.
Charging six extra credits per context to index one of 35 public codebooks
requires at least four records sharing it to beat no memory at this mean
lift. The assumption of a free shared codebook matters.

## Replay

With Python 3.12, the repository test requirements and Lean 4.19.0, run
`bash research/parallax/identity_option/check.sh` from the repository root.
Replay uses the pinned draw offline. [Transfer.lean](Transfer.lean) proves
the corruption bound conditional on separation, the two channel formulas
and the mixture identity and signs. Python checks the separation, sampling
replay, finite results and controls. Lean does not verify the runner,
Python code or the validity of an inference about a physical system.
