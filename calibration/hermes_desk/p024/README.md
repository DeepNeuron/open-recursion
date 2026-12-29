# PARALLAX-024 · Experimental ontology expansion

[Hypothesis](../../../hypotheses/H-0024.yaml) · [Frozen plan](../../../prereg/PRE-0023.yaml) · [Result](../../../results/RES-0022.yaml) · [Lean proof](Expansion.lean) · [468 calls](calls.jsonl)

**What can you measure when every experiment you have leaves two theories tied?**
On three synthetic instruments from [PARALLAX-023](../p023/README.md),
even all seven settings together leave eight pairs of candidates
indistinguishable. Computing any function of the old record preserves
those ties. Here the agents get access to four internal signals and can
build one new detector that returns a single bit.

The shared library grew from three verified rules to five. A deterministic
decoder could then wire all six new instruments. **The agents using those
same rules scored 0/36** when a role had to succeed under both labelings.
The preregistered claim failed.

## Try the lab

From the repository root, create a new file and open it in a browser.
The page contains the data and works offline.

```sh
python -m calibration.hermes_desk.p024.view PARALLAX-024.html
```

1. Start on **twin**. The selector `S012` splits four pairs. It gives
   the two candidates consistent with the old reading the same answer.
   Click **Apply shared rule**. The decoder wires `S023`. Its control
   pin stays fixed while both data pins change, so all eight pairs split.
   Change the labels to **Rewired** and apply again. The wiring changes
   to `S201` and the rule remains `S011`.
2. Select **needle**, **Native** and **After round 1**. The decoder
   abstains. Select **After round 2**. On a different instrument, quotes
   and tape found `P012` and the verifier stored `P100`. Only the first
   input changes, so parity must toggle. Under **Rewired**, apply the
   rule to see `P301`. Copying the old pin numbers would fail.
3. Select **sealed0**. Every pin stays fixed. Even an arbitrary function
   of these pins fails. This is a stronger conclusion than the decoder
   lacking a rule on needle.
4. Click any recorded response to simulate it. The library selector
   controls the decoder. The agents' transfer calls always used the
   final calibration history available in their condition.

## Learning an operator across instruments

Each candidate is a four-bit readout map at R in the previous experiment.
A probe reports the parity of a subset of the four return readings.
Each deficient instrument has exactly one nonzero invisible change
`d` to the map. The 16 maps therefore form eight pairs `x, x XOR d`.
A detector resolves the ambiguity exactly when it differs on **every**
such pair. Distinguishing the two candidates consistent with the actual
simulated reading is a weaker test.

We supply four internal parity taps. Their individual values cannot be
read out. A design connects three distinct taps in order to an available
gate, either parity P, majority M or selector S (return y if x, else z).
The cost counts one output bit. We supply the four **flip bits** telling
the agent which taps toggle between partners. These bits depend on the
instrument design and blind difference, independently of the measured
truth. This is substantial prior information.

For a gate g and its three ordered flip bits Δ, the verifier checks

```text
g(v) ≠ g(v XOR Δ)   for all eight possible input triples v.
```

The representation keeps the gate and Δ, together with every contributor,
source instrument and original wiring. On the solvable buses every triple
is reachable. The [simulator](lab.py) independently evaluates the candidate
maps using the old forecasts and the new detector. It rejects disagreement
with the rule test. The six valid ordered rules are `P001`, `P010`, `P100`,
`P111`, `M111` and `S011`. The three single-flip parity patterns are
equivalent up to pin permutation.

**What adapts?** The collection of certified symbolic operators grows
from the agents' designs. In round one each role tries three instruments
without examples. In round two it sees its own certified rules from round
one on three more instruments. The pool combines the two rounds before
transfer. The [protocol](protocol.py) freezes each phase, excludes transfer
feedback and leaves model weights and the representation language fixed.
The experiment tests reuse in a supplied language. It leaves discovery of
the language itself open.

## Six-agent benchmark

Six roles share three local models. Each of six new wirings has two
presentations, native and reordered `2310`. The wirings are held out
but their flip patterns can recur. Each role also encounters three
sealed controls under both orders. The four conditions use identical
legal actions on the same task. Each offers a circuit or `NONE` for
impossibility. The 36 calibration calls and 432 evaluation calls form
one run. The models receive no detector answers.

| Live measurement | Bare | Pooled literal circuits | Private rules | Pooled rules |
| --- | ---: | ---: | ---: | ---: |
| Both labelings complete / 36 | 2 | 2 | 0 | 0 |
| Complete circuits / 72 | 6 | 15 | 12 | 13 |
| Distinct complete 16-bit truth tables | 3 | 9 | 4 | 4 |
| Candidate pairs separated / 576 | 72 | 188 | 184 | 148 |
| Actual rival pair separated / 72 | 9 | 21 | 21 | 18 |
| False NONE / 72 | 54 | 28 | 27 | 36 |
| Correct NONE on sealed / 36 | 12 | 12 | 12 | 12 |
| Both sealed labelings correct / 18 | 6 | 6 | 6 | 6 |
| Roles passing all sealed cases / 6 | 2 | 2 | 2 | 2 |

