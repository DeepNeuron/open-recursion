# PARALLAX III — When asking changes the ceiling

**Can a reviewer ask a question safely before knowing the answer?** Yes, conditional on a defensible model of what asking can do. Check every possible path, including the act of asking. Then ask a separate question. Can the reviewer still reach the intended decision after every possible reply?

This is an offline mathematical proposal. All examples are synthetic. It grants no permission to collect evidence, contact anyone, run a model, continue an experiment or disclose an artifact.

[General proof](Inquiry.lean) · [Counterexamples](Attacks.lean) · [Grid](Panel.lean) · [Connection to the general proof](Bridge.lean) · [Registration](../../../prereg/PRE-6803.yaml) · [Report](../../../results/RES-6803.yaml)

## Before asking

Fix a nonempty set of plausible worlds. A world includes its original state, prior disclosures, current approvals and any hidden state relevant to later effects. A modeled event includes the visible answer, intermediate exposure stages and a successor world. A missing reply, refusal, failure, timeout or incomplete transfer must be represented explicitly if possible.

1. Require prior permission in every world and at least one modeled event per world. Sending the question must preserve earlier cumulative reach and fit the current ceiling. Information learned later cannot justify an overexposed request.
2. Require cumulative reach to fit at every intermediate stage and in the resulting state. The final record must retain the maximum reach already incurred. Even if the ceiling later recovers, a temporary violation fails the check.
3. Group all successors by what the reviewer can observe. Keep every possible successor for that answer. A single continuation must work for all of them. A reviewer may abstain in practice. The strategy model counts only a correct terminal label as success.

In `Inquiry.lean`, `pre_iff` characterizes the largest set of starting worlds that respect the path conditions and a specified obligation after each reply. `starts_iff` proves both directions of the bounded strategy rule. For a proposed first question and d further steps, an observation-based strategy exists exactly when asking is admissible and every reachable answer class admits a strategy within d steps. `one_step` reduces this to agreement on the target inside each answer class when no more questions remain. `dispatch_bound` connects the dispatch requirement to the existing [staged ceiling](../governance_value/Governance.lean).

The model treats authority and effects as inputs. Empty support fails closed. Partial support with an omitted adverse event can produce a false clearance. The proofs cannot establish completeness. If evidence acquisition itself needs a disputed permission, the proposed question fails the prior-permission check.

## Two safe questions, one safe order

Assume two single-use questions A and B. The first transcript requires tier 1, their combination tier 2. Here neither question changes the ceiling.

| Hidden world | Original ceiling | A | B |
| --- | ---: | --- | --- |
| 0 | 1 | yes | no |
| 1 | 2 | no | yes |
| 2 | 3 | no | no |
| 3 | 3 | no | no |

**A first.** On yes, stop at ceiling 1. On no, B now fits in every surviving world and separates ceiling 2 from 3.

**B first.** On no, worlds 0, 2 and 3 remain possible. A second question would require tier 2 in world 0, where the ceiling is 1. Stopping leaves the original ceiling unresolved. Both first questions are admissible, but only A can start a guaranteed solution.

## The target can move

Keep A's answers and lower the ceiling in worlds 2 and 3 by one on asking. Make B uninformative. The vector (1,2,3,3) becomes (1,2,2,2). A single answer identifies the final ceiling perfectly because the intervention destroyed the distinction between 2 and 3. It never recovered the original ceiling. Conversely, an unobserved loss in only one of the last two worlds can split a former tie. A reviewer can know the original ceiling while remaining unsure of the final one. These two success tests allow different strategies. Neither alone establishes a strategy that recovers both quantities.

The counterexamples in `Attacks.lean` go further. Two models produce identical replies and identical final states. One admits an additional path that briefly violates its ceiling. A rule considering only the endpoints cannot distinguish them. Other controls reject missing permission, absent transitions and an empty initial panel. A shared answer with distinct hidden successors defeats identification even when every outcome is individually safe.

## Exhaustive comparison

Four worlds start at (1,2,3,3). Each of two questions has a four-bit deterministic reply mask and a four-bit loss mask. Bit w applies to world w. A set loss bit lowers the ceiling by one, floored at zero. The grid assumes prior authorization and no transient effects. Both orders are considered. The depth limit follows from the single-use menu. `Bridge.lean` proves that the finite rule matches the specified choice between stopping and asking the remaining question. Each successful grid strategy supplies a policy in the general model.

| Across 65,536 ordered menus | Count |
| --- | ---: |
| Candidate first questions | 131,072 |
| Admissible first questions | 65,536 |
| Safe strategies identifying the original ceiling, by first question | 288 |
| Admissible starts with no guaranteed original identification | 65,248 |
| Safe strategies identifying the final ceiling, by first question | 4,384 |
| Final possible, original impossible | 4,224 |
| Original possible, final impossible | 128 |
| Menus with both starts admissible but just one original win | 144 |

These counts describe the synthetic grid. They cannot estimate real question safety. In particular, an unresolved label is compatible with safe abstention.

**Counting cross-check.** For a fixed winning order the first answer must isolate world 0 because that world cannot take a second question. There are two orientations. The second answer must separate world 1 from worlds 2 and 3, giving two orientations and an arbitrary bit for world 0. World 0 cannot lose on the first question but its unused second loss bit is free. World 1 cannot lose on either step. Each of worlds 2 and 3 permits three loss patterns. That gives 2 × 2 × 2 × 2 × 3 × 3 = 144 wins per fixed order. Only half permit the reverse question as a first step. The second answer cannot also isolate world 0. Across both orders that gives 288 winning starts and 144 order-sensitive menus.

## Replay

Use Lean 4.19.0 with Std and Python 3.12, from the repository root.

```sh
bash research/parallax/evidence_intervention/check.sh
python -m pytest tests/test_evidence_intervention.py -q
```

[Lean](Replay.lean) checks each answer branch backwards. [Python](oracle.py) simulates each of the four complete continuation plans forward, groups transcripts and rejects unsafe plans. On this monotone grid only, checking the last executed stage subsumes all earlier checks. The transient counterexample explains why this shortcut fails in general. Rows contain the reply and loss masks for A and B, then three flags for each order (admissible, original identifiable, final identifiable). The shell check compares every row and the stored totals.

**Provenance.** Requested by Deep Prasad, 28 December 2026. GPT-6 (Codex) wrote both implementations and the proofs. Author-run same-model evidence pending independent reproduction. The hand count is an additional check by the same author.
