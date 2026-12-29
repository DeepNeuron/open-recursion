# PARALLAX-038 · Representation translation discovery

[Hypothesis](../../../hypotheses/H-0038.yaml) · [Design](../../../prereg/PRE-0039.yaml) · [216 calls](calls.jsonl) · [Result](../../../results/RES-0038.yaml) · [Lean](Translation.lean)

**None of the six roles changed its proposed mapping.** Across all
12 tasks and all three evidence levels, Quotes, Momentum, Tape and
Alerts always returned KLM. Charts and Scanner always returned LKM.
Every fixed permutation scores exactly 2/12 on this balanced panel.

[037](https://github.com/DeepNeuron/open-recursion/pull/245) restored
a search advantage by supplying a translation when the sensors changed.
Here the roles must infer the translation from observations. The two
observations determine a unique answer. Only the symbolic solver used
that information reliably.

## Try one case

A one means a sensor distinguishes two inputs. A zero means it treats
them alike. Match each old sensor to a new one by comparing their bits.

| Sensor | First pair | Second pair |
| --- | ---: | ---: |
| A | 0 | 1 |
| O | 1 | 0 |
| X | 1 | 1 |
| K | 1 | 0 |
| L | 1 | 1 |
| M | 0 | 1 |

The first pair fixes A → M but leaves O and X interchangeable.
The second gives O → K and X → L. The answer in A, O, X order is
**MKL**. Neither proposed mapping solved this task. The prompt gives
the matching criterion and anonymous readings. It withholds the
target gate identities, task index, polarity and solution.

## The test

The source gates are AND, OR and XOR. The target instrument either
keeps or complements both input bits and relabels the three gates.
We crossed all six labelings with both polarities. On each task we
provided no readings, the comparison 00 versus 01, or that comparison
plus 01 versus 11. All six permutations remained available to the
decoder. Each response was a separate greedy call.

A mapping passes only if it preserves split versus equal decisions
for all three gates on all six unordered pairs of distinct inputs.
Four of those pairs were never in any prompt.

| Readings | Exact / 72 | Violated a reading | Held-out bits / 864 | Plurality / 12 | Consistent maps per task |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 12 | No readings | 576 | 2 | 6 |
| One | 12 | 48 | 576 | 2 | 2 |
| Two | 12 | 60 | 576 | 2 | 1 |

Each arm had 6/36 correct on unchanged inputs, 6/36 on inverted
inputs, and 0/36 role-labeling pairs correct on both. Only KLM and
LKM ever appeared as correct responses. Plurality uses one vote per
seat and breaks ties by first supporting seat. The 4–2 split never
changed. Each model served two roles, so the votes are correlated.

Uniform choice over all six mappings yields 12 expected successes.
Uniform choice among consistent mappings yields 12, 36 and 72 in
expectation. This latter benchmark uses a separate enumeration
procedure, with no credit assigned to the roles. H-0038 is refuted.
The result is confined to this prompt, grammar and model configuration.
There are just six distinct two-probe displays per role.

## What is identifiable?

A single binary reading puts three gates into two groups. Two must
share an answer. Our two probes give three distinct signatures and
recover the unique behavior-preserving permutation, even on the
remaining four input pairs.

There is a further limit. Complementing inputs exchanges AND and OR
up to output negation. It preserves XOR. Comparing outputs for equality
discards negation. Thus exchanging two labels and reversing polarity
can explain exactly the same readings. Each full display has two
possible physical explanations with the same correct translation.

Lean checks this ambiguity, the single-probe lower bound, two-probe
sufficiency, balance of every constant answer and all recorded
mappings using `native_decide` with Lean's compiler in the trust base.
Python binds prompts and ballots to the logs. The proof cannot attest
model execution or explain why the roles ignored the readings.

## Replay

Use Python 3.12 and Lean 4.19.0 with Std from the repository root.

```sh
python -m calibration.hermes_desk.p038.benchmark
bash calibration/hermes_desk/p038/check.sh
python -m pytest tests/test_parallax_038.py -q
python tools/verify_artifacts.py results/RES-0038.yaml --artifact-root .
```

The [original hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52096108530)
used the [frozen collector and setup](https://github.com/DeepNeuron/open-recursion/blob/92ae7ba535b1b1376a71346ce5459c40645a23d9/.github/workflows/parallax-038-inference.yml).
The retained workflow replays saved data only. The original transcript
SHA-256 is `07de1bc9f0314b6315a21d6eac3e3e3406a4695652feb35efe160e12e3e16091`.
One uninterrupted run used 24,336 input tokens, 720 output tokens
and 87.460 seconds summed across requests.

For fresh inference use the [parent setup](../README.md#repeat-local-inference),
a free loopback port 19038, a new destination file and the following
wrapper for the context and batch sizes.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p038.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p038.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
