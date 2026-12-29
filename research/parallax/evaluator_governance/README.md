# PARALLAX VI — Governance Under Unidentifiable Evaluator Bias

**Can a decision be justified without knowing whether the evaluator is biased?** Yes, conditional on a declared standard and independently defensible inputs. Sometimes the right output is a set of options. Sometimes it is a small, checkable explanation of why there is no such choice.

[PARALLAX IV](../evaluator/README.md) shows why an announced test can miss ordinary discrepancies. [V](../calibration_k/README.md) asks what independently matched records can establish. Here we allow the reliability bound to be entirely absent. We ask which choices survive even if no probability can be assigned to the evaluator being correct.

[Policy theorem](Policy.lean) · [Decision standards](Standards.lean) · [Counterexamples](Attacks.lean) · [Consistency theorem](Coherence.lean) · [Preregistration](../../../prereg/PRE-6806.yaml) · [Report](../../../results/RES-6806.yaml)

## A decision without a reliability score

Take three hypothetical options. Pause, commission an authorized sealed review, or issue a public summary. Suppose the last option lacks the required permission. The evaluator might advise either hold or proceed in both remaining scenarios. The reviewer has no basis to discount either scenario after either message.

The [example](example.json) uses ordinal losses. Smaller is better within a column. Each tuple gives exposure, lost learning and concentration of access, in that order. Numbers illustrate assumptions and have no common unit.

| World | Pause | Sealed review | Public summary |
| --- | --- | --- | --- |
| Review is contained | (0, 2, 2) | (0, 1, 1) | Blocked |
| Review adds exposure | (0, 2, 2) | (1, 1, 1) | Blocked |

**Permission.** Both pause and review are available in each world by hypothesis. A hard gate is checked before preferences. No gain on any axis offsets a missing permission.

**Undominated in every world.** Only review survives. In the first world it weakly improves every loss and strictly improves two. In the second, the options trade exposure against lost learning and concentration. Each survives locally there.

**Best under every monotone evaluation.** Neither qualifies across both worlds. Someone prioritizing exposure can prefer pausing in the second world. Declaring review the unique survivor did not make that objection disappear.

This is a diagnostic for an explicitly chosen standard. Without the premises about containment, opportunity cost, authority and loss ordering it says nothing about a real release. Missing information is represented by additional possible worlds. An unknown effect cannot be entered as zero. A delay, referral or search for evidence also has consequences and must pass the same checks if proposed as an action.

## The policy theorem

Fix nonempty sets of worlds and actions. Include plausible evaluator behaviors, errors of omission and consequences for parties outside the project. Let R(w) contain every report that could arrive in world w. Require at least one possible report per world, including silence if relevant. Let A(w) be the acceptable actions in w under **one** declared standard.

For any reachable report r the exact available choices are

    C(r) = intersection of A(w) over all w with r in R(w).

A policy meeting the standard for every possible world and report exists exactly when each reachable C(r) is nonempty. Choose any member per report to prove existence. This does not supply a neutral tie-break. A lottery cannot repair an empty intersection if every supported outcome must satisfy the standard. No claims about expected utility follow.

- **Unrestricted advice.** If every message is possible everywhere, every C(r) is the same intersection. Advice may suggest a hypothesis to check. It cannot remove a world on its own. Even a single universally possible report forces an everywhere-acceptable fallback for a total policy.
- **Evidence with independent support.** A report can help if another source justifies excluding particular possibilities. Reliability probabilities are unnecessary. Incorrectly excluding one possibility can fabricate a policy. Adding possibilities can only shrink the admissible set for a fixed report.
- **Conflict witness.** If C(r) is empty, pick one compatible world rejecting each action. With m actions at most m worlds are needed. This is tight. Let each of m worlds reject a different action and accept the rest. Every proper subset permits a choice.
- **Exact test for new evidence.** A fixed observation suffices precisely when it splits every such blocking tuple within every report. If any blocking tuple can still produce a common observation, the conflict remains. This theorem assumes observations leave outcomes and permissions unchanged. When acquiring evidence changes the world, assess that intervention separately.

For example, three worlds admit {B,C}, {A,C}, {A,B}. Every pair has a common action. All three together have none. A verified bit distinguishing the first world from the other two suffices. Choose B or C on the first branch and A on the second. No constant observation suffices, so one bit is minimal here. If a single world rejects every action, even full identification cannot rescue the menu.

