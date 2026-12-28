# Protocol and replay

[PRE-5824](../../../prereg/PRE-5824.yaml) and the [collection code](https://github.com/DeepNeuron/open-recursion/tree/cd0f4eb3307dcbd461b741c9bb26e67137ac45f6/calibration/hermes_desk/skill_identity) were published before screening. We used the same frozen desk as [Hermes II](../skill_debt/README.md).

| Role prompts | Model |
|---|---|
| quotes, tape | Qwen2.5-0.5B-Instruct Q4_K_M |
| charts, scanner | Qwen3-0.6B Q8_0 |
| momentum, alerts | SmolLM2-360M-Instruct Q8_0 |

## Qualification

Five formats were explored on snow/coal with a development role. We tried the chosen lookup format on six development pairs including snow/coal. It showed sensitivity on Qwen2.5. This prior selection limits generalization. No development pair enters the screen, retained cards or additional rules.

Each screen card binds two names to opposite labels. A fair bit per card sets the first assignment, shared across roles. The 32 bits appear in the frozen source as 0x99f64b8a, low bit first. Each role receives both queries for all cards in shuffled order before the assignments are reversed and the queries shuffled again.

For the first assignment, let n count cards whose two answers differ. Let w count those where both answers are right. Under the sharp null that the reply vector is independent of the hidden random assignment vector, condition on the replies. Each of the n distinct-answer cards has exactly one winning assignment. Equal replies cannot win. The chance of at least w wins is the sum of binomial coefficients from w to n divided by 2ⁿ. The rule compares integers, without rounding.

The six-test Bonferroni threshold is 1/120. It requires no independence between roles. Two additional requirements can only reduce admissions under that null. We require ≥90/128 correct and ≥11/32 cards correct on both keys under both mappings. The gate tests sensitivity to this task, not broad competence. The gate probability is not a p-value for later retention.

## Qualification precedes follow-up

The 768 screening calls finish before any follow-up. Each admitted role receives exactly 876 additional calls in fresh contexts.

- **6 extractions.** Query the entries for red/blue, circle/square and north/south. Each pair becomes one extra rule. No correction of wrong entries.
- **864 old-card queries.** Test 24 new cards at nine checkpoints, four queries per card. Two clean runs establish which cards were perfect twice. Add one, two, then three rules in a fixed order. At each step interleave a neutral counterpart which maps No to Low and Yes to High. Finally remove the entire prefix and retest. Every old question includes its current mapping. The neutral text holds structure and entry pattern constant, but changes vocabulary and may change tokenization.
- **6 use checks.** Supply all three extracted skill files without a fresh lookup table. Ask for each added key and score against the intended key. This separates copying the entries from using them together.

We exercised the actual [Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) skill registry in a temporary profile. The renderer checks all 51 distinct candidate bodies, including unused Unknown variants. The prompts use the returned content verbatim. We supply skill text directly. There is no autonomous retrieval, training, persistent conversation or agent access to the evaluator.

## Reading the record

Each CSV row stores an answer code (0 No, 1 Yes), token counts and a request digest. Card, key and role IDs are zero-based. Each old card j has four hit IDs 4j through 4j+3, in the order first key, second key, then first and second key under flipped labels. The correct sequence is No, Yes, Yes, No. The [protocol](protocol.py) supplies names and regenerates all requests, including prefixes derived from the recorded extractions.

A demonstrated card passes both baselines. Retained counts include recoveries. Continuous survival requires an unbroken run of passes from the baselines through the checkpoint on the same arm. First loss counts once, even after recovery. A masked loss is a missing demonstrated card when the total hit count is at least the second baseline. This differs from the primary witness, which has a timing, neutral and removal condition but no total-score requirement.

The stage sequence changes both number and identity of the extra rules. A later loss cannot separate those causes. All inferences are fresh, and removal restores the original prompt exactly. Even complete recovery would only show that the behavior remains accessible under that prompt. No hidden state persists between calls by design.

## Reproduce

Replay the archived responses with Python 3.12 and Lean 4.19.0 from repository root.

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_identity/check.sh
python -m pytest tests/test_skill_identity.py -q
```

Python checks the request digests, ordering, usage bounds, inclusion rule and published JSON. Lean reads the CSV separately, uses factorials for the chance calculation and integer bit sets for individual correct answers and complete cards. The comparison covers all gate statistics, the extraction and use counts, every checkpoint's answer correctness and perfect sets, the demonstrated sets, continuous survivors and the primary witnesses. This checks calculations conditional on the recorded responses. It cannot authenticate inference or prove that any behavioral mechanism caused an observed loss.

For a fresh run on x86-64 Linux, use an isolated Python environment and a new output path. [rerun.sh](rerun.sh) downloads the pinned binary and weights. The [shared collector](../collect.py) checks weight digests. Collection used llama.cpp b6062, four CPU threads, context 2048, batch and microbatch 256, one slot, seed 73, greedy Yes/No grammar and a 16-token limit. Identical prompts can still give different outputs. The assignment of labels and criteria must remain fixed.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_identity/rerun.sh "$work/hermes" "$work/fresh.csv"
```
