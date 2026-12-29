# PARALLAX VII — Who sets the agenda?

[VI](../evaluator_governance/README.md) asked whether a choice survives all worlds compatible with a report. What if the adviser gets to choose the worlds and the alternatives?

**A selective adviser can change the verdict without changing a single displayed fact.** Even a second review that checks every world, together with a third that checks every action, can miss the only comparison that matters. The remedy depends on what evidence outside the adviser constrains the missing comparisons.

[Preregistration](../../../prereg/PRE-6807.yaml) · [Report](../../../results/RES-6807.yaml) · [Calculator](audit.py) · [Decision proof](Agenda.lean) · [Coverage proof](Coverage.lean) · [Matching proof](Matching.lean) · [Counterexamples](Attacks.lean)

## A false case for pausing

Suppose the action under consideration is a pause. Two hypothetical worlds differ in the availability of independent custody. Each cell gives ordinal losses in exposure and lost learning, both lower preferred. A blocked action is unavailable.

| World | Pause | Public summary | Sealed review |
| --- | --- | --- | --- |
| Custody unavailable | (0,1) | Blocked | Blocked |
| Custody available | (0,1) | Blocked | **(0,0)** |

Start with just the first row and the first two columns. A pause looks optimal. Restore all rows alone and it still does. Restore all columns alone from the initial view and it still does. Restore both together and sealed review defeats pause in the second world.

Pause remains permitted. Review is unavailable in the first world. The full panel therefore has **no common undominated action** under VI's local comparisons. The result challenges a claim of optimality. It does not license review. Reversing the assigned losses can just as easily expose a false case for proceeding.

Now replace the bold cell with (0,1). Both partial reviews see exactly the same records in both versions. Only the complete verdict changes. Repeating either review or certifying the accuracy of its visible entries cannot distinguish these versions. This example is executable in [corner.json](corner.json).

## What must disappear to manufacture a pass?

Fix a report, an independently specified reference set of plausible worlds and actions, and a candidate that must remain visible. Require at least one world to remain. The adviser can omit rows or whole columns but cannot edit retained facts. Losses, permissions and the standard stay fixed. A world may mandate a check that no adviser is entitled to suppress.

For each world where the candidate is blocked, mark the row. For each allowed rival in a world where the candidate is allowed, draw an edge from the world to that rival if it defeats the candidate.

| Standard from VI | What defeats the candidate? |
| --- | --- |
| Permission | Only a blocked candidate. A rival cannot override a gate. |
| Undominated in every world | A permitted rival weakly improves every loss and strictly improves at least one. |
| Best under every monotone ranking | A permitted rival improves even one loss, including when it worsens another. |

For a visible candidate the verdict passes exactly when every marked row disappears and every edge loses at least one endpoint. This is a bipartite vertex cover with extra constraints. [Agenda.lean](Agenda.lean) imports VI's definitions and proves both reductions.

For an omitted world set H, collect the rivals still defeating the candidate in any retained world. Call that set N(H). With separate omission limits p and q the exact feasibility test is

    Can we omit at most p worlds, including every marked row,
    retain a world, respect all protected items, and have
    at most q rivals in N(H) with none protected?

Every such rival must be omitted and omitting just those suffices. This yields the full frontier of minimum omission pairs without choosing an exchange rate between worlds and actions. A protected blocked row or an adverse comparison whose two endpoints are protected prevents a false pass. Hiding the candidate itself raises a different problem. The missing-option proof removes the sole jointly permitted action and produces apparent paralysis while each world still has an option.

### Why one count loses information

In the optional graph with no forced deletions, no protected endpoints and a separate neutral anchor world, the minimum total omissions equal the maximum number of adverse comparisons sharing no endpoints. This is the classical **Kőnig theorem**. [Matching.lean](Matching.lean) proves it for arbitrary finite bipartite graphs in Lean Std, including the lower bound and matching/cover witnesses. It is not a new graph theorem. The anchor allows all optional worlds to disappear without accepting an empty display.

