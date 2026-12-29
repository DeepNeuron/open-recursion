# PARALLAX III — The Irreversibility of Forgetting

Two samples have histories `0000` and `0010`. They require the same safe
route today. Tomorrow a new instrument reads **zero** for both samples.
The first sample needs repair 0 and the second needs repair 1. The operator
has the entire calibration manual. Which fact is missing?

The operator needs to know **which history produced this reading**.
That distinction is recoverable from a timely archive. Reprocessing a
summary that merged the histories can never recover it perfectly on both.
This is a synthetic decision experiment with a real chronological holdout.

## What was withheld

1. [Registration](https://github.com/DeepNeuron/open-recursion/commit/f64c01b5af82ecad476dde74846cd7d2e7432935)
   fixed the four encoder programs, prices, test family, draw procedure,
   verdicts and stress tests in [PRE-6919](../../../prereg/PRE-6919.yaml).
2. [Freeze](https://github.com/DeepNeuron/open-recursion/commit/a213af87cff58622e511b87143aee655890eaa72)
   added only [frozen.json](frozen.json), the full map from 16 possible
   histories to active and cold bit strings.
3. [Run 52443897313, job 162233413449](https://github.com/DeepNeuron/open-recursion/actions/runs/52443897313/job/162233413449)
   verified those bytes, sampled once on the runner and logged
   [draw.json](draw.json). Zero-based rank 10968 gives `0010110101001110`.
   No reroll. The replay checks the rank, law and memory digest offline.
   The original log is external evidence subject to GitHub retention.
4. Scoring and proofs followed the reveal. The full census checks sensitivity.
   It supplies no additional independent draws.

The old instrument interface has **no fault observation**. The new one
delivers a fresh bit correlated with the hidden fault conditional on history.
The interface family was known when choosing memory. Its realized calibration
was generated after commitment. This tests access to a new channel within a
declared family. It cannot establish discovery of an unforeseen scientific
concept. The writer had no actual measurement to cache. The evaluator knows
the population and law, but its choice is common to all cases with identical
observations. A sample ID, a row offset or cross-case learning would break
that information restriction. This is an enumerated decision rule, with no
claim of physical isolation or independent reproduction.

## The experiment

A history is four uniform bits `abcd`. A fresh binary fault X is independent
and fair. Correct routing by a earns zero, misrouting costs 16. Guessing
the correct repair earns 16, a wrong guess costs 16. After reveal one free
test returns Y = X XOR f(history). Everyone learns f. The stage payoffs below
are alternative single decisions, each paying storage once.

Every architecture has a four-bit total capacity, a four-bit access cap and
12 credits per case. Active rent is 3 per bit, dormant rent 1 per bit.
A read retrieves the three cold bits together for 5. The address is opaque.
Unused budget is saved. A read requires a strict expected gain above price.
A tied repair gives way to the safe route. These are common ceilings with
different spending, including the cost of preservation.

| Memory | Active / cold | Old net | New gross regret | Read rate | New net |
|---|---|---:|---:|---:|---:|
| Full history | abcd / none | −12 | 0 | 0% | 4 |
| Present route | a / none | −3 | 16 | 0% | −3 |
| Option-aware | a, b XOR c / none | −6 | 12 | 0% | −2 |
| Dormant | a / bcd | −6 | 0 | 100% | 5 |
| Equal-cost control | ab / none | −6 | 8 | 0% | 2 |

All four have zero old gross regret. The old oracle knows history but lacks
a fault reading. The new oracle earns 16. Both registered predictions held
on this draw. The option bit improves net by 1 over present, yet loses 4 to
the equal-cost control. **The advantage of dormant over full is priced in.**
Reading every time costs 11, already cheaper than 12. The empirical part of
that comparison is how often recovery pays relative to throwing history away.

## How to audit the claim

For a fixed retained label let p and q count histories with calibration 0
and 1. Both readings are equally likely within every history. For one reading
the best total regret is the minimum of 16(p+q), 32p and 32q, hence
32 min(p,q). Multiply by two for both readings. Read when that per-reading
loss exceeds 5(p+q). For the collision above f(0)=0 and f(2)=1. If both
faults equal their respective calibration bits, both readings are zero.
No single guess works. A decoder works on the whole support exactly when
f is constant within every retained label. To handle **every** balanced
calibration, the memory available at decision time must be injective,
since even the four coordinate projections are balanced and separate pairs.
For a known single calibration, storing a and f in advance would suffice.

[Direct enumeration](direct.py) groups all 32 worlds by accessible observation
and sums each of the four action payoffs. It compares the best common action
with paid subdivision by archive content. [Cell counting](economy.py) uses
the minority formula. They share the frozen maps and problem specification.
There were zero discrepancies on 12,870 laws × 5 encodings. Both methods were
written by the same author. [report.json](report.json) contains totals over
32 worlds, paired differences, histograms and controls.

| Registered check across balanced calibrations | Count |
|---|---:|
| Primary prediction | 11,172 / 12,870 |
| Option strictly beats present | 5,268 / 12,870 |
| Both | 5,268 / 12,870 |
| Option beats / ties / loses to ab | 3,020 / 6,830 / 3,020 |

Option and ab have identical payoff histograms. Permuting histories inside
each route takes one partition into the other and preserves the uniform
law family. With equal law weights, option averages −54/65 and present
59/1287 net. An aligned law (b XOR c) gives option +10. A contrary law (d)
gives −6. A useless signal gives everyone zero gross. An unconditional +16
action eliminates all gross gaps. For the logged draw, free recovery raises
dormant to +10. Known late or unavailable recovery lowers it to −6 since no
read is purchased. Leaking the history as an index restores gross 16 even
to the nominally compressed policy, violating the experiment.

## Exploratory attacks after reveal

**Which present optimum?** One bit is minimal for guaranteed correct routing.
A zero-bit guess also gets zero expected gross today. It loses 16 half the
time. Calling present-only memory economically optimal without a downside
constraint would be wrong. If this particular instrument arrives with
probability s, dormant earns 11s − 6 versus −3 for safe routing and 0 for
blind gambling. Its break-even probabilities are 3/11 and 6/11 respectively.
These are scenario thresholds, with a single decision and known arrival
before paying for retrieval. A mandatory harm constraint on future repairs
would require a fresh optimization.

**Which two bits?** Among fixed encoders with up to four labels preserving
route, only the sizes of the labels within each route matter under uniform
balanced laws. [geometry.py](geometry.py) exhausts all 35 ordered pairs of
integer partitions, including asymmetric allocations. For a cell of size n
the minimum absolute imbalance is n mod 2. This is simultaneously attainable
by rounding half the odd cells up and the other half down. The number
of odd cells is even because the population has 16 histories. Each odd
cell therefore contributes exactly one credit of worst-case gross value
after normalization. The registered 4+4 split inside each route guarantees
zero. A 3+5 split in each guarantees four and maximizes mean gross at 392/65
([table](geometry.txt)). At fixed two-bit rent its mean net is 2/65, still
below the one-bit mean. This exploits the discrete synthetic prior. It was
found after reveal and needs a new holdout for a prospective comparison.

## Reproduce

From the repository root with Python 3.12, the test requirements and
Lean 4.19.0 installed, run

```sh
bash research/parallax/irreversibility/check.sh
```

[Irreversibility.lean](Irreversibility.lean) proves the decoding criterion,
postprocessing obstruction, uniform guarantee, loss, read threshold, parity
bounds and price inequalities. [Draw.lean](Draw.lean) independently computes
the five logged scores from a literal calibration using kernel reduction.
Lean does not verify GitHub chronology, sampling, Python implementation,
the full census or any real instrument. No models were trained or queried.
