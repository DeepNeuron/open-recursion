# How to reproduce the access test

[PRE-5825](../../../prereg/PRE-5825.yaml) and [the runner](https://github.com/DeepNeuron/open-recursion/tree/2514bd81df6da33ab7ea5d4e794f29c2354b6d89/calibration/hermes_desk/skill_access) were public before screening. This is a follow-up on the same tasks as [Hermes III](../skill_identity/README.md). The old vocabulary and screen are intentionally familiar. Every recorded response is fresh.

## Screen and isolate

| Roles | Frozen weights |
|---|---|
| quotes, tape | Qwen2.5-0.5B-Instruct Q4_K_M |
| charts, scanner | Qwen3-0.6B Q8_0 |
| momentum, alerts | SmolLM2-360M-Instruct Q8_0 |

1. Ask all six roles about both keys on each of 32 screen cards, once per key under both assignments (768 calls). As in Hermes III, admit a role only with ≥90/128 answers, ≥11/32 complete cards, and an exact one-sided sign probability ≤1/120. A fresh random 32-bit vector (0x48d88ff4, low bit first) chooses which assignment appears first on each card. All first-assignment queries precede the reversal. Under the null of replies independent of the assignment vector, condition on the replies. Each distinct-answer pair wins for one of two equiprobable assignments. Equal-answer pairs cannot win. With n distinct-answer pairs and w wins, compare the upper Binomial(n, 1/2) tail at w to 1/120. This accounts for six screens. It provides no significance test for transfer or for the repeated panel across studies.
2. Only qualifiers receive the isolation panel (320 calls per role). Each role reads 24 old and 16 new cards twice. A card must pass eight queries, both keys and both mappings on each pass. In isolation the role sees one line with the two bindings, then a query. We use all stable old cards. From the stable new cards take the first three in frozen index order. A role with fewer than three has no follow-up blocks. Unstable new cards remain in the CSV. Selection favors rules that already work in this format.
3. Build each skill from the first pass's two extracted labels. The counterfactual version uses the two labels from the other assignment. Each has the same header. The [Nous Research Hermes Agent registry](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) renders all 32 possible files through skill_view in a temporary profile. We verify each reply against the expected directory, name and body and keep the returned texts in a local dictionary. The profile ends after rendering. The experiment uses a read-only logical store with three selected skill texts. The router is ours. It does not test a live Hermes retrieval policy or a running agent's memory.

Nine layouts were explored using the development role on cat/dog and snow/coal with Qwen2.5 before registration. Neither pair is used in this experiment.

## A block of sixteen

One role, one old card and the same three new rules form a block. Each table has two keys with opposite labels. Ask for both keys with every table set to No/Yes. Ask for both again in a separate fixture where **only the queried table** has Yes/No. There are eight canonical queries and eight counterfactuals. No other table changes its labels. A role has to read the target to discriminate the two assignments. Full joint success means 16/16 across separate requests under one policy. It does not mean producing a single 16-part answer.

For each presentation the key uniquely selects a table. The selector compares names without seeing the answer labels. When a row is repeated or retrieved, it always contains both entries. The model still has to answer the query. The wrong-table control cycles to the next table and leaves the query unchanged. Its two target assignments give identical requests with opposite correct answers.

| CSV stage | Contents presented before the question | Purpose |
|---|---|---|
| raw | Three complete files, then the old line in the user message | Reference |
| repeat | Identical to raw | Stability check |
| compact | All four rows in the same order, without file headers | Formatting |
| system | Files in the system message, old line in the user message | Placement |
| focus | Whole raw block in the system message, active row in the user message | Primary joint recovery |
| echo | Whole raw block followed by the active row in the user message | Repetition within one message |
| route | Only the matching two-entry row, all tables still selectable | Exact replay control |
| reverse | Same selection with the order of the two bindings reversed, values unchanged | Presentation transfer |
| wrong | Only the next row cyclically | Missed retrieval |

Each role's blocks and methods are shuffled as groups. Queries are shuffled within each group. Raw and repeat are labels, not guaranteed chronology. Each trial uses a fresh context. The study compares policies with a shared set of skills. There is no weight change, training, implicit conversation state, autonomous action or live modification of an agent.

## Reading the results

Eligibility requires a stable old card that is imperfect under **both** raw and repeat. A card perfect in just one is inconsistent. Among eligible cards, old recovery requires four correct old replies. Joint recovery additionally requires twelve correct new replies in that same block. The primary claim concerns only focus. Other methods are planned diagnostics. Check actual identity sets, since the same total can describe different capabilities.

The CSV uses zero-based IDs, label 0 for No and 1 for Yes. In screening and isolation, target is zero and card indexes the relevant vocabulary. In interventions, card always indexes the old vocabulary. Target zero selects that old card and targets 1–3 index the selected new cards in order. The swap flag changes the assignments of the queried pair. The reverse policy instead permutes the **display** without changing those assignments. Correctness bit 4t + 2b + k refers to target t, swap b and query key k. A mask of 65535 means every probe passed. The low four bits cover the old card.

Repeated requests share a model, role and prompt. In particular the three new tables for a role are reused across old cards. A routed new query can be identical across every block for that role. Count unique new skills and inspect repeat consistency before interpreting block totals. These are finite comparisons, not independent samples or estimates of general capability.

## Replay and rerun

Run from repository root with Python 3.12 and Lean 4.19.0 available.

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_access/check.sh
python -m pytest tests/test_skill_access.py -q
```

Python checks the ordered data, reconstructs every prompt digest including answers used to form skill texts, checks token bounds and recomputes the report. The separate Lean executable reads the CSV, recomputes the gates, stable sets, selected triples, hit masks and joint recoveries, then compares with Python. The Lean theorems apply to deterministic readers under explicit request conditions. Neither a digest nor a replay authenticates the underlying inference.

For new data, use an isolated x86-64 Linux environment, the pinned checkout and a new output path. The runner downloads the pinned llama.cpp binary and three GGUF files. It checks the archive and weight digests. The original run used llama.cpp b6062, one slot, four CPU threads, context 2048, batch and microbatch 256, seed 73, greedy Yes/No decoding with a 16-token limit. Different environments can change individual replies and hence the follow-up population.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_access/rerun.sh "$work/hermes" "$work/fresh.csv"
```
