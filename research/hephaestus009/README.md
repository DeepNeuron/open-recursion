# HEPHAESTUS-009 · The Geometry of Partial Independence

**A change can establish that a latch moved. How often does it actually renew?** In [008](https://github.com/DeepNeuron/open-recursion/pull/444), a controller designed for all-or-nothing renewal endorsed idle with probability 66.81% when it renewed only half the time from 000 and the other commands replayed. That number describes the controller. It is a poor estimate of freshness.

[Registration](../../prereg/PRE-9409.yaml) · [Results](../../results/RES-9409.yaml) · [Estimator](renewal.py) · [Report](report.json) · [Replay](check.sh)

## What is measurable

Fix one program. At every use it independently replaces the entire latch with a fresh draw from a fixed unknown law μ with probability q. Otherwise it copies the previous word exactly. We observe the output without error or disturbance. Then

    K(x,y) = (1−q) 1{x=y} + q μ(y).

Here q is a probability of independent replacement. A replacement can draw the same value. The model gives nq expected renewals in n calls, including those invisible collisions. It does not label the individual calls, measure bits of information, or give a universal effective sample size. For example, after k calls the chance of retaining the original word *without any refresh* is (1−q)ᵏ, whereas the chance of seeing that same value is (1−q)ᵏ + [1−(1−q)ᵏ] μ(x).

### Read only one bit

Let p be the fresh chance of a one, a the probability of 0→1 given zero, and b the probability of 1→0 given one. Then a = qp, b = q(1−p), hence **q = a+b**. The dependence of the next one-probability on the previous bit is 1−b−a. The maximum mass common to both rows is min(1−a,b) + min(a,1−b) = b+a when a+b ≤ 1. This is the largest input-independent component of this binary kernel. It is observable given both transition laws. A sum above one contradicts the model at the population level.

A single trace may never visit the other state. An all-zero trace is compatible with full replay or with continuous renewal of a point mass at zero. Unknown p matters. Also, inferring whole-word refresh from a bit assumes a common renewal event across the word.

The function `passive(bits)` gives a **95% time-uniform interval** in ten-thousandths. These constructed histories both have 200 ones among 10,000 departures, followed by a final zero.

| Repeated pattern before the final zero | Observed 0→1 / 1→0 counts | Interval for q |
|---|---:|---:|
| 98 zeros, 2 ones, repeated 100 times | 100 / 100 | 38.45–63.72% |
| 49 zeros, 1 one, repeated 200 times | 200 / 200 | 97.08–100% |
| Control of 256 zeros in total | 0 / 0 | 0–100% |

The intervals use the order of observations. They do not test that the process is Markov. For each row, with c changes and s stays, integrate the ordered likelihood over a uniform candidate change probability. Dividing that integral by the likelihood at the true row probability r gives

    M = 1 / [(c+s+1) choose(c+s,c) rᶜ (1−r)ˢ].

Use the convention 0⁰ = 1. The row is selected by the previous observation before the next outcome. Each fixed alternative likelihood ratio has conditional mean multiplier one on visits, and stays unchanged otherwise. At boundary probabilities the mean can only decrease on the true support. Integrating preserves this nonnegative supermartingale with initial value one. Stopping at the first crossing of 40 up to any finite horizon bounds its crossing probability by 1/40. Take increasing horizons. A union bound over the two rows gives simultaneous coverage even under optional stopping. Invert each row separately, add endpoints and intersect with [0,1]. Monotonicity up to the mode and reflection give outward rounding. An empty intersection returns `None`.

## Change the experiment

If exact writes are available, choose a uniform random initial value C among d ≥ 2 possibilities, write it, run the program once and read Y. Repeat with new randomness. The writing capability is **additional** to 008 and its cost is unspecified. The program must have the same renewal behavior under these writes. Conditional on renewal, the output law must be independent of C.

For any fresh value y, exactly d−1 of the d challenges disagree with y. Replay never disagrees. Thus a mismatch is Bernoulli with probability q(d−1)/d **for every fresh law**, including a point mass. This remains true for a changing fresh law selected before each challenge if q stays fixed. The constant conditional mismatch probability makes the mismatch indicators independent.

**One-shot optimality.** Any rule that never signals on replay must remain silent on every supported equality. Under any write distribution, some value has mass at least 1/d. A fresh point mass there forces at least that much collision probability. Uniform writes and reporting every mismatch attain the best worst-case detection per renewal. This optimization ranges over arbitrary fresh laws with one write and one read. Restricted laws, read prices and multistep policies are different problems.

For n fixed in advance and k mismatches, the raw unbiased estimate is dk/[n(d−1)]. It may exceed one through sampling fluctuation. Invert the upper binomial tail at 1% for a **one-sided 99% lower confidence bound** L. At the true parameter, counts whose upper tail is below 1% form a final segment of total probability at most 1%. Integer bisection rounds the bound down. If even q = 1 fails the test, return `None`. Zero or rejection withholds the downstream pass. Fix the program and design before collecting these data. Repeated looks or selecting a winner on the same calibration sample are outside this guarantee.

| Writable states | Illustrative changes in 256 challenges | Estimate | 99% lower bound | Subsequent parity shots |
|---|---:|---:|---:|---:|
| 2 | 64 | 50% | 37.88% | 2,123 |
| 4 | 96 | 50% | 40.67% | 1,978 |
| 8 | 112 | 50% | 41.70% | 1,929 |

These are expected counts under half refresh, supplied as examples. No device was measured.

## Repairing the rate test

Discard calibration data. Transfer requires a fixed q across protocols, independent conditional renewal and the [007 margins](../hephaestus007/README.md) on subsequent fresh draws. They give odd parity probability 4t at triple rate t. At t ≥ 1/1000 every next shot alarms with conditional probability at least L/250 if q ≥ L, even from an arbitrary previous word. A clean initial word at the threshold attains the worst case at q = L. Withhold on any odd parity. Otherwise pass after the least n with

    (1−L/250)ⁿ ≤ 1/25.

The chance of a bad lower bound is at most 1%. Conditional on any good calibration history, the chance of an unsafe pass is at most 4%. Their sum is at most 5%. At L = 0.4170 the risk bound is 4.00115% at 1,928 and 3.99447% at 1,929. By comparison, 748 shots from even parity at q = 1/2 and t = 1/1000 pass with probability (499/500)⁷⁴⁸ ≈ 22.37%.

This repairs the false-pass guarantee for a **fixed full-panel** test. It does not optimize cost or retain 007's guaranteed pass at t = 0. A stale odd challenge value can cause a false alarm and calibration can abstain. A finite clean run still cannot establish zero faults.

## Where identification ends

Consider the eight writable inputs. Draw y from μ and toss a fair coin before seeing the input.

- Device I either returns y for every input or copies every input.
- Device II returns y on the selected half of the inputs (0–3 or 4–7) and copies the other half.

For each fixed input the two equally weighted responses are exactly the same pair. With independent seeds each round and one query per seed, conditioning on any history gives the same next-output law. Induction gives identical transcript laws under adaptive challenges. **Device I has a constant response map half the time. Device II never does.** Mixing the devices realizes every constant-map probability from zero to one half. No higher probability is possible since the sum of column minima is one half. A prerecorded random table can also reproduce a finite transcript law. Observable renewal does not prove a live physical source.

A stuck-zero latch with failed writes gives the same mismatch rate as full renewal of a zero point mass. A device returning C+1 modulo d always changes despite retaining the entire input in invertible form. If q drops to zero after calibration, a clean latch can pass forever. These are failures of assumptions, not statistical errors covered by the 5% budget.

## Exploratory extension for drift

Added after evaluating the registered example. If the rate qᵢ may depend on the past but is fixed before challenge i, we can bound the **past average** without promising future renewal. Use this separate protocol with multiplier 3/2 fixed in advance. For c = (d−1)/d and cumulative mismatch count Kₙ,

    Mₙ = (3/2)^Kₙ / ∏ᵢ (1+c qᵢ/2)

has mean-one conditional multipliers. As in the passive proof, the chance of ever reaching 100 is at most 1%. The arithmetic mean bounds the geometric mean of the denominator factors, giving a simultaneous 99% lower bound on average qᵢ of

    max(0, 2 [( (3/2)^Kₙ / 100 )^(1/n) − 1] / c).

[The implementation](drift.py) rounds down to 39.49% on the same 112/256 example. Its bound cannot fund future shots. The fixed-horizon and drift guarantees apply separately. Choosing the more favorable method after seeing data is unsupported.

## Reproduce and review

Run `bash research/hephaestus009/check.sh` with Lean 4.19.0 Std, Python 3.12 and the repository test dependencies. [Partial.lean](Partial.lean) checks integer mass identities, the heavy-write bound, uniform mass summation, the twin responses, risk addition and the shot boundary. [Tail.lean](Tail.lean) checks the exact binomial and drift brackets. The statistical reductions, extension to arbitrary real probabilities and interpretation are written proofs. [Tests](../../tests/test_hephaestus009.py) include direct sums, passive path trees and counterexamples. [Drift checks](../../tests/test_hephaestus009_drift.py) include adaptive changes in q. All checks are same-author.
