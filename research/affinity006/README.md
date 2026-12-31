# Affinity VI — The Geometry of Inherited and Acquired Intelligence

**When can similar intelligences supply one learner's missing baseline?**

Imagine two agents with the same architecture. Each verifies three out of six cases. After an experience, each still verifies three. One kept every decision. The other reversed all six. An observer who sees only the totals has no way to tell them apart.

[Affinity V](https://github.com/DeepNeuron/open-recursion/pull/465) assumed a known learning rule. Here the proposed substitute is a set of reference agents with comparable responses to controlled experiences. We ask two separate questions.

1. Can their responses be transferred to a target on the particular claim we want to make?
2. Even if transfer is exact, did we record enough to identify that claim?

The answer to the second can differ for the baseline count, the number of new decisions, and the identities of those decisions.

## Specify the missing alternative

Fix the learner, time, six evaluation cases, action meanings, horizon and initial history. On each case, C is the binary choice after a specified comparison history without experience X. F is the choice after X. Testing the two arms in a common environment separates this contrast from a change of incentives. Use aligned randomness or a deterministic system. Both branches are potential outcomes. The target reveals only the F count.

A **gain** is a switch from 0 to 1, a **loss** a switch from 1 to 0. Neither implies a judgment about quality. Net change is gains minus losses. For known F, the control count and gain count determine all four transition counts.

A choice present in C might have been learned earlier. An inherited disposition and a prior lesson can leave exactly the same current state. For example, take the Boolean OR of those two sources. Every experiment depending only on the resulting bit gives identical answers in the two worlds. New experiences can distinguish origins only if the origins leave some difference accessible to the experiment. The precise claim here is acquisition **relative to X**. Claims about birth require a baseline anchored at initialization.

## What does similarity license?

A and B are two binary calibration responses for each case, recorded before exposure or on isolated copies. For example, A measures whether a disagreement triggers verification and B whether a source change does. The responses give a four-valued code 00, 01, 10, 11. A reference panel with both branches available supplies two response tables in that order. A table assigns one binary choice to each code. The census takes both tables as inputs and does not fit them.

A deterministic table represents a claim on a class of agent-case pairs exactly when equal codes imply equal values of that claim throughout that class. Lean proves this equivalence in `transferable_iff`. To use observed references alone also requires support for the target codes. Agreement on any finite reference panel cannot enforce agreement outside the panel without an additional restriction. Matching architecture and matching a few responses do not supply it.

**Exact transport** assumes the target follows both reference tables case by case. This is stronger than equality of means. The sensitivity analysis allows an arbitrary deviation in either or both branches at one case. It leaves the calibration responses intact. This is a specified error budget, not an inferred similarity score.

## Same baseline, different changes

Take the reference rule C = A and F = B. The target reports three positives on each calibration and three after exposure. The baseline is exactly three if the rule transports. We have lost the pairing between calibration responses. Let x be the number of cases positive on both.

| x | Neither | Gains | Losses | Retained | Decisions changed |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 3 | 3 | 0 | 6 |
| 1 | 1 | 2 | 2 | 1 | 4 |
| 2 | 2 | 1 | 1 | 2 | 2 |
| 3 | 3 | 0 | 0 | 3 | 0 |

One additional measurement of x determines every transition count under exact transport. If x = 3 and one exception is allowed, the feasible (baseline, gains) pairs are (2,1), (3,0) and (4,0). The net change could be positive, zero or negative. Reporting separate intervals would also admit the impossible pair (4,1).

## The exact criterion

With n cases and calibration totals a,b, the feasible overlap x is any integer in

```math
[\max(0,a+b-n),\min(a,b)].
```

The cell counts are (n−a−b+x, b−x, a−x, x). For any integer table t, summing it against the counts gives

```math
T_t(x)=nt_{00}+a(t_{10}-t_{00})+b(t_{01}-t_{00})+xD(t),
\quad D(t)=t_{00}-t_{01}-t_{10}+t_{11}.
```

For an exactly feasible observation, a requested total is identified **if and only if** at least one of the following holds.

- The margins already fix x.
- The requested table has D = 0, so its total ignores x.
- An observed table has nonzero D, so its total determines x.

Use t = C to recover the baseline. Use t = (1−C)F cellwise to recover gains. F is itself an observed table. With C = A and F = B, the baseline ignores x but gains depend on it. If F is exclusive-or, the observed count a+b−2x already reveals x. A joint-positive count always works. An extra marginal with D = 0 cannot help in the ambiguous case.

[Lean](Siblings.lean) proves the criterion for arbitrary panel sizes and any list of exact aggregate probes, including the version conditional on an actual feasible observation. It proves that the margins and joint count describe a nonnegative integer panel and that the added joint count suffices. It does not infer case identities from totals.

## Two attacks on certainty

**One exceptional case.** For any nonempty panel compatible with the one-exception model, keep the exceptional case's exposed choice fixed and flip its unobserved control choice. If there is no prior exception, pick any case. This preserves even the entire exposed vector while changing the control total. No exact baseline survives. However, for a fixed predicted panel, the true control total is within one of the reference prediction. A positive net margin greater than one therefore certifies a positive effect. With several compatible panels, check every one. See `exceptional_twin`, `one_bound` and `direction_survives`.

**One unit of measurement error.** Separately, any binary probe has |D| ≤ 2. Adjacent feasible overlaps admit a common reading when the added count can err by one. If the other readings leave both overlaps open, a single such probe cannot guarantee recovery. A genuine instrument measuring 3x with a fixed final error of one separates adjacent values. Multiplying an already noisy count by three also triples its error. The latter operation buys nothing. These are supplemental algebraic results, separate from the census.

## Registered census

[Hypothesis](../../hypotheses/H-9475.yaml) · [Registration](../../prereg/PRE-9475.yaml) · [Report](../../results/RES-9475.yaml) · [Counts](audit.json)

All 4,096 labeled assignments of the four calibration types to six cases were crossed with all 256 pairs of binary reference maps. Each row counts distinct feasible readouts, including the two maps, once. These counts are combinatorial and are not probabilities of successful transfer.

| Target calibration | Transport | Readouts | Baseline exact | Gains exact | Both exact |
|---|---|---:|---:|---:|---:|
| Margins | Exact | 18,144 | 16,644 | 17,094 | 16,444 |
| Margins and overlap | Exact | 21,504 | 21,504 | 21,504 | 21,504 |
| Margins | One exception allowed | 37,728 | 0 | 10,274 | 0 |
| Margins and overlap | One exception allowed | 56,768 | 0 | 16,564 | 0 |

On identical exact-model readouts, allowing an exception destroyed gain identification in 13,782 of the 17,094 previously identified marginal cases and 17,632 of the 21,504 joint cases. Some remaining guarantees are trivial, for example zero exposed positives forces zero gains. All 134,144 feasible sets matched between [labeled replay](audit.py) and [count inference](transport.py). All exact criteria agreed. The replay replaces a case directly, whereas the solver corrects totals only in occupied cells. Both methods share authorship.

## How to test the premise outside the toy model

Freeze the target outcome and code before looking at held-out decisions. Evaluate both branches on forkable reference agents. Reject a deterministic table on any observed within-code conflict. Hold out whole agents and vary substrate and history separately. In particular, compare the same architecture with different histories and different architectures with matched histories. Check code coverage and record exceptions by case on both arms. An isolated target fork can test the missing branch directly when available. Without it, the target's untreated response remains an assumption even if the reference validation is perfect.

The distinction between average effects and transitions has precedents in [Wu et al.](https://arxiv.org/abs/2402.10537). Sensitivity to transporting effects across populations is discussed by [Dahabreh et al.](https://doi.org/10.1002/sim.9550). The deterministic transfer premise here goes further than typical assumptions on conditional averages. No novelty claim, human data, training or real model experiment is involved.

## Reproduce

From the repository root with Python 3.12, Lean 4.19.0 Std, Bash and cmp, run

```sh
bash research/affinity006/check.sh
python -m pytest tests/test_affinity006.py -q
cd research/affinity006
python transport.py 6 3 3 3 0011 0101
python transport.py 6 3 3 3 0011 0101 --joint 3 --exception
```

The six arguments are panel size, two calibration counts, exposed count, control map and exposed map. Output lists feasible joint totals. An inconsistent record raises an error. Lean verifies the stated mathematics. Python implements the solver and finite census. Independent reproduction remains open.
