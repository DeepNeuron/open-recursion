# PARALLAX-027 · Experimental strategy learning

[Hypothesis](../../../hypotheses/H-0027.yaml) · [Plan](../../../prereg/PRE-0028.yaml) · [Transcript](calls.jsonl) · [Result](../../../results/RES-0027.yaml) · [Lean](Strategy.lean)

**Can six agents use one another's experiments to learn a rule that
works in a new industry?** On this synthetic panel, accurate and
scrambled feedback led to the same rule in **all 36 paired revisions**.
Seeing peers changed some choices compared with working privately.
The scores provide no evidence that the agents used the correct
connection between a peer's rule and its performance.

## Try the trading example

Generate the offline replay from the repository root and open it locally.

```sh
python -m calibration.hermes_desk.p027.view PARALLAX-027.html
```

1. Start on **Market replay**, tariff **B**, shared feedback, **Charts**.
   The strategy came from practice on booking and survey instruments.
   Its two weights changed from 43 to 03 and then stayed there.
2. Observe **0** on the first check. This rules out the reconciler.
   Four remaining checks tie at 21 points. A checks the recorder and
   sequencer, leaving a two-way split either way. The worst path from
   the start costs **14** credits, equal to the exact minimum.
3. Change **Labels** to **Shuffled** and observe **0** again. The first
   physical check is unchanged. Now A checks the sequencer and the
   already excluded reconciler. A negative answer leaves three
   possibilities. The worst path costs **23**. Only the labels and
   column order changed.

**Exploratory follow-up.** Holding the columns fixed and enumerating
all 5,040 assignments of letters to routes gives 2,520 policies costing
14 and 2,520 costing 23. The [diagnostic](diagnostic.py) examines this
one rule and tariff after seeing the results. It adds no benchmark credit.
The interpreter breaks ties alphabetically. This cost change cannot be
attributed to the model reading the new labels.

## What was held out?

Each fictional instrument has five stations, exactly one fault and seven
binary checks. An answer is 1 precisely when the route includes the
faulty station. The named stations make the scenarios inspectable.
The models see practice instrument IDs and costs, with no patient data,
trading records or construction measurements. These are deterministic
logic problems and have no operational validation in any industry.

| Held-out industry | Practice instruments | New instruments |
| --- | --- | --- |
| Healthcare | Ticker, survey | Ward tracking, imaging archive |
| Trading | Booking, survey | Market replay, settlement |
| Construction | Booking, ticker | Hoist telemetry, site access |

All nine route layouts are different even after any permutation of
their five stations. Each practice instrument has two price sheets.
Each new instrument has two new sheets crossed with original and
permuted route labels and station columns. The same permutation applies
under both tariffs. [The generator](lab.py) derives order and integer
prices from 1 to 9 by digest with a fixed seed. This yields eight
transfer cases per industry and 24 in total.

## How the agents learn

[PARALLAX-026](../p026/README.md) asked a model to name a probe at each
decision. Here each model proposes **one reusable rule**. The interpreter
executes it on every possible branch without any further model calls.
The supplied grammar contains 45 pairs of weights. For a useful test,
the lower the following score, the earlier the test is chosen.

```text
2 × price + X × (size of larger child − 1) + Y × reserve
```

X ranges from 0 to 8, Y from 0 to 4. For each possible answer, look up
the cheapest check that would still separate some remaining stations.
A singleton costs zero. Reserve is the larger of those two prices. A
correct final identification is guaranteed because the harness removes
uninformative actions and stops at one station. We measure spending.

- **Opening.** Assign each role one of six different X values, rotating
  assignments by held-out industry. Each role chooses Y. Reuse these
  18 responses for all conditions.
- **Two revisions.** Allow all weights. Each role sees its own earlier
  proposals and accurate practice costs. Private roles see only those.
  Shared roles also see all five peers' rules and costs. In the
  scrambled condition, rotate the five peer cost vectors by one
  position within that round and fold. Each condition develops its
  own history. No role sees a simultaneous proposal.
- **Transfer.** Freeze every rule before computing any transfer score.
  No weights are retrained. The comparison with the stratified opening
  includes a change in the available choices. Shared versus scrambled
  isolates the pairing of peer rules with feedback more closely.

## Results on the frozen panel

H-0027 was **refuted**. Lower totals are better. Each industry column
sums the maximum path price for 48 role–case pairs. The primary total
covers 144 trees per condition. Regret subtracts the exact minimum for
each case. Optimal counts include ties.

