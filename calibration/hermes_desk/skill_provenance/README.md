# PARALLAX × Hermes V — The Geometry of Conceptual Provenance

[Hypothesis](../../../hypotheses/H-5826.yaml) · [Plan as published before collection](https://github.com/DeepNeuron/open-recursion/blob/f0fc6419ee8c7f27d7f3d7bd58a6e4391af3b93e/prereg/PRE-5826.yaml) · [Methods and replication](METHOD.md) · [Studies on training traces](SIGNATURES.md) · [Result record](../../../results/RES-5826.yaml)

**The presentation changed which answer was wrong. Its signature did not transfer reliably across models.** Reordering the same evidence changed 67 of 144 four-answer traces. In 15 of those comparisons, accuracy was identical. A decoder trained on another model's answers scored 23.96% across the six transfer directions, against 25% chance.

**H-5826 is refuted on this panel.** Each target had to beat both chance and its reset score when averaged across the other two sources. Only Qwen2.5 cleared both thresholds. Its margin was two correct predictions' worth of credit in 192. The result does not rule out decoding with richer probes.

## Can an observer tell how the information arrived?

Give a model two little tables about different things. One assigns Yes and No to cedarwood and maple. The other assigns values to oak and elm. Either table can arrive first. Each can be rendered as part of a complete Hermes skill file or reduced to its data line. Vary order and format together to obtain four ways of describing the same map. Ask the same lookup questions in each case.

A blind observer sees only which answers change when we change the key or swap its assignment. The observer knows the probe positions, has labeled examples from other topics and picks the closest of four reference averages. This tests recognition of a presentation among known alternatives. It cannot retrieve a hidden prompt verbatim or reveal a model's internal representation.

The six roles use three frozen models. All roles are included because a failure to discriminate is itself informative here. For each direction the observer learns from eight topics on one model and classifies the other four topics on the target model, rotating through three folds. The earlier exploratory analysis of Hermes IV used a different label set and shared terms across roles. It is motivation only.

## Transfer to a new model and new vocabulary

| Reference examples → test model | Qwen2.5 | Qwen3 | SmolLM2 |
|---|---:|---:|---:|
| Qwen2.5 | 47.57% | 25.00% | 16.67% |
| Qwen3 | 25.00% | 25.00% | 25.00% |
| SmolLM2 | 27.08% | 25.00% | 22.92% |
| Other two sources | 26.04% | 25.00% | 20.83% |

Each cell in the first three rows covers 96 predictions with ties sharing credit. The diagonal uses a different role on the same weights. The last row excludes that diagonal and is the preregistered direct test. The two source models classify the same 96 target traces, so their 192 predictions per column are dependent.

| Stage | Across models, edges | Sibling role, edges | Across, raw answers | Across, Yes count | Across, shape |
|---|---:|---:|---:|---:|---:|
| Direct | 23.96% | 31.83% | 26.04% | 26.04% | 23.09% |
| Repeat | 23.96% | 31.83% | 26.04% | 26.04% | 23.00% |
| Carry | 24.83% | 33.74% | 26.13% | 25.78% | 24.83% |
| Reset | 25.00% | 25.00% | 25.00% | 25.00% | 25.00% |

Across-model columns pool the six directed transfers equally. Per-target reset scores in the same order are 25.00%, 25.00%, 25.00%. The other features are secondary.

## What changed when order changed?

Each row below covers a single role in the direct condition. A constant trace gives the same answer to all four probes. The ceiling counts distinct edge vectors within each topic, summed across topics. It gives an oracle access to all the test labels and measures how much the observed collisions alone rule out.

| Role | Task accuracy | Constant | Oracle ceiling | Order flips | Changed traces | Changed at equal accuracy | Format changes¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| quotes | 71.35% | 5 | 75.00% | 37 | 20 | 3 | 19 |
| tape | 72.92% | 8 | 79.17% | 34 | 21 | 5 | 17 |
| charts | 50.00% | 48 | 25.00% | 0 | 0 | 0 | 0 |
| scanner | 50.00% | 48 | 25.00% | 0 | 0 | 0 | 0 |
| momentum | 53.65% | 28 | 62.50% | 27 | 15 | 3 | 16 |
| alerts | 52.08% | 35 | 52.08% | 22 | 11 | 4 | 13 |
| All | 58.33% | 172 | 53.12% | 120 | 67 | 15 | 65 |

¹ Format changes count traces at fixed order. Each role supplies 192 task answers, 48 traces, 96 comparisons of individual answers by order and 24 comparisons of traces per factor.

| Comparison | Answers changed | Traces changed | Changed with equal accuracy |
|---|---:|---:|---:|
| Direct order | 120 | 67 | 15 |
| Repeat order | 121 | 68 | 15 |
| Carry order | 110 | 62 | 24 |
| Reset order | 0 | 0 | 0 |
| Direct vs identical repeat | 1 | 1 | 0 |

Each order row compares 576 answers in 144 pairs of traces. The repeat control compares 1,152 answers in 288 pairs.

**A concrete example.** For the quotes role on salmon and trout, the correct sequence is 0110 (No, Yes, Yes, No). With data lines and the queried table first, the replies were 0111. With the queried table second they were 1110. Both scored 3/4. The error moved from trout under the reversed assignment to salmon under the original assignment. The same two sequences reappeared when the earlier replies were written into a fresh record.

**Why the transfer failed.** Qwen3 answered Yes on all 1,536 calls across its two roles under this constrained setup. Its direct edge ceiling was exactly 25%. As a source, it supplied four indistinguishable reference averages. SmolLM2 also missed the threshold. Even learning from one Qwen2.5 role to the other reached only 47.57% and transferring Qwen2.5 references to SmolLM2 scored 16.67%. The pooled direct score includes 201 ties in 576 predictions. These are descriptive outcomes, with no claim of a population effect below chance.

**Where a difference survived.** Of 288 order comparisons between two-entry records, 100 had different contents. All 110 carry answer changes came from those 200 individual comparisons. The other 376 comparisons had identical records and zero changes. Replacing the record with the true row removed every observed order difference. This localizes an observable route for persistence. It does not show that weights changed, or that removing an external record erases a learned skill.

**Integrity.** All 4,608 calls completed in 16 minutes 22 seconds, using 293,312 prompt and completion tokens. There were 1,628 unique request digests, 1,602 repeated. One digest had conflicting replies, retained in full. On the quotes role, violin and cello, history 0, reversed assignment, cello, direct was No and repeat was Yes. The primary pooled scores were unchanged. Direct task accuracy was 672/1,152, repeat 671/1,152, carry 658/1,152 and reset 744/1,152. Reset also simplifies the input, so its accuracy gain cannot isolate a cause.

## What the geometry proves

[Geometry.lean](Geometry.lean) proves that the four edge changes recover a binary answer square up to simultaneous inversion. Perfect performance and its exact opposite give the same edges. The parity between opposite corners agrees along both routes by construction. A loop of these differences cannot demonstrate nontrivial holonomy. The file also proves a collision bound on decoding and the loss of distinguishability through an identical record and fixed reader.

[Replay.lean](Replay.lean) reads the [archived observations](responses.csv) separately from Python. It recomputes all 3,456 edge decisions including ties, 30 role-level path and noise comparisons, and the primary verdict. The [full scores](scores.json) include the secondary features, request checks and role breakdowns. Run `bash calibration/hermes_desk/skill_provenance/check.sh` at repository root with Lean 4.19.0.

## Scope

These are finite-panel comparisons on tiny synthetic lookups. The three architecture tags correspond to Qwen2.5, Qwen3 and SmolLM2. Model size, training, quantization and tokenizer vary together. All three are decoder transformers. Nothing here compares a quantum processor with a classical one. The probes measure structure in answers. Multiple internal processes can produce identical answers.

The responding model sees the presentation at the direct stage. In carry it sees only its written answers. In reset the correct record is identical for all histories. None of these manipulations changes pretraining. A persistent training effect needs a separate study with known histories and common later challenges. [The evidence review](SIGNATURES.md) gives a test for the selective return of an old error.

GPT-6 (Codex) conducted this study at Deep Prasad's request. The Lean and Python implementations share authorship. Replaying archived results checks computations. Independent replication would require fresh collection.
