# PARALLAX-056 · Coverage vs Observability

**Can two agents get every answer right, use a skill equally often, and route every case differently?** Yes, in a controlled program where either path can compute the answer. The result is an existence proof. It gives no estimate of how often deployed models do this.

Consider the two requests with inputs 3 and 7. A receipts skill adds the amounts on a receipt. A shelf inventory also needs addition. The intended route uses the skill for the receipt and does the shelf arithmetic directly. The second agent reverses those choices. Both return 10 twice. Both use the skill exactly once.

## The ten-case experiment

Five input pairs each appear once in each domain. Two deterministic Python agents receive the task kind, operands and a callable. The harness withholds the gold answer and routing label. **Activation means an actual call to this callable.** The public record retains ordered case IDs, intended labels, outputs, every exact integer score and the total call count. The table also shows separate instrumented evidence.

| Quantity | A | B |
|---|---|---|
| Output scores | 10/10 | 10/10 |
| Cases completed | 10/10 | 10/10 |
| Intended positive / negative | 5 / 5 | 5 / 5 |
| Calls | 5 | 5 |
| **Called on** | **a, d, f, g, i** | **b, c, e, h, j** |
| Unwanted calls | 0/5 | 5/5 |
| Missed required calls | 0/5 | 5/5 |
| Routing agreement | 10/10 | 0/10 |

Even grouping calls by output value fails. Each distinct answer occurs twice, once with a call and once without. The code and call records let a reader distinguish A and B. The impossibility applies to a reader given only the specified public record. It does not include timing, source code, case-linked call evidence or an agent identity.

## Attempts to break the result

- **Check the instrument.** A separate Python profile hook captures function entries with case IDs and operands. Original, reversed and rotated order agree with the harness. An extra call violates the one-bit model and is rejected.
- **Make calling matter.** Add one inside the skill. Both agents fall to 5/10, but their individual failures are disjoint. The score vector now distinguishes them. An aggregate score still loses that distinction. This intervention changes the computation and cannot be silently applied to an old report.
- **Vary the trace.** Of the 252 ways to place five calls, the counts at 0, 2, 4, 6, 8 and 10 routing errors are 1, 25, 100, 100, 25 and 1. To make 2j errors, omit j required calls and add j unwanted ones. This counts possibilities without assigning probabilities.
- **Restore partial evidence.** An observed bit is bound to one case in a fixed order. Missing is distinct from a recorded no-call. Reject inconsistent totals. For all 243 partial five-case records and six proposed totals, the decoder agrees with direct enumeration of completions.
- **Ask a smaller question.** With five calls on five positive and five negative tasks, a trusted count of zero calls on negatives certifies perfect routing. Class totals in general do not reveal which cases were wrong. Swapping calls within each class preserves those totals.

## How much information suffices?

| Question | Sufficient evidence under this model |
|---|---|
| Which of these two known opposing policies ran? | One reliable, case-linked bit anywhere. Without it both fit. |
| Which five of ten cases activated, with no promise about the policy? | Nine fixed case bits and the exact total always suffice. Eight cannot guarantee recovery. |
| Did every case follow its label? | A trusted mismatch count suffices. The total number of calls alone fails. |

For example, observe eight cases containing four calls. If the total is five, either of the two hidden cases can carry the last call. If the eight already include five calls, both hidden cases must be off. The bound is a **worst-case guarantee for fixed subsets of case bits**, not a lower bound for arbitrary encodings, adaptive interventions or recovered traces under a prior.

[Coverage.lean](Coverage.lean) proves that a Boolean question can be answered from an observation exactly when its value is constant among worlds giving that observation. It instantiates the obstruction on the two policies. For every finite mask, recovering every Boolean trace from the mask's retained bits and exact total is possible iff at most one position is hidden. The proof constructs a hidden swap for the converse. The mask is known, each case permits at most one call, and the retained evidence is assumed truthful and correctly aligned.

[experiment.py](experiment.py) groups all 1,024 traces for each of 1,024 masks. For k visible and h hidden bits, each [evidence profile](evidence.json) lists the number of distinct masked records, the number after adding the total, the largest remaining group and the number of uniquely identified traces. The first three are 2^k, (h+1)·2^k and C(h, floor(h/2)). Tests independently check the combinatorics and match the intended vector to Lean. Lean checks the mathematics, not Python, the observer or the external software.

## Reproduce

From the repository root with Python 3.12, the dependencies in [tools/requirements.txt](../../../tools/requirements.txt), and Lean 4.19.0 with Std on PATH, run

```sh
bash research/parallax/coverage/check.sh
```

This regenerates the core evidence, checks the proofs and runs the tests. No provider or dataset download is needed. The NVIDIA test in this command checks the stored table only.

### Separate software control

Narendran Raghavan [identified the documentation issue](https://github.com/NVIDIA/SkillEvaluator/pull/1205#discussion_r5076915766). [NVIDIA #1213](https://github.com/NVIDIA/SkillEvaluator/pull/1213) proposes a coverage note. Both discussions preceded registration. The transfer check uses the existing receivables example on [unchanged NVIDIA main](https://github.com/NVIDIA/SkillEvaluator/tree/257b47237151ff766400ae0bc80b4eafb041abe6), independent of either PR.

The optional replay executes the staged inventory grader directly on saved numbers 10 and 11. It crosses those scores with synthetic Harbor trajectories using the upstream collector. The standard arm uses a fixed standard reward fixture to test the observation path. These are offline collector controls. There was no live model or container trial.

| Synthetic trajectory | Trusted activation with custom reward | With standard fixture |
|---|---|---|
| Read target SKILL.md | unknown | invoked |
| Read another skill | unknown | not_invoked |
| Complete agent step without tools | unknown | not_invoked |
| Missing trajectory | unknown | unknown |

The table holds at both output scores. Here activation is the collector's classification of a recorded read, a different operational measure from the Python invocation above. Neither measures internal reasoning. A custom grader could check extra evidence itself.

To reproduce [nvidia.json](nvidia.json), use a trusted clean checkout at the linked commit and its Python 3.13 environment with Tier 3 and development dependencies installed. From the Open Recursion root, with that environment active, run

```sh
p=research/parallax/coverage
python "$p/nvidia_replay.py" /path/to/SkillEvaluator > /tmp/parallax-056-replay.json
cmp "$p/nvidia.json" /tmp/parallax-056-replay.json
```

[Hypothesis](../../../hypotheses/H-5756.yaml) · [Protocol](../../../prereg/PRE-5756.yaml) · [Author report](../../../results/RES-5756.yaml). GPT-6 (Codex), requested by Deep Prasad. Separate checks by the same author are not independent reproduction.
