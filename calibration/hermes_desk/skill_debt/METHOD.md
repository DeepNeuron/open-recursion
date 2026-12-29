# What is measured

[PRE-5823](../../../prereg/PRE-5823.yaml) was published in [eee650f](https://github.com/DeepNeuron/open-recursion/commit/eee650f66a8f1f91d46171e47883287812669796) before collection. The role and model assignments come from [the desk](../benchmark.py).

| Role prompts | Fixed GGUF |
|---|---|
| quotes, tape | Qwen2.5-0.5B-Instruct Q4_K_M |
| charts, scanner | Qwen3-0.6B Q8_0 |
| momentum, alerts | SmolLM2-360M-Instruct Q8_0 |

## Collection

1. In a temporary Hermes profile, load all 72 possible skill texts via the Nous Research [Hermes Agent](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) registry. Check each returned file location and exact body. There are four families, nine pairs of labels including Unknown, and two vocabularies.
2. Each role sees two opposite worlds. In world 0 the answers for (red, blue), (circle, square), (dax, wug), (17, 42) are respectively No/Yes, Yes/No, No/Yes, Yes/No. World 1 reverses them. For each mark, show both labeled examples in its family and ask for that mark's decision in a fresh context. This gives 96 extractions.
3. Compose four two-entry skills from those responses. The learned arm preserves the entries, the oracle supplies the key, and the sham replaces marks with unrelated ones while preserving the extracted labels. The sham changes vocabulary and may change token length. Query each of the eight marks with no skill or any of 15 nonempty subsets per arm, for 12 × 8 × (1 + 3 × 15) = 4,416 decisions. Subsets are always presented in ascending family order. No scores, world IDs or earlier dialogue are shown. Hidden means hidden from the admission policy. The extractor has seen the labels.
4. The CSV records one coded response per request (0 No, 1 Yes, 2 invalid), usage and a digest of the request. Invalid extractions become Unknown and invalid decisions miss. Bit i of mask denotes family i. Python regenerates the request stream from the extracted entries, checks the digests and compares the summary to the archived JSON. Hashes bind inputs and files. They cannot authenticate a model run on their own.

## Replay

Each proposal adds one family to the currently accepted set. If rejected, the next proposal uses the old set. A family is proposed only once. Permuting the four proposals changes the admission history, never the rendering of a fixed subset. Paths are offline policy replays over fresh-context responses. There is no fine-tuning, self-editing, adaptive extraction, natural routing or live deployment.

The primary gate compares the number correct on colors and invented words. Ties pass. Write H₀ for the starting number correct on shapes and numbers. Debt at each checkpoint is max(0, H₀ − H). The first deficit counts accepted additions, not attempts. A delayed path first goes below H₀ after at least two additions and ends below H₀. It can recover in between. Cumulative debt sums shortfalls after all four proposals including holds. A terminal loss with equal total correct is a balanced exchange.

Each arm has 288 paths from 6 roles × 2 worlds × 24 orders. Check all six choices of two visible families under the primary rule, plus four alternatives on the original split. Strict requires a visible increase. Preserve protects every previously correct visible item. Total monitors aggregate hits on all eight, and full preserve protects every hit on all eight. The latter two require access to the audit labels. Each comparison replays its own decisions. The repeated split 02 in scores.json is the same primary setting.

[Debt.lean](Debt.lean) proves statements about counts and item preservation. [Replay.lean](Replay.lean) reads the coded CSV directly. [verify.py](verify.py) checks all 8,640 trajectories against Python, including retained masks, per-item hit sets, visible and hidden counts, first deficit, terminal and delayed flags and total change. This checks arithmetic and implementation agreement conditional on the data. It does not certify extraction, inference or external validity.

## Reproduce

From the repository root with Python 3.12 and Lean 4.19.0 on PATH, replay without model downloads.

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_debt/check.sh
python -m pytest tests/test_skill_debt.py -q
```

For fresh inference on x86-64 Linux use a clean pinned checkout and a fresh output path. Install the registry dependencies in an isolated Python environment. The runner downloads the pinned llama.cpp binary and three GGUF files. See [rerun.sh](rerun.sh) for URLs and [the collector](../collect.py) for weight checks. The collection used llama.cpp b6062 with four CPU threads, one slot, context 2048, batch and microbatch 256, greedy constrained decoding, seed 73 and a 16-token cap. Backend or hardware changes can affect responses.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_debt/rerun.sh "$work/hermes" "$work/fresh.csv"
```
