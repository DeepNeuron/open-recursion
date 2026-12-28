# Methods and replication

[Plan](../../../prereg/PRE-5826.yaml) · [Frozen materials](https://github.com/DeepNeuron/open-recursion/tree/f0fc6419ee8c7f27d7f3d7bd58a6e4391af3b93e/calibration/hermes_desk/skill_provenance) · [Literature and identification standard](SIGNATURES.md)

## Construct four paths to the same lookup map

A topic contains two disjoint pairs of keys. One table is queried and the other is context. There are 12 topics and 48 distinct words, disjoint from the Hermes IV screen, original cards and new rule pool. The [pinned Nous Research Hermes registry](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) renders the finite library of candidate skill texts in an isolated temporary profile. The simple rendering takes the data line verbatim from each verified file.

| History ID | Evidence in arrival order | Presentation |
|---:|---|---|
| 0 | Queried table, other table | Data lines |
| 1 | Other table, queried table | Data lines |
| 2 | Queried table, other table | Whole files |
| 3 | Other table, queried table | Whole files |

The two writes affect disjoint keys. In a map their order cannot change the answer. In text the order changes position. These are short synthetic presentation histories with an identical final question for each matched probe. They do not constitute a record of the reader's past training. Reversing order while holding format fixed compares 0 with 1 and 2 with 3. Changing format at fixed order compares 0 with 2 and 1 with 3.

Each history has four queries in a square. With a first mapping of No/Yes ask about the first then the second key. Next use Yes/No and ask both again. The other table stays fixed for that topic. These logical coordinates are reconstructed after shuffling. Every query is a fresh model call. The correct response vector is 0110.

## Where is the history visible?

| Stage | Model input | What a difference can establish |
|---|---|---|
| Direct | Both tables in one of four presentations | Sensitivity while the evidence is present |
| Repeat | Identical payload to direct, interleaved | Repeat noise and stability of decoding |
| Carry | One canonical line populated by the two direct replies for this assignment | A route through which errors can persist in a written record |
| Reset | One canonical line populated by the true labels | Noise floor when the whole payload is identical across histories |

For example, if the direct replies for cedarwood and maple are both Yes, carry presents `Key: cedarwood = Yes, maple = Yes.` regardless of the earlier order or file format. No correction is made. A carry difference is counted as occurring with the same record only when both carried values agree between histories. A given key can therefore have the same direct answer yet a different input in carry because the other value changed. Accuracy always refers to the original task key, even for a corrupted carried row.

The models never receive the history ID. Recognition uses only ordered answer bits and the known square coordinates. This is supervised classification among four known candidate policies. The decoder has labeled reference examples. It never sees the held-out class, original strings, token counts, response times, hashes, model internals or correctness labels as features. Model and topic IDs determine splits only. Probe coordinates are necessary. The test cannot infer an arbitrary original prompt from an unstructured answer.

## Transfer design

| Source or target ID | GGUF architecture | Roles | Frozen weights |
|---:|---|---|---|
| 0 | qwen2 | quotes, tape | Qwen2.5-0.5B-Instruct Q4_K_M |
| 1 | qwen3 | charts, scanner | Qwen3-0.6B Q8_0 |
| 2 | llama | momentum, alerts | SmolLM2-360M-Instruct Q8_0 |

The architecture labels are those emitted by llama.cpp. All are decoder transformers. Differences in weights, model size, quantization, tokenization and chat templates co-vary. A successful transfer would demonstrate portability across these implementations. This design cannot isolate the causal effect of architecture. All six roles take all tests. A role that never changes its answer is informative for identifiability even though it would fail a competence screen.

Hold out the four topics with the same index modulo three as the target. Within a model use its other role on the eight remaining topics. Across models use both roles of one source model on those eight topics. No target model or target-fold example appears in that reference set. The paired same-model analysis is a distinct comparison. For each stage, direction and fold, form the coordinate mean of each source class and assign a query to the closest mean by squared Euclidean distance. There is no parameter search.

If n is the number of source examples per class, the implementation compares the integer quantities ∑ᵢ(nqᵢ − Σxᵢ)². A true class in a tie of size k earns 12/k units, otherwise zero. Each matrix cell contains 96 predictions (two target roles × 12 topics × four histories) with 1,152 possible units. The diagonal uses the other role only. Each target pools its two incoming off-diagonal cells for the primary comparison. Each target must exceed both 576 of 2,304 units and its own reset total. Targets are reused across sources. The 576 directed predictions per stage correspond to only 288 distinct target traces. No independence-based significance claim follows.

## Geometry of a trace

For replies (a,b,c,d) in assignment-major order, record (a XOR b, c XOR d, a XOR c, b XOR d). The first two bits detect a change of key. The last two detect reversal of bindings. The primary feature deliberately discards the polarity of answers. Secondary features use all four bits directly, their sum, or the anonymous square shape. Shape is one-hot over constant, one minority, two adjacent equal replies, and checkerboard. It is invariant to rotation, reflection and global complementation.

The motivation for using relations between answers across models is similar to the motivation for [representational similarity analysis](https://doi.org/10.3389/neuro.06.004.2008) in Kriegeskorte, Mur and Bandettini (2008). A set of shared experimental conditions provides common coordinates without a correspondence between individual units. Here we measure four behavioral differences on a square. We have no hidden activations. This sparse comparison cannot establish similarity of latent representations or the topology of a semantic space.

At a given role and topic, partition the four histories by identical edge vectors. At most one history per class can be named correctly by a deterministic classifier seeing only those vectors. A lookup table that knows the partition can attain this bound by choosing one representative per distinct vector. This descriptive ceiling uses the realized test examples, not held-out predictions. The same bound applies in expectation to random tie resolution. It is not a universal limit on future probes.

Order disagreements count 144 pairs of four-answer traces per stage, or 576 individual comparisons. Direct versus repeat has 288 pairs and 1,152 individual comparisons. Compare rates using these separate denominators. A full trace can change even when its total correct count stays fixed.

## Reproduction

From repository root with Python 3.12 and Lean 4.19.0 available, replay the archived responses without downloading weights.

```bash
python -m pip install -r tools/requirements.txt
bash calibration/hermes_desk/skill_provenance/check.sh
python -m pytest tests/test_skill_provenance.py -q
```

The CSV encodes Yes as 1 and No as 0. Python regenerates ordered prompts including the carried records, checks the request digests, token limits and panel completeness, and compares all published counts. The independent Lean implementation reads the CSV directly. It uses bit masks and integer distances to recompute edge predictions. The comparison checks every winner set, credit, primary verdict, and role-level order and repeat count. Secondary decoders and the distinction between equal and changed records are Python analyses. Replay checks calculations on supplied data. Authenticating model execution requires independent collection.

To collect afresh, use an isolated Linux x86-64 environment and a fresh output path. The script fetches pinned llama.cpp b6062 and GGUF files and verifies digests. One CPU slot, four threads, 2048 context, batch and microbatch 256, seed 73, greedy constrained Yes/No output, 16-token limit. The pinned source is in [rerun.sh](rerun.sh). Equal inputs need not always produce identical replies on different machines.

```bash
python -m pip install requests==2.34.2 ruamel.yaml==0.19.1 python-dotenv==1.2.5 portalocker==4.5.0
work=$(mktemp -d)
git clone --filter=blob:none https://github.com/NousResearch/hermes-agent.git "$work/hermes"
git -C "$work/hermes" checkout --detach 281d3248d87732f7cea77866ff619af5b6e7fbb2
bash calibration/hermes_desk/skill_provenance/rerun.sh "$work/hermes" "$work/fresh.csv"
```
