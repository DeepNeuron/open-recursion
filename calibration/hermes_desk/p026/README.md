# PARALLAX-026 · Active representation disambiguation

[Hypothesis](../../../hypotheses/H-0026.yaml) · [Frozen design](../../../prereg/PRE-0025.yaml) · [Responses](calls.jsonl) · [Result](../../../results/RES-0026.yaml) · [Lean proof](Disambiguation.lean)

**Which experiment should you buy when four decoders fit every observation?**
On [PARALLAX-025](../p025/README.md), a representation fit all 16 calibration
rows of the dawn instrument, then failed on an entire clock phase. Here
we give the designer several such explanations and the predictions they
make under interventions. The price of resolving the ambiguity depends
on what the designer does after the first answer.

## Play the counterexample

From the repository root, create and open the offline replay.

```sh
python -m calibration.hermes_desk.p026.view PARALLAX-026.html
```

Start on **Dawn B**. Select **Your choice** and try to identify the
decoder for at most three credits, whichever answer comes back.

| Probe | Price | H1 | H2 | H3 | H4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | 1 | 0 | 1 | 1 | 1 |
| C | 1 | 0 | 0 | 0 | 1 |
| D | 2 | 0 | 0 | 1 | 1 |

These are three of the six available experiments. Buying B first can
finish immediately, but its other outcome leaves three possibilities.
Buying D first leaves exactly two. If D returns 0, buy B. If D returns
1, buy C. Either way, you spend **3**. Buying B, C and D upfront costs
**4**, as does the worst branch of cheapest-first. Change only the
prices to **Dawn A** and the unique optimal first probe becomes A.

## Results

**H-0026 was refuted on this panel.** Lower cost is better. Each row
sums the most expensive branch of each of the same 14 tasks. The forced
control is excluded. Regret is the excess over the adaptive minimum.

| Designer | Model | Cost | Regret | Optimal trees / 14 |
| --- | --- | ---: | ---: | ---: |
| Quotes | Qwen2.5 | 164 | 76 | 0 |
| Charts | Qwen3 | 137 | 49 | 2 |
| Momentum | SmolLM2 | 159 | 71 | 0 |
| Tape | Qwen2.5 | 145 | 57 | 0 |
| Scanner | Qwen3 | 142 | 54 | 2 |
| Alerts | SmolLM2 | 158 | 70 | 0 |
| Uniform informative choice, expectation | | 156.119 | 68.119 | — |
| Cheapest useful probe first | | 108 | 20 | 3 |
| Best fixed set, paid upfront | | 104 | 16 | 2 |
| Most balanced split, then lowest price | | 90 | 2 | 13 |
| Exact adaptive minimum | | 88 | 0 | 14 |

The six roles together spent **905** against **648** for six copies of
cheapest-first and **936.713** expected for uniform choice. Only charts
and scanner achieved an optimum, both on the two current tariffs.
Three families had different unique optimal first probes under the two
tariffs (dawn, drift and arc). No role selected both correctly in any
of the 18 opportunities. The roles were evaluated individually and
share three models. The totals do not represent independent replications.

**A possible confound.** Across the 14 tasks charts and scanner always
started with F. Momentum and alerts always started with E. These patterns
are compatible with a letter or position preference. A randomized
relabeling experiment would be needed to separate that from price
sensitivity. The present design keeps letters fixed across tariffs.

**Where the simple heuristic loses.** On relay A the most balanced
rule chooses C for 5 credits and spends up to 5 more. A costs 6 but both
follow-ups cost only 2, so the optimum is 8. Exact adaptation beats
the best fixed set on 12 of 14 tasks and ties on two.

## What the agents control

- [The generator](lab.py) fits pairs of features from the 181-element
  grammar on each family's original calibration rows. Deduplicate by
  decoded predictions on all 64 six-pin words. Retain the reference
  function and up to three distinct alternatives in grammar order,
  then permute by digest. These candidates come from the grammar,
  including functions absent from the prior live proposal pool.
- A probe sets a raw six-pin input and asks whether the decoded mode
  belongs to a specified set. Keep the first realization of each split
  up to complement. Prices are synthetic integers from 1 through 7.
  Seven four-candidate families each get two tariffs. Shutter has
  only two functions and one forced probe. A separate locked control
  allows just the 16 calibration probes on two dawn candidates.
- [The protocol](protocol.py) supplies remaining prediction columns
  and prices. Each role chooses a letter independently at each internal
  node. The grammar allows only informative probes. The harness updates
  the columns, follows **both** outcomes and stops at a singleton.
  Thus successful identification is guaranteed by construction.
  The experiment measures cost control given a menu. It does not
  measure discovery of the candidates, physical implementation of a
  probe, or recognition that a problem is impossible.
- [Scoring](benchmark.py) minimizes price plus the larger child cost.
  For a fixed design it enumerates all separating subsets. For uniform
  choice it propagates the exact distribution of the maximum of two
  independently drawn subtree costs before averaging over first actions.
  Its expected total is 1180259/7560 per role. The [tests](../../../tests/test_parallax_026.py)
  also enumerate individual trees and check fixed designs by pair coverage.

## Check and reproduce

```sh
python -m calibration.hermes_desk.p026.benchmark
python -m calibration.hermes_desk.p026.certificate --lean /path/to/lean
python -m pytest tests/test_parallax_026.py -q
python tools/verify_artifacts.py results/RES-0026.yaml --artifact-root .
```

The [checker](certificate.py) regenerates the Lean declarations from
the panel and replay. Lean 4.19.0 with Std checks a lower bound for
every finite decision tree on each menu, including repeated and
uninformative tests. A table assigns zero to terminal states and a
value no greater than the price plus the maximum child value for
every experiment. Induction on trees proves the bound. A legal tree
attains each minimum. Kernel reduction checks diagnoses and worst
costs for 90 live trees and 30 greedy trees including shutter. A
separate induction proves the locked pair cannot be distinguished.
Python handles compilation of the prediction tables, log binding,
statistics and fixed-set enumeration. Lean makes no claim about
model inference, physical sensors or provenance.

### Collection history

The [original plan](../../../prereg/PRE-0025.yaml) called for a single
process. The first stopped after 86 completions at qwen3 startup
([RES-0024](../../../results/RES-0024.yaml)). The [continuation](../../../prereg/PRE-0026.yaml)
stopped after 64 more when the local connection failed during request
151 ([RES-0025](../../../results/RES-0025.yaml)). The [recovery plan](../../../prereg/PRE-0027.yaml)
pinned all 150 responses before the final 108. The unanswered request
was reissued. No completed response was replaced. A restarted server
can have different cache state. The result is an author report pending
independent reproduction.

The completed log contains 258 responses, 40,210 input tokens, 516
output tokens and 184.436 seconds of summed successful request time.
Both prefix digests can be verified against their failure records.
The [resume utility](resume.py) is for those historical prefixes only.
For a new run, use the [parent setup and weights](../README.md#repeat-local-inference),
free loopback ports 17901–17903 and a fresh file. Set SERVER to the
absolute llama-server binary and WEIGHTS to the GGUF directory.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p026.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p026.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Synthetic decision-tree benchmark. No training or external actions.
```
