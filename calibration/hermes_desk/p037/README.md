# PARALLAX-037 · Learned search vs. random search

[Hypothesis](../../../hypotheses/H-0037.yaml) · [Design](../../../prereg/PRE-0038.yaml) · [Result](../../../results/RES-0037.yaml) · [Lean](Search.lean)

**Using successful repairs to guide search doubled the expected number of complete repairs, from 13.95 to 28.03 out of 36.** The advantage nearly disappeared when the sensors reversed what a positive reading meant. Translating the learned preferences restored it exactly.

This is a finite replay of the six roles’ [recorded proposals](https://github.com/DeepNeuron/open-recursion/pull/243). The figures are exact expectations rounded for display. No new model calls or weight updates occurred. The design used known results from 036 and was fixed in the session before scoring. It had no public preregistration.

## What worked

Each row starts with the same 36 failed proposals. Both layouts of one industry are withheld together. The search policy gets at most three draws per opening. A repair succeeds only if its one-bit rule distinguishes all seven pairs of worlds with opposing verdicts.

| Search policy | After one draw | After two | After three |
| --- | --- | --- | --- |
| Uniform | 1.5833 | 5.5318 | 13.9524 |
| All final proposals | 2.9509 | 7.9304 | 14.7711 |
| Successful repairs | 6.3662 | 17.4541 | 28.0287 |
| Inverted signals, uniform | 1.5833 | 5.5318 | 13.9524 |
| Inverted, old preferences | 0.8235 | 3.7040 | 14.0787 |
| Inverted, translated preferences | 6.3662 | 17.4541 | 28.0287 |

The success-based policy beat uniform search in every held-out industry. All 36 openings describe the same 15 partitions of four seats. Industry labels identify permutations of the signal columns. The result establishes reuse across those layouts only.

| Held-out layout family | Successes available from the other two | Uniform / 12 | All proposals / 12 | Successful repairs / 12 | Inverted, old preferences / 12 |
| --- | --- | --- | --- | --- | --- |
| healthcare | 5 | 4.6928 | 5.1525 | 10.0608 | 4.7062 |
| trading | 4 | 4.6928 | 4.9249 | 9.7434 | 4.5846 |
| construction | 3 | 4.5668 | 4.6937 | 8.2245 | 4.7879 |

## What the search policy remembers

Consider the construction tasks. The other two industries supplied three successful proposals. All three used AND on two different columns in their first clause, then AND on a repeated column to copy one signal. The policy records the gate and whether the two inputs repeat. It discards the column numbers.

Each candidate gets one plus its number of matches on the first clause, multiplied by one plus its matches on the second. In the construction example, the policy gives a rule matching both shapes a weight of 16 and a rule matching neither a weight of 1. The control using all 24 final proposals scales each count by the fraction of successful proposals before adding one, keeping the total example weight the same.

All policies face the same teacher. After a miss, it shows the conflicting pair that eliminates the most remaining strings, breaking ties by pair order. A rule that fails any shown example becomes ineligible. Only the sampling weights differ. The exact calculation sums over every possible next draw and stops on a complete pass.

## Why polarity matters

If a sensor now returns 1 for different controllers, a rule that used AND may need OR. Under De Morgan’s laws, exchanging AND and OR while inverting both inputs complements the output. XOR on two inverted inputs keeps its output. Both worlds in any conflicting pair use the same clause, so equality of their outputs survives either change.

That gives a one-to-one correspondence between rules with identical failure sets. Translating the opening and every sampling weight preserves all teacher choices and repair probabilities. Across six layouts, all 4,374 rule comparisons passed. The translation was supplied by the experimenter. The search policy did not discover it.

## Six roles

These are expected totals for searches seeded by each role’s six openings. They do not measure six new runs of the models.

| Source of openings | Uniform / 6 | Successful repairs / 6 | Inverted, old preferences / 6 |
| --- | --- | --- | --- |
| quotes | 2.3464 | 4.6983 | 2.3746 |
| charts | 2.3464 | 4.6983 | 2.3746 |
| momentum | 2.3500 | 4.7133 | 2.3700 |
| tape | 2.3464 | 4.6983 | 2.3746 |
| scanner | 2.3464 | 4.6983 | 2.3746 |
| alerts | 2.2168 | 4.5221 | 2.2101 |

## Replay from the repository root

Use Node.js 20 or newer and Lean 4.19.0 with Std.

```sh
node calibration/hermes_desk/p037/benchmark.cjs > report.json
bash calibration/hermes_desk/p037/check.sh
python -m pytest tests/test_parallax_037.py -q
python tools/verify_artifacts.py results/RES-0037.yaml --artifact-root .
```

The inputs are the [034 opening log](https://github.com/DeepNeuron/open-recursion/blob/063179e28b586020b23fed4750cfecf9e6a4b59d/calibration/hermes_desk/p034/calls.jsonl) and [036 repair log](https://github.com/DeepNeuron/open-recursion/blob/063179e28b586020b23fed4750cfecf9e6a4b59d/calibration/hermes_desk/p036/calls.jsonl) from commit `063179e28b`. The program checks both SHA-256 digests. It also checks the earlier uniform total of 1373121437/98415000. The exact learned total is 9039750522357997/322517764800000.

The exact evaluator groups identical failure sets, retains every spelling's
weight and uses integer fractions. A separate forward pass enumerates
individual proposals and checks all 648 probabilities to within 10⁻¹².
An exclusion check changes every held-out final answer and verifies all
729 weights for both archive policies in each fold.

**Proof scope.** Lean checks the universal gate substitution and its
uniqueness with kernel reduction. For the finite replay it imports 034's
controller semantics and recomputes the failure masks, teacher, weights,
three horizons and comparison from the emitted trials. These numerical
checks use `native_decide`, which trusts Lean's compiler. JavaScript binds
the logs to those trials. The estimates concern explicit search policies
on archived openings. They do not measure a change in model ability.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run comparison awaiting independent reproduction.
```
