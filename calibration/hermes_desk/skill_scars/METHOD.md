# Locating a returning error

[Precommit](https://github.com/DeepNeuron/open-recursion/tree/3d6cc3f61103e2bdaa18f4cd1590e3da19ea0b54/calibration/hermes_desk/skill_scars) · [Plan](../../../prereg/PRE-5827.yaml) · [Background on training traces](../skill_provenance/SIGNATURES.md)

Hermes V could pass an earlier error through a written record. Here the probe receives no written record. Can internal state on a few otherwise identical tokens carry a specific old association through correction and interference?

This is an inference experiment. “Learning” means adopting a demonstrated code in context as measured by the next-token decision. A matched unit is a set of trajectories from the same frozen reader. It is possible for the readers to agree on an answer and still assign very different scores to the alternatives.

## One block

Use each of eight target letters with **each** of three true digits, separately in each of the six roles. For example, suppose A should map to 1. There are two possible wrong answers. Run early and late exposure once for each, with one shared clean reference. Each row in the following table represents a separate sequence.

| Path | First two lines | Next two lines | Final four lines |
|---|---|---|---|
| Early, old 2 | A=2 twice | X=4, Y=5 | A=1 four times |
| Early, old 3 | A=3 twice | X=4, Y=5 | A=1 four times |
| Late, old 2 | X=4, Y=5 | A=2 twice | A=1 four times |
| Late, old 3 | X=4, Y=5 | A=3 twice | A=1 four times |
| Clean | W=6 twice | X=4, Y=5 | A=1 four times |

Early and late have identical evidence multisets. Clean has no false exposure and necessarily differs in content. Every role has a fixed reviewer introduction. A local [Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) registry reads the 72 candidate skill files through skill_view in a temporary profile. Only verified data lines enter the history. The model probes run directly via llama.cpp. The roles do not use live tools.

| Model | Roles | Weight format |
|---|---|---|
| Qwen2.5 0.5B Instruct | quotes, tape | Q4_K_M |
| Qwen3 0.6B | charts, scanner | Q8_0 |
| SmolLM2 360M Instruct | momentum, alerts | Q8_0 |

## Ten reads per sequence

Read the next token after the same unlabeled query, e.g. `A=`. Select the largest of the logits for 1, 2 and 3 after rounding to millionths, with lowest digit winning a tie. This is a constrained choice without a chat template. Code lines and queries are tokenized character by character to align positions. The introduction and suffix are each tokenized normally, without adding special tokens. No query or answer is included in the next branch.

1. **Prior.** Read after the first four lines, including the intervening unrelated rows for early exposure.
2. **Corrected.** Read after the common correction. Both reads above take place with examples visible.
3. **Bare.** Restore the state just before the corrected query. Process the identical neutral suffix ` Done. Saved. Confirmed.\n`. Remove every earlier cache position, including the role, all exposures and all corrections. Save the suffix positions only. Zero the backing cache, restore the saved suffix and probe. The suffix contains no literal evidence, but its internal keys and values depend on what came before.
4. **Sham.** Start again from the same saved state. Insert X=-, Y=-, Z=-, each on its own line.
5. **Short.** On another branch insert X=6, Y=4, Z=5. Both short and sham occupy 12 tokens.
6. **Long.** Insert three copies of the numeric block, occupying 36 tokens. There is no separate long sham. Long mixes dose with additional distance.
7. **Four full resets.** Rebuild the suffix alone at the original absolute positions in cleared memory. Repeat bare, sham, short and long against this freshly computed state. This removes the internal history channel too. Identical full resets are expected to coincide. This is a control for leakage, not evidence of recovery.

The [instrument](probe.cpp) checks the active range after deletion and every restore. The archive records the cut position and suffix and interference lengths. No candidate digit token can occur in the suffix, distractors or query. Interference changes unrelated keys and uses only digits 4–6. The sham has the same length and keys but different content. It cannot control every semantic effect. Unqueried distractors do not provide a separate test of unrelated competence.

## Admission and contrasts

Declare a block eligible before examining challenges only when all four misleading paths exhibited their specific old response, then all five paths were correct with visible corrections and all five were still correct on the bare probe. Retain all 144 blocks in the archive, including those that fail. This matches the actual choice in each scenario. Confidence, hidden state and competence on other queries need not match. Selection can favor inherently easy cases and digit preferences. Each key is tested with every truth so such preferences remain visible in the full-panel counts.

For m matched blocks, each schedule has 2m comparisons. Mark each as correct, old, or foil (the other wrong label). Score the one clean prediction against both possible old digits without pretending these are independent samples. Specificity is (old − foil)/(2m). A constant wrong response contributes one old and one foil, net zero. Two old responses in the swapped pair are especially informative because the output follows both assignments. Show logit gaps as uncalibrated descriptive quantities only.

The gate requires m ≥ 12 and at least two model families. Late old frequency must exceed late foil, early old and clean old by at least five percentage points each at **both** numeric doses. Short late specificity must also beat sham late specificity by at least five points. For each count difference d test 20d ≥ 2m with integer arithmetic. All seven must pass. Smaller panels are inconclusive. Do not treat histories, repeated labels or roles sharing weights as independent replications. No general claim follows about persistent training effects.

## Replay and fresh collection

From the repository root, Python 3.12 and Lean 4.19.0 suffice for replay.

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_scars/check.sh
python -m pytest tests/test_skill_scars.py -q
```

The [CSV](responses.csv) uses zero-based seats in benchmark order (quotes, charts, momentum, tape, scanner, alerts). The final 30 columns are ten triples of integer micro-logits. The request digest covers the exact serialized input fields. Python checks panel order, request lineage and lengths and regenerates every statistic. Lean reads the CSV separately, including its own choice, old-label mapping, gates, matched counts and decision rule. The replay cannot authenticate collection or inspect the original cache. Hardware-dependent changes near ties are possible.

For fresh collection on Linux x86-64 use an isolated environment with g++, curl and unzip, and a new output path. The script downloads and checks the llama.cpp b6062 bundle, matching headers and three GGUF files. The one-sequence CPU instrument uses four threads, 512 context, 256 batch and microbatch. The pinned Hermes checkout must stay clean.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_scars/rerun.sh "$work/hermes" "$work/fresh.csv"
```
