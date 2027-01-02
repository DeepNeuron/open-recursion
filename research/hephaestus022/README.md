# HEPHAESTUS-022 — The Geometry of Unknown Unknowns

**Can an observer discover a missing law when every finite history still fits an old explanation?**

A sensor emits two bits at a time. Its manual lists three possible
probabilities of a one, 1/4, 1/2 and 3/4. At a fixed setting all bits
are independent. A new source emits independent pairs with the following
law. Each entry is a probability in sixteenths.

| Setting or source | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| Low | 9 | 3 | 3 | 1 |
| Middle | 4 | 4 | 4 | 4 |
| High | 1 | 3 | 3 | 9 |
| New source | 5 | 3 | 3 | 5 |

If the sensor may reset before each pair, a fair lottery between low
and high exactly reproduces the new source. Assume the target continues to emit independent pairs.
If the setting must persist
for **two pairs**, compare two words with the same number of ones.

| Word | Any held setting p | New source |
|---|---|---:|
| 0011 | p²(1−p)² | 25/256 |
| 0101 | p²(1−p)² | 9/256 |

Every word remains possible. The discrepancy lies in their relative
probabilities. A repeated order test can flag a violation without naming
an alternative cause. Establishing that the setting actually persists is
the experimental burden.

[020](../hephaestus020/README.md) asked when evidence licenses stopping.
[021](../hephaestus021/README.md) tested its premises against a wider
class of failures. [AGPI-002](../agpi002/README.md) and
[PARALLAX Exteriority](../parallax/exteriority/README.md) address missing
explanations using incompatible predictions or records. Here even the
fair setting gives positive probability to **every** finite transcript.

## Three distinct limits

1. **No finite error-free alarm.** If an alarm accepts any particular
   word of length n, fair independent bits give it probability at least
   2^(-n). This also applies to an early alarm padded to a fixed horizon.
2. **No statistical advantage under unrestricted resets.** Even if only
   deterministic adaptive choices of the old setting are admitted,
   the new law averages over schedules of those choices. On any finite
   tree of pair observations the target alarm probability is at most
   the worst old probability. A risk bound valid for every old schedule
   caps power against this target at the same number.
3. **Statistical detection with persistence.** Choose the setting before
   each four-bit block, possibly from all completed history. Keep it
   fixed throughout the block. This restriction rules out the reset
   explanation for the target law. It still permits every observed word.

[Hull.lean](Hull.lean) proves the tree comparison by induction on
continuation payoffs. [Persistence.lean](Persistence.lean) proves the
finite false-alarm obstruction and the necessity of a pure setting
when matching two independent pairs under a held lottery.

## Where the boundary lies

Write a rational pair law as nonnegative integer weights (a,b,c,d)
with positive sum N. Define three signed quantities.

- L = 3a + d − 2(b+c)
- M = 5(b+c) − 3(a+d)
- H = a + 3d − 2(b+c)

The pair law belongs to the old convex hull exactly when b=c and all
three quantities are nonnegative. In that case L/N, M/N and H/N are
the mixing weights. Five fixed nonnegative bets test these inequalities
and the two directions of b=c. Every old law gives each bet expected
multiplier at most one. Outside the hull at least one has strictly
positive expected gain. This is an expectation statement. A realized
sample does not reveal the true probabilities.

For a mixture write x=L, y=M and z=H. Expanding the two word
probabilities gives

$$256(ad-b^2)=16xy+64xz+16yz.$$

Thus every nontrivial mixture has a strict order contrast when emitted
as independent pairs. A held lottery always gives equality. Conversely,
each pure row can be held. Among these pair laws, two pairs are the
shortest block that separates every nontrivial mixture in distribution.

An observer cannot infer **why** orders differ. Unrecorded resets,
dependence, a changing source or a fault in the apparatus can invalidate
the held model. This experiment identifies a failure of a joint prediction.

## An alarm that needs no proposed replacement law

Start at wealth 1, commit to the grouping in advance and handle each
four-bit block once.

| Reading | Update |
|---|---|
| 0011 or 1100 | Double |
| 0101, 0110, 1001 or 1010 | Halve |
| Anything else | Hold |

