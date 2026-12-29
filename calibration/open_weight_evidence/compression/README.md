# Do shorter review instructions help Qwen3?

The compact guide earned **1/24** full matches versus **1/24**
with the five complete guides. Baseline scored **1/24** and the
single routed guide scored **2/24**.
[RES-0005](../../../results/RES-0005.yaml) records the outcome of the
[preregistered prediction](../../../hypotheses/H-0009.yaml).

The digest added at most **293 tokens** per case. Across 24 trials,
guide overhead fell from 94,584 tokens to 7,032 (92.6% less).
Total prompt tokens fell by 88.1% including the shared task.

| Model | Condition | Verdict /12 | Exact citations /12 | Joint /12 | Whole pairs /6 | Input tokens | Output tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4B | Baseline | 4 | 2 | 0 | 0 | 2,422 | 430 |
| 4B | Full | 6 | 2 | 1 | 0 | 49,714 | 546 |
| 4B | Compact | 5 | 2 | 1 | 0 | 5,938 | 430 |
| 4B | Routed | 8 | 4 | 2 | 0 | 12,390 | 477 |
| 1.7B | Baseline | 5 | 2 | 1 | 0 | 2,422 | 550 |
| 1.7B | Full | 4 | 0 | 0 | 0 | 49,714 | 403 |
| 1.7B | Compact | 5 | 0 | 0 | 0 | 5,938 | 407 |
| 1.7B | Routed | 5 | 0 | 0 | 0 | 12,390 | 375 |

Each cell below counts **compact wins / losses / ties** on the joint
score against the named condition. A tie can mean two misses.

| Model | vs full | vs baseline | vs routed |
| --- | ---: | ---: | ---: |
| 4B | 1 / 1 / 10 | 1 / 0 / 11 | 1 / 2 / 9 |
| 1.7B | 0 / 0 / 12 | 0 / 1 / 11 | 0 / 0 / 12 |
| pooled | 1 / 1 / 22 | 1 / 1 / 22 | 1 / 2 / 21 |

See the [raw responses and token counts](trials.jsonl) for all 96 observations.

## Where the approaches differed

On 4B, the digest correctly left the June inventory claim unresolved
(`stock-0`). Seven missing results could still raise 33 passes to 40.
The five complete guides instead earned their point on the blinded
rating (`blind-1`), where the reviewer submitted one minute before
seeing the panel score. The other 22 matched comparisons were all
joint misses for both conditions.

Routing earned both its points on 4B arithmetic cases (`power-1` and
`stock-1`) using claim-audit. The 1.7B model gave the verdict
“contradicted” on 11 of 12 compact prompts. No condition earned full
credit on both versions of any pair. With full matches this rare, the tie
cannot establish that compression preserves quality or that routing
generalizes. Only the reduction in prompt size is clear.

## What changed?

[The first pilot](../README.md) found fewer fully supported answers with
five complete guides. This follow-up uses six new claims. Each has four
documents and a twin that changes just one document. The model receives
one version at a time, with no answer key, twin label or conversation
history. Every condition uses the same user message, verdict options,
JSON grammar and [scorer](../pilot.py).

| Condition | System instructions added to the baseline |
| --- | --- |
| Baseline | None |
| Full | Five complete SKILL.md files, in the original order |
| Compact | [One digest covering all five checks](compact.md), capped at 500 added tokens including framing |
| Routed | One complete SKILL.md selected from the claim text |

The [router](../compact.py) checks for attempt, revision, independence
and discrimination language in that order. It defaults to claim-audit.
It does not see documents, outcomes or the case identifier. The two
arithmetic pairs use the default. Each other skill gets one pair. These
keywords were written with knowledge of the tasks. This measures a fixed
routing rule on known types of claims. Automatic skill discovery remains untested.

[The registration](https://github.com/DeepNeuron/open-recursion/blob/77539320b866564fdffd3f49d1ebcffbafb5aafb/prereg/PRE-0008.yaml)
compares compact against full first. A joint match requires the correct
verdict and exactly the keyed document set in any order. Missing, extra
or duplicate citations lose joint credit. A whole pair requires two
joint matches. Proposed next observations are preserved but unscored.
The [case file](cases.json) gives the key and rationale for each pair.

Prompt counts include cached prefixes. Compare the difference from
baseline to measure guide overhead. The 500-token cap is checked by
each model's tokenizer before inference and against the recorded input
counts afterwards. It applies to the added instructions only.

## Collection history

[PRE-0007](../../../prereg/PRE-0007.yaml) stopped when the server
disconnected while processing the first full prompt after twelve 4B
baseline responses. The host reported an out-of-memory event. Its
connection to the disconnect is unconfirmed. [RES-0004](../../../results/RES-0004.yaml)
preserves the [partial ledger](interrupted.jsonl). Neither those responses
nor the failed slot enter the comparison.

[PRE-0008](../../../prereg/PRE-0008.yaml) separately registered a fresh
run of H-0009, with the same cases, models, prompts, order and scoring.
The baseline from the interrupted run was already known. The new run
uses a smaller context and batch, quantized cache and flash attention.
It permits two server restarts per model on specified connection failures
before a response. The completed run needed no restarts. The collector saves such events beside the output in
a file with an additional `.errors` suffix. It never replaces an answer.

## Reproduce the scores

From the repository root with Python 3.12, run the offline commands below.
The optional prompt check needs the original guides at the registered
revision. The last three commands require the repository test dependencies.

```sh
python calibration/open_weight_evidence/compact.py
python calibration/open_weight_evidence/compact.py --check-prompts
python tools/verify_artifacts.py results/RES-0004.yaml --artifact-root .
python tools/verify_artifacts.py results/RES-0005.yaml --artifact-root .
python -m pytest tests/test_compact_evidence.py tests/test_open_weight_evidence.py -q
```

## Run fresh inference

Use the [registered code and guides](https://github.com/DeepNeuron/open-recursion/tree/77539320b866564fdffd3f49d1ebcffbafb5aafb)
and the [same pinned llama.cpp build and GGUF files](../README.md#run-fresh-inference)
as the earlier pilot. Set SERVER to the binary and WEIGHTS to the directory
containing the two models. The runner verifies weight hashes and starts
a dedicated local server on loopback port 18084. Keep that port free.

```sh
set -e
cd calibration/open_weight_evidence
out=$(mktemp -d)
python run_compact.py --live 4B "$SERVER" "$WEIGHTS/Qwen3-4B-Q4_K_M.gguf" "$out/4B.jsonl"
python run_compact.py --live 1.7B "$SERVER" "$WEIGHTS/Qwen3-1.7B-Q8_0.gguf" "$out/1.7B.jsonl"
cat "$out/4B.jsonl" "$out/1.7B.jsonl" > "$out/run.jsonl"
python compact.py --check-prompts "$out/run.jsonl"
```

All arms use a 4,608-token context with Q8_0 key and value caches, greedy
non-thinking decoding and a 128-token generation limit. The 4B model
uses the table order. The 1.7B model reverses it. Within each arm,
the same shuffled cases are grouped by route to reuse common prefixes.
A rerun may differ with hardware, caching and floating point behavior.

## Limits

These twelve related cases give a descriptive result on two quantized
models from one family. The digest changes wording and length together.
This design cannot tell which change mattered or attribute a result to
one guide. The same contributor helped develop the guides and authored
the digest, cases and routing rules after seeing the previous pilot.
The case bank and cache settings differ from PRE-0006. Use within-run
comparisons only.