## Which standards actually survive?

Compare an action only to locally permitted rivals, including rivals available in that world alone. This is a demanding hindsight test. Restricting rivals first to universally permitted choices would answer a different question. Requiring survival separately in each world is also stronger than asking whether a single rival dominates everywhere.

For a fixed world, let a strict evaluation assign lower loss whenever one vector improves some coordinate without worsening any. On finitely many ordinal axes, Lean proves the following.

| Local test | Equivalent condition |
| --- | --- |
| Undominated | Some strict evaluation ranks the action first, allowing ties |
| Coordinatewise best | Every strict evaluation ranks it first, allowing ties |
| Coordinatewise best | Every weakly monotone evaluation ranks it first, allowing ties |

The proof constructs separating evaluations. A finite sum demonstrates that a strict evaluation exists. No sum, probability or numerical exchange rate is used to select an action. The choice of axes, included worlds, permissions, comparison set and decision standard remains normative.

### Can one rationale survive across worlds?

A different justification in every world may be unacceptable. Suppose a proposed action would have to satisfy both comparisons below under a single loss ranking u.

    u(1,0) ≤ u(0,1)
    u(0,2) ≤ u(1,0)

The action is undominated in each comparison. Together they imply u(0,2) ≤ u(0,1), contradicting strict preference for less harm on the second axis.

The supplementary [coherence check](coherence.py) tests a proposed policy with a common ranking on the finite observed outcomes. It requires aligned meanings and scales across worlds. Draw weak edges from selected outcomes to every local rival and strict edges from each Pareto improvement to its worse outcome. A ranking exists exactly when no strict edge has a return path. Cycles made entirely of weak edges permit ties. The proof ranks nodes by how many nodes can reach them. That construction witnesses consistency only. An identified ranking or unanimous optimality would require more evidence.

## Reproduction and attacks

From the repository root with Lean 4.19.0 and Python 3.12 run

    bash research/parallax/evaluator_governance/check.sh
    python -m pytest tests/test_parallax_evaluator_governance.py -q
    cd research/parallax/evaluator_governance
    python assess.py example.json
    python coherence.py example.json '{"hold":"sealed_review","proceed":"sealed_review"}'
    python coherence.py example.json '{"hold":"pause","proceed":"pause"}'

The last two commands return a consistent ranking and a strict cycle respectively. The calculator lists the first exclusion witness per rejected action. It rejects empty inputs and treats null as blocked. Each report with a claimed restriction needs a separately defensible basis. The software cannot establish that basis.

[Lean replay](Replay.lean) uses coordinate comparisons and products of intersection sizes. [Python](oracle.py) checks all six monotone Boolean tests on the binary square and directly enumerates all 27 response functions, including their values on unreachable labels. The replay compares every row. Lean verifies the abstract theorems separately from the executable comparisons.

| Standard across 15,625 ordered pairs of menus | None | One | Multiple |
| --- | ---: | ---: | ---: |
| Permitted | 729 | 3,888 | 11,008 |
| Undominated in each world | 5,949 | 8,289 | 1,387 |
| Best under every monotone evaluation | 9,489 | 5,661 | 475 |

Of 175,616 three-world assignments, 57,967 admit a constant action, 10,800 require conditioning on the report, and 106,849 admit no policy. Six ordered assignments of acceptable sets pass all pairwise tests while failing jointly. There were zero row mismatches. The supplementary checker agreed with an exhaustive search over 27 three-level rankings in all 4,096 labeled graph cases. Of those, 3,696 have a cycle containing a strict edge. These counts describe finite spaces, with no probability interpretation.

## Credit and scope

Deep Prasad posed the governance question. [CLEAR v1.0](https://get-clear.ai/) contributed earlier decision guidance about sponsor effects and about distinguishing risk conditions from realized failures. The [source note for V](../calibration_k/ACKNOWLEDGMENTS.md) describes that contribution and the limits of version information. No new CLEAR run or empirical bias assessment occurred here.

GPT-6 (Codex) wrote the formalization, code, examples and checks. Same-model evidence pending independent reproduction. This study proposes no amendment or operational authorization. No conclusion about an actual provider's intent follows.
