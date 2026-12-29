# PARALLAX-025 · Representation discovery

[Hypothesis](../../../hypotheses/H-0025.yaml) · [Plan](../../../prereg/PRE-0024.yaml) · [Report](../../../results/RES-0023.yaml) · [Lean](Representation.lean) · [Proposals](calls.jsonl)

**Can a group find two features that keep their meaning when an instrument changes?**
[PARALLAX-024](../p024/README.md) supplied the changes that mattered.
Here the six roles see six raw binary pins and four labeled modes. They
have to construct their own coordinates. A fixed lookup translates the
resulting two bits back to a mode.

## Try it

From the repository root, write a new file and open it offline.

```sh
python -m calibration.hermes_desk.p025.view PARALLAX-025.html
```

1. The lab opens on **dawn** with the final shared representation.
   Momentum proposed parity of B, D and E (`PBDE`) in round one.
   Quotes proposed reading D (`RD`) in round three. Both formulas
   produce the same bit on every calibration row because B and E
   are synchronized. The learner keeps the first and ignores the second.
   It then accepts `RA` from quotes. All 16 calibration predictions pass.
2. Click **Shift clock** twice. All 16 now fail. B and E disagree on
   every tick and invert the first coordinate.
3. Click **Try recorded RD**. Changing only the first coordinate repairs
   all 48 test predictions. This uses hindsight. It earns no credit.
4. Switch between **Private search** and **Shared search**, step through
   the rounds and click a proposal to inspect its calibration check.
   Try editing the two coordinates. On **sealed**, even the entire
   six-pin word can correspond to two different modes.

## What gets discovered?

Each synthetic instrument has two three-pin banks. A mode W, X, Y or Z
corresponds to two hidden bits. A bank emits one of four triples compatible
with its bit, selected by a background clock. Each family has different
wiring or readout laws. [The generator](lab.py) lists compatible triples
in lexical order. At tick t the banks emit entries t and (t + phase) mod 4.
The agents see only the 16 labeled readings for phase zero. They receive
no phase model, bank assignment, target formula or test readings.

Each of the eight solvable families has three held-out instruments
with offsets +1, +2 and +3. Together with calibration, these cover
all 64 possible raw words exactly once within a family. This tests
transfer across background couplings within a family. A new family
gets its own calibration. The sealed control forces both W and X to
share their full sensor readings, as do Y and Z.

The grammar supplies 181 possible coordinates. R reads one pin, X and P
compute parity on two or three pins, M takes a majority and S uses its
first pin to choose the second or third. Commutative operators take
increasing pin names. A coordinate must be constant across each mode's
four readings and divide the four modes evenly. The first accepted
coordinate and the next that yields four distinct joint codes define
the representation. The first pair stays frozen even if a better
candidate arrives later. A missing pair earns no correct predictions.

| Role | Model | Specialty | Legal features |
| --- | --- | --- | ---: |
| quotes | Qwen2.5 0.5B | R | 6 |
| charts | Qwen3 0.6B | X | 15 |
| momentum | SmolLM2 360M | P | 20 |
| tape | Qwen2.5 0.5B | M | 20 |
| scanner | Qwen3 0.6B | S | 120 |
| alerts | SmolLM2 360M | X | 15 |

Each role proposes a fresh formula in each of four rounds. The first
round is common. In the next three rounds, private search sees only
that role's prior proposals and checks. Shared search sees the entire
prior board, including rejected features and their counterexamples.
Both arms pool 24 proposals in round order then table order. The
[protocol](protocol.py) schedules calls by model but never exposes
another proposal from the current round. A role cannot repeat its own
formula. Two roles may independently propose the same formula.

The models invent feature expressions within a fixed operator vocabulary.
The designer supplies the two-bit bottleneck, balance constraint, grammar,
feedback and lookup learner. Only the proposals and in-context evidence
change. The system performs no weight training.

## Results

**H-0025 was refuted on this panel.** Shared search needed to beat
both private search and matched uniform proposals strictly on complete
families, including one success combining two roles.

| Search | Fitted / 8 | Correct / 384 | Perfect instruments / 24 | Complete families / 8 |
| --- | ---: | ---: | ---: | ---: |
| Private, pooled at the end | 3 | 48 | 0 | 0 |
| Shared after each round | 3 | 48 | 0 | 0 |
| Raw pins in order | 1 | 48 | 3 | 1 |
| Full grammar in order | 8 | 144 | 4 | 1 |