`NONE` scores zero separations. Charts and scanner passed every sealed
control in all arms. Only momentum and alerts achieved paired complete
designs, one each in bare and literal. H-0024 required pooled rules to
beat all three comparators strictly on paired transfer and at least one
role to pass all sealed controls. Only the second requirement held.

| Calibration, cumulative | Round 1 | Round 2 |
| --- | ---: | ---: |
| Accepted / proposed | 6 / 18 | 15 / 36 |
| Distinct complete truth tables | 3 | 6 |
| Newly added rules | P111, S011, M111 | P100, P010 |
| Private decoder pairs / 36 | 17 | 24 |
| Shared decoder, distinct instruments / 6 | 5 | 6 |

The decoder matches the first stored rule it can instantiate using
the available gates and flip bits. It never queries a detector. It
abstains on a miss. Repeating the same pooled library for all six
roles gives 30 then 36 pairs, with only six distinct instruments.
The decoder has no part in the primary outcome.

| Role | Weights | Private decoder pairs after rounds 1 → 2, out of 6 | Final rules |
| --- | --- | ---: | --- |
| quotes | Qwen2.5 0.5B | 1 → 3 | P111, P100 |
| charts | Qwen3 0.6B | 3 → 3 | M111 |
| momentum | SmolLM2 360M | 3 → 5 | M111, P010 |
| tape | Qwen2.5 0.5B | 4 → 5 | S011, P100 |
| scanner | Qwen3 0.6B | 3 → 3 | M111 |
| alerts | SmolLM2 360M | 3 → 5 | M111, P010 |

### What would random search achieve?

For needle, prism, split, twin, pair and crown the counts of complete
circuits among 48 ordered choices are 18, 12, 12, 4, 16 and 12.
Independent uniform draws excluding NONE have expected paired score
`6 × sum((count / 48)²) = 257/96`, about 2.68 of 36. Exhaustive search
finds all 36. Each sealed case has zero valid circuits among 72 choices.

**Exploratory control.** Replace all 36 calibration proposals with
independent uniform draws, retaining the same verifier, pooling and
decoder. [Exact counting](controls.py) propagates the number of histories
leading to each set of rules. The expected coverage is **5.83/6** and
the probability of full coverage is **83.17%**. Three of the observed
rules suffice. Removing tape's proposals drops coverage to five because
only tape contributed S011. Removing any other single role retains six.
This is a property of these recorded proposals. With frequent successful
random libraries, the run provides little evidence of superior agent
search. More proposals and new calibration tasks also accompany the
second round, so the coverage gain alone cannot identify a learning effect.

## Verify and reproduce

```sh
python -m calibration.hermes_desk.p024.benchmark
python -m calibration.hermes_desk.p024.controls
python -m calibration.hermes_desk.p024.certificate --lean /path/to/lean
python tools/verify_artifacts.py results/RES-0022.yaml --artifact-root .
python -m pytest tests/test_parallax_024.py -q
```

The [checker](certificate.py) regenerates the finite statements and
compiles Structure, Completeness and Expansion in a temporary directory
with Lean 4.19.0, Std and warnings as errors. The explicit command
requires Lean. The pytest proof test skips if Lean is absent from PATH.

- `postprocess` preserves old collisions. `criterion` proves the one-bit
  test when the old instrument has a unique nonzero invisible change.
- `transfer` and `accepted_resolves` prove that a verified rule works
  across matching wirings. Kernel computation checks the gate rules,
  old blind sets, tap changes and accepted triples on 30 labeled buses.
  Python compares all 1,584 legal labeled designs to full transcripts.
- `sealed` rules out every Boolean function of an invariant bus. Six
  concrete instances cover three controls in two orders. The proofs
  apply to the stated noiseless model. The Python translation, inference
  log and physical relevance remain outside Lean.

### Fresh inference

Use the [parent setup and pinned weights](../README.md#repeat-local-inference)
and free loopback ports 17701–17703. Set SERVER to the absolute llama-server
path and WEIGHTS to the directory with the three GGUF files. The wrapper
sets the reduced context and batch sizes used in this run.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 1024 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p024.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p024.benchmark fresh.jsonl
```

The [collector](collect.py) uses the Hermes Agent 0.19.0 auxiliary client
with llama.cpp b6062 on CPU, one model at a time, greedy constrained
decoding and seed 73. The run used 85,590 input and 1,916 output tokens,
with 130.452 seconds of summed request time and zero reported truncations.
Replay checks the order, model, prompt and grammar digest, legal response
and usage fields. Fresh inference can differ across environments.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run synthetic evaluation. Pending independent reproduction.
```