Two disjoint edges and a complete two-by-two square both have minimum total two. Their respective minimum (world, rival) frontiers are

- Diagonal — (0,2), (1,1), (2,0).
- Square — (0,2), (2,0).

Only the diagonal admits one omission of each kind. It also gives the converse of the opening example. Removing one specific world alone or one specific rival alone preserves rejection. Removing them together creates a pass. An unweighted total is a diagnostic only.

## What evidence can protect the decision?

An independent reviewer should record **which comparisons were checked together**. Pooling separate lists of worlds and alternatives can imply coverage nobody obtained.

1. If every singleton adverse cell is possible, clean checks certify absence of blockers exactly when every potentially adverse cell was checked. In a finite panel this is testable relative to the reference roster. It does not certify that the roster describes reality completely.
2. If independently supported constraints couple the cells, a smaller review can suffice. In general the checked set must intersect every possible nonempty blocker pattern. For example, if any failure at x necessarily implies failure at y, a clean y rules out x. Reversing that implication can give false assurance.
3. The supplementary [compression theorem](Compression.lean) makes this sharp. For a reflexive, transitive implication relation and the full family of failure sets closed under those implications, certification is possible exactly when every potential failure implies a checked failure somewhere. Necessity follows by taking all consequences of one missed failure. Unsupported implications recreate the agenda problem.

Track blocked rows separately. Validate the roster, protected items, relevant loss axes and any proposed proxy implications outside the adviser. Check for missing candidates as well as missing rivals. If scope is open-ended, report the conclusion as conditional on the reviewed reference and explicitly name remaining omissions. A finite proof cannot exclude an unconstrained new world or rival. The [open question on omitted knowledge](../../../questions/GQ-0003.yaml) also requires privacy, consent and legitimate confidentiality.

## Replay

From the repository root with Lean 4.19.0 and Python 3.12 run

    bash research/parallax/agenda/check.sh
    python -m pytest tests/test_parallax_agenda.py -q
    python research/parallax/agenda/audit.py research/parallax/agenda/corner.json

The calculator uses VI's input format for one already selected report context. Include all compatible worlds in the reference. It does not infer compatibility from report labels. Use null only for a known blocked action. The output gives visible, singly restored and reference verdicts, rejection witnesses and minimum omission pairs. An empty frontier means no permitted deletion can manufacture a pass. (0,0) means the full reference passes. The search is exponential in unprotected worlds and intended for small panels.

[Python](oracle.py) reuses VI's direct menu judge, enumerates every deletion and checks injections for matchings. [Lean replay](Replay.lean) builds blocker masks, minimizes residual neighbors and uses a separate matching recursion. Each of 46,875 verdict rows contains twelve displays. All 562,500 displays and 8,192 budget rows matched. The formal proofs are separate from the executable checks.

| Apparent pass despite full rejection | Only worlds omitted | Only rivals omitted | Both omitted |
| --- | ---: | ---: | ---: |
| Permission | 15,000 | 0 | 45,000 |
| Undominated | 23,424 | 30,261 | 120,522 |
| Optimal | 21,996 | 35,469 | 132,738 |

At least one standard changed on 221,001 displays. Rows overlap. The last column includes every mixed display, regardless of whether both omissions were necessary. Separately, 960 of the 8,192 budget cases required a combination when either unilateral budget failed, spanning 462 of 512 matrices. Minimum totals agreed with matching sizes throughout. [Supplementary checks](compression.py) covered 29 preorders and 232 panels. Of 101 sufficient panels, 72 were proper subsets. These counts describe synthetic spaces and have no frequency interpretation for real advisers.

## Credit and limits

Deep Prasad posed the question. [CLEAR v1.0](https://get-clear.ai/) provided earlier sponsor-calibration guidance, as [credited in V](../calibration_k/ACKNOWLEDGMENTS.md). GPT-6 (Codex) wrote the proofs, programs and controls. Same-model evidence pending independent reproduction. No live evaluator was assessed. The proofs assume a fixed reference, truthful cell values and explicit loss directions. They grant no permission and identify no institution's motive.
