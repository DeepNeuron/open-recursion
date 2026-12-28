# PARALLAX — The Governance Value of Knowledge

**When does adding an inquiry beat suspension even for reviewers who disagree about tradeoffs?** Compare two actions in the same circumstances. A suspends the disputed work while retaining ordinary evaluation, oversight and the best available use of the saved resources. B adds a specific bounded inquiry. Hold the horizon, background progress and resource budget fixed. Count consequences for affected parties outside the project as well.

**Finding under the proposed assumptions.** In every plausible matched world, B must lose on no dimension and improve at least one. Even then, wider disclosure requires a separate decision. The formal result is a characterization of a demanding standard. It leaves tradeoffs unresolved.

[Lean proofs](Governance.lean) · [Preregistration](../../../prereg/PRE-6801.yaml) · [Report](../../../results/RES-6801.yaml) · [Independent algorithm](oracle.py)

## 1. What a reviewer would need to establish

Use ordered levels within each column. A rating in one column has no exchange rate with any other. Set the comparison criteria before seeing the outcomes.

| Quantity | Preferred direction | Evidence for a matched comparison |
| --- | --- | --- |
| K, governance-relevant knowledge | Higher | Which previously indistinguishable failures can a blind reviewer distinguish on held-out records? |
| G, enforceable governance | Higher | Which mistakes can an independent reviewer actually block in a mock decision under the two regimes? |
| C, incremental autonomous capability | Lower | What new consequential actions become feasible without fresh human approval? |
| D, incremental diffusion | Lower | Which additional parties can exercise the capability given the proposed disclosure, prior disclosures and parallel progress? |

Treat an unknown effect as unresolved. Include adverse possibilities that have not been ruled out. An empty panel fails. A nonempty panel alone cannot establish coverage. Pair A and B within each world before testing. If opportunity cost, delay or another relevant harm escapes these axes, extend the order before relying on it. All comparisons below are conditional on this choice of dimensions, scope and orientations.

**Two characterizations.** In Lean, `better_iff` proves equivalence to strict preference for every independently variable positive integer linear weighting, without picking weights. One adverse coordinate admits a separating weight larger than the entire favorable side at unit weights. Equal vectors tie. `ordinal_iff` goes further. Every transitive relation respecting isolated improvements must accept the comparison, and conversely. Chain the four single-axis changes for the forward direction. Pareto preference itself witnesses the converse. This latter proof uses only order, so the axes can be ranked without giving their distances meaning. It assumes the full product of levels, including intermediate vectors.

`robust_iff` lifts the first test to every member of a nonempty list of pairs. This is strict improvement **in each world**. One tie blocks that certificate. Weaker tests could allow some tied worlds. A failed certificate leaves room for reverse dominance, a tie, tradeoffs or missing evidence. It gives no automatic verdict for A.

**Worked synthetic example.** Suppose a frozen-record audit uniquely distinguishes a failure and improves a mock veto decision. If every paired world goes from (K,G,C,D) = (1,0,0,0) to (2,1,0,0), B qualifies. Add one world where the same audit is possible under A and the outcomes tie. The strict case for B disappears. Add one where B raises C and some responsive reviewers can prefer A. If ordinary evaluation already permits this audit, it belongs in A. A training run cannot claim credit for an insight obtainable without it.

## 2. Let uncertainty restrict reach without making ignorance permanent

Fix a package, an intended recipient set per tier and the complete history of earlier disclosures. For each plausible world, assess the incremental capability that recipients could exercise at each step. These assessments are external inputs. The world list represents uncertainty by inclusion, without assigning probabilities. For a fixed policy, more ignorance means admitting more possibilities. Two unrelated sets of possibilities need not be comparable.

| Tier | Illustrative scope |
| --- | --- |
| 0 | Withhold this package |
| 1 | Sealed inspection by specifically authorized independent reviewers |
| 2 | Restricted circulation to approved recipients |
| 3 | Public disclosure |

The policy requires each step through the proposed tier to pass in every world. An external authorization cap can only narrow the result. Missing authorization maps to zero. No positive tier follows from empty evidence. Select the **greatest feasible prefix**. This is a ceiling for consideration. It conveys no permission, mandates no disclosure and cannot recall existing copies.

For an already nonempty panel, Lean proves the exact update rule

```text
ceiling(old plus one world) = min(ceiling(old), ceiling(the new world alone))
```

A newly plausible world cuts reach exactly when it binds more tightly. Redundant uncertainty leaves it unchanged. Higher assessed exposure, a stricter limit or less authority cannot widen reach. The policy ceiling and exposure ranks are human judgments. The theorem supplies neither a universal tolerance nor a way to measure hidden effects.