Both live arms fit 0, 1, 1 and 3 families after rounds one through
four, scoring 0, 16, 16 and 48 correct test readings respectively.
Neither fitted the sealed control. Each live pair below scored
**16/16 on calibration, then 8/16, 0/16 and 8/16**. The other five
families had no complete code. Missing codes count as misses even
though the system made no prediction.

| Family | Private coordinates and contributors | Shared coordinates and contributors |
| --- | --- | --- |
| dawn | PBDE momentum, XAD alerts | PBDE momentum, RA quotes |
| relay | XAB alerts, XAE charts | XAB alerts, XAE alerts |
| current | XAE alerts, PBCE momentum | XAE alerts, PBCE momentum |

On **arc** the full grammar finds a pair that fits 16/16 and then
misses all 48. It chooses the first complementary pair in grammar
order, with no access to held-out scores. This baseline measures
selection under a fixed ordering. Many alternatives exist.

### How much comes from search and how much from selection?

The matched random control draws four formulas per role uniformly
without replacement within its own specialty, independently across roles.
It uses the same first-fit rule. The exact expectation is
**164242123733 / 173324642400 ≈ 0.948 complete families**.

The [scorer](benchmark.py) sums disjoint events for first accepted
positions i and j. Before i every formula must be invalid. Between
i and j it must be invalid or have the same partition as i. At j
it must be complementary. For success both accepted formulas must
be stable across all 64 rows, because the lookup is bijective.
Count permitted ordered draws within each role and multiply the
fractions. The [tests](../../../tests/test_parallax_025.py) also
enumerate small menus directly. One observed zero gives little
information about performance on a wider population of instruments.

**Exploratory analysis using test labels.** The [diagnostic](diagnostics.py)
checks whether *any* pair in each recorded pool would have transferred.
Only dawn had such a pair, in both arms. In shared search both RD and
RA came from quotes. In private search RD from quotes and XAD from
alerts would have worked. So one family exposes a selection failure.
In seven others, even choosing with hindsight cannot rescue the
recorded proposals. No post hoc pair contributes to the scores.

## Verify and reproduce

```sh
python -m calibration.hermes_desk.p025.benchmark
python -m calibration.hermes_desk.p025.diagnostics
python -m calibration.hermes_desk.p025.certificate --lean /path/to/lean
python tools/verify_artifacts.py results/RES-0023.yaml --artifact-root .
python -m pytest tests/test_parallax_025.py -q
```

The [checker](certificate.py) reconstructs the finite statements from
the recorded proposals and the panel. It requires Lean 4.19.0 with Std
and treats warnings as errors. The proof test skips if Lean is absent
from PATH. The explicit check fails without it.

- `transfer` proves that a calibrated bijection decodes every test
  row correctly exactly when each code remains equal to its mode's
  reference code. `collision` rules out any deterministic decoder
  given the same raw input with two labels.
- Lean evaluates both final programs on each family in all four phases,
  counts a missing pair as zero, checks eight reference solutions and
  proves the sealed contradiction for each phase. `dawn_alias` checks
  equality on calibration, disagreement at shift two and the post hoc
  replacement's complete transfer.
- Python binds the data, program selection and prompts to the recorded
  log. Lean checks the supplied finite tables and programs. It does
  not verify inference, provenance, the random baseline or a physical
  instrument outside this synthetic model.

### Fresh inference

Use the [parent setup and pinned weights](../README.md#repeat-local-inference),
free loopback ports 17801–17803 and a new output path. Set SERVER to
the absolute path of llama-server and WEIGHTS to the model directory.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p025.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p025.benchmark fresh.jsonl
```

One run of 378 Hermes Agent 0.19.0 auxiliary calls used 141,629 input
tokens, 1,303 output tokens and 338.610 seconds of summed request time.
The CPU server reported zero truncations. Six roles share three sets of
weights. There are 54 common calls and 162 additional calls per arm.
The collector checks the returned model, completion status and grammar.
Replay checks the order and binding to the generated prompts and grammar.
Fresh executions can differ across environments.

**Implementation correction.** During collection a fixed-baseline
check exposed a lookup comparing integer bits with string digits.
[This one-line fix](https://github.com/DeepNeuron/open-recursion/commit/118a5b26ef2138b1a66b6d5c1084cd7cedf3c2b5)
converts the prediction key to string digits. Collection never calls
this function. The original process ran to completion with unchanged
panel, prompts, proposal history, selection order and success criteria.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run synthetic study. Pending independent reproduction.
```
