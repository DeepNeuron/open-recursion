# Recursive Coevolution II — The Geometry of Mutual Transformation

Two collaborators try each other's way of judging a proposal. Afterwards
both endorse it. Could the trial itself have changed the very judgments
now being offered as proof of permission?

**Yes.** The same final standard and proposal can come from opposite
earlier verdicts. Yet mutual influence, a prior veto and the ability
to resume an earlier standard can coexist in a precise model. A
surprising cost comes from *when* the owner can choose which past
standard to use.

[Part I](https://github.com/DeepNeuron/open-recursion/pull/517) protects
acquired skills under a fixed learning rule. [LeanDuet IX](../leanduet009/README.md)
studies mutual invitation and the ability to revise independently. Here
the rule used to judge the **next** invitation can itself change. This
standalone study assumes a stable meaning for labels and a protected
procedure for refusal and recall.

## A change that can approve itself

A standard is a point on a three-point circle. Standard x rejects exactly
label x. Each partner supplies a direction for the other, clockwise (+1)
or counterclockwise (−1). A proposal specifies both labels and both
directions. Each participant sees the proposal and may refuse. Both
current standards must allow their respective labels and both participants
must vote yes before either moves. A veto preserves both standards and
both archives. Standards approve labels only. The votes cover the whole
proposal.

Consider two candidate changes on label 0 with yes votes.

| Earlier standard | Direction | Earlier verdict | Proposed standard | Later verdict |
| --- | --- | --- | --- | --- |
| 0 | clockwise | Reject | 1 | Approve |
| 2 | counterclockwise | Approve | 1 | Approve |

The first change is blocked. Its last column is counterfactual. A judge
given only label 0 and standard 1 cannot reconstruct prior approval.
A record of the direction would let the owner recompute the earlier
verdict. Establishing that a vote occurred requires separate evidence.

### Does the partner's transformation actually matter?

Start both at 0. Have each donate their current verdict on question 0
as a direction, with rejection meaning counterclockwise. Both move to 2.
Their new verdicts now move both back to 0. Freeze either donor's
contribution at its original verdict and the recipient goes to 1 instead.
Offer label 1 works for both rounds. These exchanges require fresh votes.
This two-round example feeds changed judgments back into the interaction.
It is a cycle, with no claim that either standard is better.

## What must stay with the owner?

After separation the decoder sees only the current standard and a record
the owner can read alone. Recovery means the owner can select an old
standard and use it to veto a **new** proposal while the partner keeps
their own standard. The owner can also keep the change. The archive
does not give a former self an automatic veto over the present.

For a local update f(x,s) and record c(x,s), exact recovery is possible
if and only if equal pairs (new standard, record) imply equal old standards.
The decoder can pick the unique consistent predecessor on every reachable
input. Joint reversibility is insufficient. Swapping two standards twice
undoes the swap, but a separated participant holding only the other
standard cannot recover their own.

**Timing changes the minimum.**

- Before learning the signal, connect two old standards when some signals
  can send them to a common successor. They must get different records.
  A proper coloring suffices by the collision test. On the circle all
  three pairs collide, so three record values are necessary and sufficient.
- During the transition, before losing the old information, one can number
  the distinct predecessors separately at each successor. The largest
  predecessor set determines the minimum for a finite table. The circle
  needs two values. Save the direction and turn back one step.

This counts distinguishable record values. Three values need two bits in
a fixed-width binary record. Neither timing allows querying the partner
after exit.

## A sharp bound for choosing later

Fix the current standard and the number n of accepted changes. The owner
chooses a checkpoint **after** the record has been written. Initial
standards vary. There is no other side information.

| Accepted changes | Recover the origin alone | Recover any requested checkpoint |
| ---: | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 2 | 2 |
| 2 | 3 | 4 |
| 5 | 3 | 32 |
| 10 | 3 | 1,024 |

Entries are minimum record values per owner. After two changes every
origin can reach a fixed endpoint. Saving the origin always suffices.
For arbitrary checkpoint access the exact cost is **2ⁿ values, or n bits**
in a fixed-width record. At each backward step there are two distinct
predecessors. Split possible records by their answer to the first query.
Each branch must answer every remaining query, doubling the minimum.
The direction history attains the bound. Every pair of equal-length
direction histories is realizable by jointly authorized changes for
suitable labels, initial standards and votes.

The lower bound ranges over the full offer family. The fixed question
example above uses a narrower policy and does not need to realize all
histories. A fixed initial standard, predictable signals or an external
archive can change the cost. The linear bit bound covers one path.
Preserving every branch of an expanding archive is a different problem.

## Attempts to break the result

[The census](audit.py) compares the structural minima with direct encoder
enumeration and checks all 729 labeled update tables on three standards
and two signals. The methods disagree on zero tables. **48 tables** need
three earlier record values but only two during the transition. Of the
729 tables, 216 allow influence at every standard, 64 always change it
and 36 are reversible given the signal. Two satisfy all three, giving
four ordered pairs under independent choice of local tables.

For the cycle, 144 of 1,296 vote, label, state and signal profiles pass
the prior gate. Switching to projected later approval with votes held
fixed admits 108 previously blocked profiles and excludes 108 previously
allowed ones. The aggregate acceptance count is unchanged. All 576
keep-or-restore combinations on accepted profiles match the intended
outcome. All local histories through depth ten replay exactly.
These are counts over labeled possibilities, with no sampling law.

## Proof and replay

[Transformation.lean](Transformation.lean) uses Lean 4.19.0 Init.

| Declarations | Scope |
| --- | --- |
| `veto`, `available`, `influence`, `no_retroactive_rule` | Prior control, dependence and missing evidence |
| `collision_iff`, `early_iff`, `early_needs_three`, `bit_suffices`, `swap_gap` | General recovery criterion, timing and separation |
| `reachable`, `independent`, `branch_step`, `restored_veto` | Joint histories and effective personal reuse |
| `memory_lower`, `memory_upper`, `any_origin` | Arbitrary depth and the origin-only comparison |
| `dialogue_allowed`, `two_way_feedback` | Changed verdicts cause subsequent changes in both directions |

Run from the repository root with Python 3.12 and the test requirements.

```sh
bash research/recursive_coevolution_ii/check.sh
```

This checks the proof and its axiom reports, regenerates [report.json](report.json)
byte for byte and runs the [regressions](../../tests/test_recursive_coevolution_ii.py).
Python supplies the census. Lean checks the mathematical claims above.
[H-9682](../../hypotheses/H-9682.yaml) · [PRE-9682](../../prereg/PRE-9682.yaml) ·
[RES-9682](../../results/RES-9682.yaml). The fixed-question dialogue and
branch implementation extend the registered design. All checks are by
the same author.

**Boundary.** The model trusts the votes, their binding to the displayed
proposal, the archive and the ability to run a chosen standard. It cannot
decide whether those controls themselves may legitimately be changed.
It does not undo experience, prove informed consent, establish flourishing
or model a person's identity. No real participants or agents were changed.