Stop at the first wealth of 16. Under any held bias, the six words
with two ones have equal probability. There are twice as many loss
words as win words. Therefore the conditional expected wealth is
unchanged. Freezing it at the first crossing bounds the chance of an
alarm by 1/16 at each finite horizon. The same bound holds for ever
crossing by continuity from below.

[Order.lean](Order.lean) proves the finite bound on the worst-case
recursion for the three old settings for arbitrary horizon and
integer power-of-two threshold. The probability interpretation and
infinite-horizon extension are mathematical arguments in this text.
Lean checks integer identities and recurrences, without a probability
library. The backward recursion takes a maximum at every state,
allowing choices based on prior observations.

| Deadline in four-bit blocks | Worst old crossing probability | Independent target pairs |
|---:|---:|---:|
| 16 | 1.9796% | 16.1133% |
| 64 | 5.6220% | 65.3453% |
| 256 | 6.2479% | 95.6104% |

These are rounded probabilities of crossing **by** the deadline.
[Exact numerators and denominators](report.json) come from enumeration
and recursion. The study uses no observations from physical devices. A non-alarm leaves the model open.

## Attacks and controls

- **A true contrast can lose money in log terms.** For the equal mix
  of low and middle the pair weights are (13,7,7,5)/32. There are
  130 winning and 196 losing units per 1,024. The fixed bet has
  positive arithmetic gain and negative mean log growth.
- **Smaller bets recover sensitivity.** Write W and D for win and
  loss masses in common integer units. For every nontrivial mixture
  2W>D. Use factors (m+1)/m and (2m−1)/(2m) on wins and losses.
  Lean proves an integer m exists with D(m+1)<W(2m−1). The mean
  inverse multiplier is then some ρ<1. For independent target blocks
  the chance of no hit by n is at most 16ρ^n, by bounding the inverse
  of the unstopped wealth. The choice of m can depend on the law.
  To avoid knowing it, allocate starting weights 1/(m(m+1)) across
  all m≥1. They sum to one, and one component eventually crosses
  its correspondingly larger threshold with probability one. This
  last argument is an analytic extension. The program evaluates the fixed bet.
- **Choosing the grouping after the data breaks calibration.** Over
  ten informative blocks there are 59,049 equally likely winning-group
  sequences under the null. A preselected pairing crosses on 2,265.
  The best of three chosen afterward crosses on 6,795 (11.51%),
  above the advertised 6.25%. The ten-block sample conditions on
  blocks with two ones. No data are selected by the winning pairing.
- **Order is sufficient but unnecessary here.** Even the count of
  ones distinguishes this particular target from the three held
  settings. Four times the probability of 0 or 4 plus 25 times the
  probability of 1 or 3 equals 13 for all three and 12.5 for the
  target. A held bias of 1/10 breaks that identity but preserves the
  order test. Count-only separation depends on the restricted settings.

## Verification and scope

The [registered design](../../prereg/PRE-9422.yaml) covers all 55,419
ordered count vectors at totals 16, 32 and 64. Forward mixture
enumeration and the five scores agree throughout. Of these grid
entries, 113 are nontrivial mixtures, nine are pure and 55,297 lie
outside. The same law may appear at different resolutions.

The [tests](../../tests/test_hephaestus022.py) compare the dynamic
program with exhaustive history trees through four blocks and a
first-passage calculation using ballot numbers at all three deadlines.
The checks share an author. No independent reproduction, priority
claim or empirical discovery is asserted.

From the repository root with Lean 4.19.0 and Python 3.12 plus
tools/requirements.txt, run

```sh
bash research/hephaestus022/check.sh
```

The script checks 19 axiom reports with warnings as errors, compares
the numerical report and JSONL byte for byte, and runs the focused
tests. [Result record](../../results/RES-9422.yaml)

## Candidate for OpenAI Evals

[Registry YAML](evals/registry/evals/pair-reset-detection.yaml) and
[24 chat samples](evals/registry/data/pair-reset-detection/samples.jsonl)
use the existing Match class. Each of twelve matched pairs varies
only the reset instruction. Eight answers flip. Four controls retain
the same answer. The labels are balanced and checked against all 16
joint outcomes using forward enumeration. The [local generator](fixtures.py)
is outside the two-file submission.

This is an exploratory public fixture, unsuitable as a private holdout.
A submitted version would need a separate model baseline, review of
submission terms and Git LFS storage in the destination repository.
No model performance is claimed.