| Condition | Healthcare | Trading | Construction | Total | Regret | Optimal / 144 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 698 | 513 | 456 | 1,667 | 203 | 75 |
| Private | 720 | 546 | 464 | 1,730 | 266 | 70 |
| Shared | 720 | 546 | 456 | 1,722 | 258 | 70 |
| Scrambled | 720 | 546 | 456 | 1,722 | 258 | 70 |
| Exact minimum × six | 576 | 456 | 432 | 1,464 | 0 | 144 |

The shared condition saved eight credits against private, all in
construction. It lost 55 against opening and tied scrambled. All 36
matched shared and scrambled prompt digests differed. All 36 answers
matched. Each condition changed 15 of 18 opening proposals in round two.
No role changed its rule again in round three.

| Condition | Practice totals by round | Transfer totals by round | Original | Shuffled |
| --- | --- | --- | ---: | ---: |
| Private | 904 → 1,020 → 1,020 | 1,667 → 1,730 → 1,730 | 856 | 874 |
| Shared | 904 → 1,002 → 1,002 | 1,667 → 1,722 → 1,722 | 852 | 870 |
| Scrambled | 904 → 1,002 → 1,002 | 1,667 → 1,722 → 1,722 | 852 | 870 |

The opening split was 829 original and 838 shuffled. Each change count
below is out of 72 matched pairs. Opening checks are compared by physical
route identity. Only the harness sees the transferred inputs.

| Condition | First route changed with prices | First route changed with labels | Worst cost changed with labels |
| --- | ---: | ---: | ---: |
| Opening | 69 | 7 | 1 |
| Private | 72 | 11 | 2 |
| Shared | 72 | 14 | 2 |
| Scrambled | 72 | 14 | 2 |

### Can a team keep its best discoveries?

As a separate, prespecified measure, keep the lowest practice-cost
proposal so far per fold, with ties going to earlier rounds then seat
order. Every condition retained three opening proposals throughout.
The selected rules were alerts' 80 for healthcare and momentum's 60
and 00 for trading and construction. This result measures the
selection procedure. It provides no evidence of improvement by revision.

| One policy per case | Total over 24 cases |
| --- | ---: |
| Cheapest first | 262 |
| Best practice rule among all 45, lexical ties | 262 |
| Team selection in every round and condition | 254 |
| Most balanced split, then price | 252 |
| Exact adaptive minimum | 244 |

The full grammar had 14, 14 and 18 tied practice winners respectively.
Lexical selection chose 00 in all three folds. Practice alone often
failed to distinguish rules with different transfer performance.
The six roles use three frozen models. The configurations and repeated
prices are paired observations, with no claim of statistical independence.

## Reproduction

```sh
python -m calibration.hermes_desk.p027.benchmark
python -m calibration.hermes_desk.p027.diagnostic
python -m calibration.hermes_desk.p027.certificate --lean /path/to/lean
python -m pytest tests/test_parallax_027.py -q
python tools/verify_artifacts.py results/RES-0027.yaml --artifact-root .
```

- [Replay](protocol.py) checks call order, model, prompt and grammar
  digest, answer eligibility and usage. [Scoring](benchmark.py) computes
  the frozen rules, team selections and all paths. [Tests](../../../tests/test_parallax_027.py)
  check the compiler on all 45 rules at every branch on all 24 menus,
  isolation, score rotation, label pairing and the strict success gate.
- The [checker](certificate.py) regenerates the standalone Lean source
  and checks it against the committed copy. It uses the induction proof
  from PARALLAX-026. For each menu, a lower bound holds for every finite
  tree, and a witness attains it. The kernel checks identification and
  worst costs of 576 primary trees and sums by industry, label view and
  overall. It also proves that if two scores are preserved but their
  weak ordering reverses, they tie. Python supplies compilation, log
  provenance, feedback routing and secondary diagnostics.
- A single-file Lean run received SIGKILL under memory pressure. The
  checker now compiles the same declarations in sequence with Lean
  4.19.0 and Std, then imports the checked modules for the sums. No
  theorem or case was dropped. The proof test skips without Lean on PATH.
- One uninterrupted collection completed 126 Hermes Agent 0.19.0
  auxiliary calls, 37,942 input tokens, 378 output tokens and 127.291
  seconds of summed request time. No truncations or restarts occurred.

For fresh inference use the [parent setup and pinned weights](../README.md#repeat-local-inference),
free loopback ports 18001–18003 and a new output path. SERVER is the
absolute llama-server path. WEIGHTS holds the three GGUF files.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p027.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p027.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author report pending independent reproduction.
```
