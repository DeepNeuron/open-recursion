# Can a small model follow a changing paper trail?

[The registered primary score](../../results/RES-0003.yaml) went from
**4/24** without the guides to **1/24** with them. Relative to baseline,
the guides had 0 wins, 3 losses and 21 ties across the matched trials.

| Qwen3 | Prompt | Verdict /12 | Exact citations /12 | Both /12 | Whole pairs /6 | Input tokens | Output tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4B | Baseline | 6 | 7 | 3 | 0 | 2,625 | 447 |
| 4B | Five guides | 6 | 0 | 0 | 0 | 49,917 | 512 |
| 1.7B | Baseline | 4 | 3 | 1 | 0 | 2,625 | 472 |
| 1.7B | Five guides | 4 | 1 | 1 | 0 | 49,917 | 408 |

| Model | New full matches with guides | Lost full matches with guides | Ties |
| --- | --- | --- | ---: |
| 4B | None | gain-0, revision-1, bounds-0 | 9 |
| 1.7B | None | None | 12 |

Case suffixes `-0` and `-1` refer to the original and changed versions in
[cases.json](cases.json). A tie includes cases that both arms missed.

Verdict accuracy held at 10/24 while exact evidence selection fell from
10/24 to 1/24. The combined prompts took 99,834 input tokens versus
5,250 at baseline, including cache hits. Both configurations failed to
earn full credit on both versions of any pair. All responses ended
normally within the context and generation limits.

A closer look at the ledger shows how equal verdict totals can hide
different behavior. The 1.7B baseline called five claims supported and
seven contradicted. With the guides it called all twelve supported.
Both strategies got four right. Across the eight unresolved trials in
each arm, the baseline identified zero and the guides identified one.

## Follow-up

[Does a shorter prompt help?](compression/README.md) compares all five
guides with a compact digest, a single routed guide and a baseline on
fresh records. Its results are separate from this run.

## Why check citations separately?

For `replication-1`, both datasets include session 82. The 4B baseline
cited A, C and D correctly but called the datasets disjoint. With guides,
it correctly rejected disjointness and also cited B, which only establishes
that different authors signed the estimates. Neither response earns
the joint point. The two mistakes call for different fixes.

**Exploratory check after seeing the 4B scores.** What if we allow extra
documents whenever the verdict is correct and every required citation is
present? On 4B that changes the baseline from 3 to 5 and the guided score
from 0 to 2. Among the twelve guided answers, six only omitted required
documents, five only added extras and one did both. Applying the same
check to 1.7B changes its scores from 1 and 1 to 1 and 2. Pooled scores
under this rule are 6/24 without guides and 4/24 with them. This relaxed
rule rewards citing every document. It cannot replace the registered test.
Replay the breakdown with `python calibration/open_weight_evidence/diagnose.py`.

## What changed between trials?

Each claim comes with four short documents. In its twin, one document
changes and the correct conclusion flips. The model sees each version in
isolation. For example, 78 successes in 89 observed outcomes, with 11 still
missing, rules out 90 successes. Change 78 to 79 and it becomes possible.
A model that keeps the same answer misses the distinction.

| Trail | Hinge | Required documents |
| --- | --- | --- |
| Retry | Final count for the selected attempt | A, D |
| Gain | Assigned tasks in the denominator | B, C, D |
| Revision | Deployed content identity | A, B |
| Join | Vial code mapped to sample | B, C |
| Replication | A shared acquisition across estimates | A, C, D |
| Bounds | Whether missing outcomes can close the gap | A, C |

[PRE-0006](../../prereg/PRE-0006.yaml) fixes the [cases and answer keys](cases.json),
[packets and scorer](pilot.py), and [collector](collect.py)
[before inference](https://github.com/DeepNeuron/open-recursion/commit/6af5fed49e967a8c330819caf4f4ccc1d8b773d7).
There are four supported, four contradicted and four unresolved cases.
The primary point requires the right verdict and exactly the keyed document
set in any order. Extra citations lose the point. Both versions must earn
that point to pass a whole pair. The proposed next observation is preserved
for inspection only. Citation selection alone cannot show how a model reasoned.

The treatment prepends all five guides in this order, with their front matter
and examples intact.

1. [claim-audit](../../skills/claim-audit/SKILL.md)
2. [independent-review](../../skills/independent-review/SKILL.md)
3. [revision-audit](../../skills/revision-audit/SKILL.md)
4. [generative-evidence](../../skills/generative-evidence/SKILL.md)
5. [evidence-binding](../../skills/evidence-binding/SKILL.md)

The comparison measures the whole prompt intervention. It cannot isolate
any guide, separate guide content from length or order, or test automatic
skill discovery. Both arms use the same output grammar, claim, documents
and final instructions. No tools, search, answer options beyond the verdict
labels, or previous responses are supplied. Every document is available
up front, so there is no acquisition budget.

## Replay the published run

Run these commands from the repository root with Python 3.12. No inference dependencies are needed.

```sh
python calibration/open_weight_evidence/report.py
python calibration/open_weight_evidence/report.py --check-prompts
```

The first command scores [all responses](trials.jsonl) and rejects an
incomplete, duplicated or reordered schedule. The second also reconstructs
every prompt and checks it against its recorded SHA-256. Use the original
guide versions for that check. Install the repository test dependencies to verify the artifacts and run tests.

```sh
python tools/verify_artifacts.py results/RES-0003.yaml --artifact-root .
python -m pytest tests/test_open_weight_evidence.py -q
```

## Run fresh inference

Use the [registered revision](https://github.com/DeepNeuron/open-recursion/tree/6af5fed49e967a8c330819caf4f4ccc1d8b773d7)
for the prompts. Build [llama.cpp b6062](https://github.com/ggml-org/llama.cpp/tree/f906275537d14c8fc7c6976d944233771fd6672c)
with a native Release CPU build and OpenMP. Obtain these files separately.
The runner checks the weight digests before starting a server on loopback
port 18084. Run in an isolated environment with that port free.

- [Qwen3-4B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-4B-GGUF/blob/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf)
- [Qwen3-1.7B-Q8_0.gguf](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/blob/90862c4b9d2787eaed51d12237eafdfe7c5f6077/Qwen3-1.7B-Q8_0.gguf)

Set SERVER to the llama-server binary and WEIGHTS to the GGUF directory.
Use fresh paths. The collector refuses to overwrite a ledger.

```sh
set -e
cd calibration/open_weight_evidence
out=$(mktemp -d)
python collect.py --live 4B "$SERVER" "$WEIGHTS/Qwen3-4B-Q4_K_M.gguf" "$out/4B.jsonl"
python collect.py --live 1.7B "$SERVER" "$WEIGHTS/Qwen3-1.7B-Q8_0.gguf" "$out/1.7B.jsonl"
cat "$out/4B.jsonl" "$out/1.7B.jsonl" > "$out/run.jsonl"
python report.py --check-prompts "$out/run.jsonl"
```

Each model runs in one slot with common prefix caching. The 4B model
starts with baseline, the 1.7B model with guides. Prompt tokens count the
whole input including any prefix reuse. The ledger also records newly
evaluated prompt tokens separately. Generation is greedy, non-thinking
and limited to 128 tokens. Floating point behavior and cache reuse can
affect reruns. The quantizations differ, so model size alone cannot
explain differences. The guide contributor also designed the evaluation.
These are related synthetic pairs from one model family with one draw
per condition. Independent trials on fresh cases would be needed to
estimate generalization.