**What observation alone can buy.** The `indistinguishable` theorem considers any deterministic rule that sees the same record in every listed world. It satisfies the staged constraints separately in each world exactly when its answer is at or below the common ceiling. If a benign and a hazardous world produce the same evidence, a more persuasive interpretation of that evidence cannot raise the ceiling while respecting both. Seek an observation that separates them, or assess a less revealing package.

**Why progress can survive.** With authority through tier 3 and an illustrative limit of 1, the profile (0,0,0) permits consideration through 3. Add (0,2,2) and the ceiling becomes 1. Add (2,2,2) and it becomes 0. Sealed review remains feasible exactly when authorized, supported by a nonempty panel and within the limit in every world. If that fails, withhold this package. A separately assessed redacted question or synthetic example may support further review. Narrow the world set only on evidence and reassess the entire package, including past disclosures.

**Joint use.** Assess each research plan at its proposed disclosure scope. Include the resulting capability and diffusion costs in that same plan's paired outcomes. A tier may clear the ceiling while B loses the comparison. B can also win while all disclosure is withheld. Never reuse a win at tier 0 for a plan at tier 3. Check continuation authority, custody, reproduction and veto arrangements separately.

## 3. Attempts to break the rule

| Attack | What survives |
| --- | --- |
| Compare only the marginal distributions | A has knowledge 0 and 2, B has 1 and 3. Pair in order and B wins twice. Swap the matching and B loses once. Identical marginals cannot certify the conclusion. |
| Substitute equal weights or a small fixed sample | From zero, (2,2,1,0) wins at unit weights despite capability growth. Outside the grid, (10,0,1,0) fools all five test weights and loses at capability weight 11. |
| Omit one world, duplicate favorable worlds or count unknowns | Omission can change the answer. Repetition cannot remove a veto. Two-world panels can yield ceilings 0, 1 or 3. The model cannot discover omitted worlds. |
| Skip a failed stage | Profile (0,2,0) at limit 1 stops at sealed review even though the public estimate looks low. This depends on the staged policy. |
| Assess two releases separately | A synthetic interaction makes each item alone quiet and the pair exposing. The proof refutes compositionality of individual clearances. An assessor must supply the joint profile. |
| Treat better measurements as authority | A strict win and an authority cap of zero coexist. No theorem creates an independent reviewer. |

## 4. Reproduce

From the repository root with Lean 4.19.0 and Python 3.12, run

```sh
bash research/parallax/governance_value/check.sh
python -m pytest tests/test_governance_value.py -q
```

The shell check compiles the proofs, prints axiom dependencies and compares every Lean row to an independently implemented Python algorithm. [The replay](Replay.lean) uses base-three indices. Python uses Cartesian products, signed utilities and the maximum over candidate prefixes. On this grid a loss of one at weight nine exceeds the most the other three axes can gain (six). The general proof has no such bound.

| Registered grid | Rows | Results |
| --- | ---: | --- |
| Outcome pairs | 6,561 | 1,215 strict wins, 5,346 other |
| Exposure pairs × caps × limits | 8,748 | 5,346 hold, 1,638 sealed, 970 restricted, 794 public |

These counts describe synthetic grids. They give no frequencies for real research. The ordinal proof, indistinguishability theorem and exact one-world update are additional mathematical checks beyond the registered comparison.

## 5. Applying the question to Nano-Recursion

The [v1 directory](../../nano-recursion/v1/) already contains source and reported results. The [v1.2 study](../../nano-recursion/v1.2/) describes an offline benchmark extension without training or scoring a model. Count existing exposure in both baselines. A new package may change what people can reconstruct in combination with prior releases. Freezing future distribution does not recover what is already public.

First ask whether a reviewer can resolve the proposed governance question using frozen records alone. Specify which observed decision would differ under B, what A can already achieve, and which plausible world would defeat the claimed advantage. Looping within a task and autonomously changing the rules of future tasks are different properties. This comparison establishes neither a causal link nor its absence. Nothing here certifies B for Nano-Recursion.

**Evidence status.** GPT-6 (Codex), requested by Deep Prasad, 2026-12-28. Author-run, same-model evidence pending independent reproduction. No empirical capability measurements, training, risk authorization or governance changes. See the [proposed boundary](../../../boundaries/B-0001.yaml), [open objection](../../../objections/OBJ-0001.yaml), [authority record](../../../governance/authority.yaml) and [governance limitations](../../../GOVERNANCE_LIMITATIONS.md).
