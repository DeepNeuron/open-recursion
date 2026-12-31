# LeanDuet IX — The Geometry of Mutual Transformation

**Can each person make a difference to who the other becomes while leaving them in control?** Yes, in a specified sense. Give each participant an effective way to keep their current practice, a way to revise it on their own, and a conditional invitation. With two invitations, each learns from the other. If one declines, both must retain the ability to make fresh choices in the next round.

This follows [VIII](https://github.com/DeepNeuron/open-recursion/pull/434), which asked what another observer could reconstruct after a conversation. IX changes the participants during the interaction and asks what they can still do afterwards. Deep Prasad’s [Effective Sovereignty](https://deepprasad.substack.com/p/effective-sovereignty) motivates the test of future agency after disagreement. [Covert Agreements and the Coming Sovereignty Shift](https://deepprasad.substack.com/p/covert-agreements-and-the-coming) motivates the distinction between influence and ownership. The formal choices below are specific to this study.

See the [Affinity supplement](affinity/README.md) for an observer’s question. Can the order in which someone revisits ideas reveal whether they learned from a partner or revised alone?

## The model

A person's current practice has a public contribution, a history and a private bit. Actions are simultaneous. Each can choose **keep**, **revise** or **invite**. Each partner acts on their own terms. The table gives the pair of effects, with the row participant first.

| Left / right | Keep | Revise | Invite |
|---|---|---|---|
| Keep | Keep, keep | Keep, revise | Keep, keep |
| Revise | Revise, keep | Revise, revise | Revise, keep |
| Invite | Keep, keep | Keep, revise | Learn, learn |

A revision changes the owner's contribution and private bit and adds an event. Learning adopts the other person's earlier contribution, combines it with the owner's private bit by XOR, and adds a learning event. Both parties change on every mutual invitation. Holding a participant fixed and varying the other contribution changes the learner's next state. Thus the partner affects content as well as permission. A dissenting participant cannot prevent the other's independent revision.

This is a synthetic definition of change. Keeping a choice alive does not require the power to erase experience. Different previous public contributions can lead to the same next **local** state. The joint pair may still distinguish them. A refusal does not promise that the other person will continue cooperating.

## The price of influence

For a participant with n distinct personally guaranteed outcomes, there must be at least **n + 1 commands** if any response of theirs can depend on the other side. A guaranteed outcome has a constant row in that participant's response table. Two distinct guarantees require different rows. A row on which the partner can make a difference is necessarily a different row. This counts actions at a single simultaneous decision, not buttons on a multi-step interface.

[Mutual.lean](Mutual.lean) proves the lower bound for arbitrary finite command budgets, and constructs a matching menu for any nonempty set of personal choices by adding an invitation. The clean three-command table is forced once we impose both guarantees, reciprocal invitation and unchanged fallback. Its uniqueness is conditional on those design requirements.

We enumerated all 19,683 labeled local response tables with three commands and three effects. Exactly 108 have the two constant personal rows and a nonconstant third row that can yield innovation.

| Cumulative requirement on a pair | Ordered pairs |
|---|---:|
| Both local tests pass | 11,664 |
| There is a simultaneous innovation | 2,304 |
| Neither can innovate without both invitations | 576 |
| An unmatched invitation leaves its sender unchanged | 36 |

At the last stage the 36 possibilities are just 3! labelings on each side. For a check on the first count, there are six ways to locate the two personal rows. The remaining row has 27 possible assignments, eight without innovation and one constantly innovative. This gives 6 × 18.

## The right to refuse tomorrow

A live public stage offers implementation plans for the same immediate table. The steward must commit to one plan before the participants act. Each plan names successors for three branches.

1. No one revises and there is no joint learning, including a refused invitation.
2. At least one person revises independently.
3. Both invite and learn.

The live-stage predicate and these three transition categories are modeling assumptions. The proof `realized` checks that quantifying over branch lists covers exactly the stage paths produced by joint moves. The model abstracts from costs within a live stage, differences among types of refusal and changes to the institutional description itself.

Let K₀ contain the live stages. Keep a stage in Kₙ₊₁ if it is live and **one** plan sends every possible branch into Kₙ. Let K be the intersection of all these sets. Lean proves the following results.

- **Uniformity.** With a finite nonempty plan menu, membership in K is equivalent to surviving every future response sequence under one stage-dependent rule. The set of stages can be infinite. The rule can choose a different plan at a different stage.
- **Revision.** At each stage in K, allow exactly those plans whose every branch remains in K. A plan is always available. Switching freely among the allowed plans remains safe. Every other rule that permits arbitrary switches and never runs out of plans must respect the same restriction at every state it reaches.
- **Failure of the finite-plan assumption.** At entry, choose any finite duration, after which the institution shuts down with no renewal. For every finite rehearsal there is a long enough term. Every actual choice eventually expires. Even a history-dependent controller cannot prevent the countdown after the first choice.

The order of decisions is essential. A system can assign one plan to agreement and another to refusal, each failing on the other branch. Retrospective analysis finds a plan for every outcome. Neither can be promised in advance. A second example sustains mutual acceptance indefinitely while making a single refusal terminal. In both examples the immediate choices can look correct.

## Continuation census

[Registration](../../prereg/PRE-9469.yaml) fixed two live stages, one dead stage, two labeled plans per live stage, three branches per plan, and start stage zero. There are 3¹² = 531,441 transition tables. [audit.py](audit.py) used elimination and independently checked all four stationary policy assignments by reachable-state exploration.

| Start-stage fate | Plan committed first | Plan selected in hindsight |
|---|---:|---:|
| Lost in the first elimination | 263,169 | 158,193 |
| Lost in the second elimination | 113,715 | 83,979 |
| Survives indefinitely | 154,557 | 289,269 |

Zero policy-search discrepancies. Allowing the plan to depend on the outcome falsely accepts 134,712 tables under the advance-choice requirement. In [audit.json](audit.json), key 0 means no elimination, and 1 or 2 gives the removal round.

The supplementary [switching audit](switches.py) separates existence from enforceability. Of the 154,557 viable starts, 130,644 initially permit only one plan and 23,913 permit either. Only **4,761** remain viable if a steward may choose absolutely any plan forever. The other 19,152 two-plan starts need a restriction later on some reachable path.

A separate count checks these results. At a live stage, eight of 27 single plans avoid the dead stage on all three branches. Both live stages survive in (27² − 19²)² tables. A further (27² − 26²) × 19² keep only the start stage. Unrestricted switching works if all 12 destinations are live, or if all six start destinations return to the start and the other stage has some dead destination. These are counts of labeled synthetic mechanisms, with no probability model for institutions.

## BRIDGE and CYBERAN implications

**Can the recipient tell what they are inviting?** A fixed preview supports a family of approval rules exactly when two proposals with the same preview get the same verdict under every rule in that family. The vector of required verdicts is the coarsest sufficient summary. If those rules distinguish every pair of gifts, the preview must distinguish them too. Two rules that separately inspect the first or second bit of a proposal each need just one bit. A single saved preview that supports both must distinguish all four proposals. A fresh question after a change of mind is a different interface.

The supplementary theorem `bilateral` connects sufficient previews to actual joint learning on the keep-or-invite branch. Both judgments must be favorable. If either declines, neither learns. Independent revision remains available through the third command.

**What remains private?** In the concrete process, flipping either initial private bit preserves the full public record and the other participant's state for arbitrarily many rounds when action rules use only public history and the owner's public contribution. The private bit itself evolves. This is a restricted information-flow result. A later public comparison of the evolving bit with a known proposal reveals the bit and can recover its earlier value given the update. The proofs do not claim that a publicly declared private preference remains hidden.

**What would an auditor need?** Declare the protected alternatives and their costs, identify who binds the implementation, record the proposal actually evaluated, and test all branches after both acceptance and refusal. A feasible plan that nobody can enforce is only an existence witness. The study assumes commands are accessible and honestly implemented. It cannot establish informed human consent, absence of coercion, legitimate authority, or which capabilities people should value.

## Reproduce

Run `bash research/leanduet009/check.sh` from the repository root with Lean 4.19.0 and Std, Python 3.12, Bash and cmp. The single Lean file runs independently. It prints 40 dependency reports. Only standard Lean axioms occur. The Python census and the model-to-world interpretation are outside the Lean proof.

[Tests](../../tests/test_leanduet009.py) cover simultaneous choice, a delayed failure, the disclosure boundary and both replays. [Results](../../results/RES-9469.yaml) distinguish the registered census from the additional switching, preview, information and infinite-horizon analyses. All checks are same-author. Independent reproduction is welcome. No training, deployed agent changes or governance decisions.
