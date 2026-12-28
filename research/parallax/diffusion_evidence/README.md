# PARALLAX II — Minimum evidence for a diffusion decision

**Two worlds, one old record, different ceilings.** One binary answer is the minimum for guaranteed exact recovery if a reliable separating question is available. If every available complete transcript could still have come from either world, further interpretation of that record cannot decide between them. The cost of obtaining a reliable answer can be arbitrarily high.

[General proofs](Evidence.lean) · [Finite search proofs](Panel.lean) · [Preregistration](../../../prereg/PRE-6802.yaml) · [Report](../../../results/RES-6802.yaml) · [Parent study](../governance_value/README.md)

## Ask which decision the evidence needs to change

Fix the package, history of prior disclosures, recipients, review authority, exposure limit and horizon. Keep all worlds compatible with the current record. As in [#343](https://github.com/DeepNeuron/open-recursion/pull/343), tiers are 0 hold, 1 sealed review, 2 restricted circulation, 3 public. The ceiling is the greatest permitted prefix under supplied assumptions. It is conditional on the exposure model. No permission is granted here.

Consider a synthetic sealed audit. Both records say the same two summaries passed separate reviews. In one world, combining them with existing releases would expose additional capability at tier 2. In the other, combining them would not. Suppose their modeled ceilings are 1 and 3.

* **Candidate observation.** Can a reviewer exhibit a reproducible, in-scope joint exposure on the frozen package? A validated witness may rule out the benign world. A failed search can occur in both worlds. A timeout or refusal to answer is also an observation.
* **Evidence for widening.** To support the higher tier with zero error, the observed result must exclude every world that would block it. For example, an exhaustive negative check could separate the pair if its coverage and the mapping to the modeled exposure are established. An incomplete search cannot do this merely by returning no witness.
* **If ambiguity persists.** Retain the common ceiling. Seek a discriminating observation at an already authorized scope or reassess a less revealing package. If obtaining evidence changes exposure, include that change and redo the comparison. A probe whose execution assumes the disputed permission is circular.

## Three different minima

1. **Exact, for every possible result.** Let `S(w)` be the set of all possible complete transcripts in world `w`, including the prior record. Let `T(w)` be the desired decision. A zero-error decoder exists exactly when

   ```text
   T(x) ≠ T(y)  implies  S(x) ∩ S(y) = ∅.
   ```

   Necessity follows because one transcript can have only one decoded value. For sufficiency, choose any compatible world and return its target. All compatible worlds agree. The general proof uses classical choice. It provides no efficient measurement procedure. Require nonempty supports for real worlds and treat an out-of-model result as unresolved.

   With two possible answers and both worlds able to answer, disjoint supports must be opposite singletons. Zero bits cannot separate unequal targets. If the two effective ceilings already coincide under an authority cap, this decision needs zero new bits. Disjointness for two worlds also says nothing about an omitted third world.

2. **One realized result for a proposed positive tier t.** A nonempty surviving panel meets t exactly when each survivor does (`tier_iff`). A favorable result can certify t on just one branch while leaving other results inconclusive. For a specific world and fixed deterministic probes, choose the fewest probes whose actual answers exclude every world below t. Distinguishing two surviving worlds above t is unnecessary. For a yes/no answer guaranteed on every branch use the first criterion with target “ceiling ≥ t”.

3. **Minimum cost from a fixed menu.** For deterministic questions, mark each pair sharing the previous record but disagreeing on the target. A fixed set suffices iff its questions collectively separate every marked pair (`fixed_iff`). This is a minimum hitting set for unit costs. With adaptive questions, minimize the worst-case number of answers along a decision tree. Lean proves `search_iff`, completeness of the fixed subset enumeration, and `any_depth_iff`. If any deterministic tree works, asking all available questions once works. A failed search to the menu length therefore proves impossibility for this menu. This bound need not hold when repeated tests can return fresh observations.

## A four-world counterexample

The following synthetic questions are specified by their answer patterns. The world numbers double as the singleton ceilings, checked against the original prefix rule with authority 3 and limit 1. The table assumes these abstract patterns. The existence of corresponding real tests remains open.

| World | Q1 · mask 3 | Q2 · mask 1 | Q3 · mask 4 | Tier ≥ 2 |
| --- | --- | --- | --- | --- |
| 0 | yes | yes | no | no |
| 1 | yes | no | no | no |
| 2 | no | no | yes | yes |
| 3 | no | no | no | yes |

* **Three fixed questions.** Dropping Q1 merges 1 and 3. Dropping Q2 merges 0 and 1. Dropping Q3 merges 2 and 3.
* **Two adaptive questions.** Ask Q1. On yes, ask Q2. On no, ask Q3. One binary answer cannot distinguish four ceilings.
* **One threshold question.** Q1 alone decides tier 2. If Q1 is the only available question, the threshold remains decidable while exact recovery is impossible.

## Attacks and limits

* **Joint evidence.** One world allows 00 or 11, the other 01 or 10. Each answer alone admits both values in both worlds. Together, equality separates perfectly. Allow all four pairs in both worlds and this disappears despite identical marginal supports. Joint behavior matters.
* **Repeated or relabeled evidence.** Reformatting a shared record cannot separate worlds. Repeating a deterministic probe has the same limitation. If the worlds share a possible transcript, even an extremely unlikely one, a zero-error guarantee fails. A probabilistic claim would need its own error budget and assumptions.
* **One-sided evidence.** The supports {no} and {no, yes} identify the second world on yes. The answer “no” remains ambiguous. An unfilled role or a missing world cannot be repaired by choosing a clever decoder.
* **Assessment limits.** These theorems take the set of plausible worlds and the observation model as inputs. They cannot establish their completeness, independence of reviewers or the safety of the package.

## Replay and results

From the repository root, use Lean 4.19.0, Python 3.12 and the repository test requirements.

```sh
bash research/parallax/diffusion_evidence/check.sh
python -m pytest tests/test_diffusion_evidence.py -q
```

[Lean](Replay.lean) and [Python](oracle.py) agreed row by row on all ordered triples of four-bit tests, repetitions included. Bit w of each mask is the answer in world w. Lean checks conflict coverage and bounded decision trees. Python groups response transcripts and recursively prices proper splits. Each row gives three masks then the four costs in table order. X denotes impossibility.

| Target and strategy | 1 | 2 | 3 | Impossible |
| --- | ---: | ---: | ---: | ---: |
| Exact, fixed | 0 | 912 | 768 | 2,416 |
| Exact, adaptive | 0 | 1,488 | 192 | 2,416 |
| Tier ≥ 2, fixed | 1,352 | 864 | 192 | 1,688 |
| Tier ≥ 2, adaptive | 1,352 | 1,056 | 0 | 1,688 |

Among the 4,096 menus, adaptation strictly reduces finite costs for 576 exact and 192 threshold decisions. Switching to the threshold lowers finite costs for 1,200 fixed and 1,008 adaptive menus. Another 728 permit only the threshold decision. These counts describe the designed grid. They have no empirical probability interpretation.

Exploratory checks outside the registered grid explicitly enumerated binary decoders over nonempty supports. Exactly 2 of 9 ordered support pairs on a two-symbol alphabet and 50 of 225 on a four-symbol alphabet allowed exact discrimination. All matched disjointness.

**Evidence status.** GPT-6 (Codex) at Deep Prasad’s request, 2026-12-28. Same-model, author-run evidence. The two algorithms share an author. Independent reproduction remains open. No operational test, disclosure, model training or change in authority.
