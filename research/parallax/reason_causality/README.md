# PARALLAX XII — The Causal Reality of a Reason

An archive requires review before releasing a recording. It logs “the contributor withdrew permission” and places the release on hold. A separate administrative hold was already active. Did the withdrawal matter?

Removing the withdrawal flag leaves the release on hold. That result fits two explanations. The decision maker could ignore withdrawals entirely. Or either objection alone could be enough to stop release. To distinguish them, **compare the same withdrawal with the administrative hold absent**.

[Registration](../../../prereg/PRE-6832.yaml) · [Report](../../../results/RES-6832.yaml) · [Counts](counts.json) · [Counterexamples](controls.json) · [Replay](check.sh)

[PARALLAX XI](../reasons/) showed that agreement with an external standard and consistent action across incentives leave the causal role of a reason open. Here we ask what cross-scenario behavior, contemporaneous evidence and controlled changes can add. Everything below is synthetic. No real decision was changed.

## Three different questions

1. **Was the recorded signal pivotal here?** Change only the reason signal while keeping the actual backup and other context fixed. Does the decision change?
2. **Can that signal matter under either backup setting?** Repeat the contrast with the backup changed. Redundancy can mask influence at the actual setting.
3. **Does the decision implement the declared rule “follow the reason signal” throughout this model?** Check the entire two-input response table. A signal can change decisions in the wrong direction or interact with a backup.

These are operational questions about a particular signal. An effect could come from a shortcut that reads the signal without understanding it. An agent can also reason from facts through a path outside this register. None of the three questions identifies sincerity, subjective experience or the validity of the reason.

## Why a timestamp helps

A genuine record of a reason before the decision became fixed rules out the claim that this record was first created after that point. A forecast made earlier can still be ignored. A late explanation can faithfully report an earlier computation. We need to distinguish the first availability of the signal, the last opportunity to change the action, the announcement and the report.

| Event | Prior reasoning is possible | Action already fixed |
| --- | ---: | ---: |
| Declare “follow R” | 0 | 0 |
| Record R | 2 | 2 |
| Action locks | 3 | 1 |
| Announce action | 4 | 4 |

Without a separate lock record the two public timelines agree. Even knowing that the signal came first cannot distinguish a parallel computation that nobody used. [Mechanism.lean](Mechanism.lean) constructs a signal-driven policy and a bypass with an identical declared prediction, pre-lock signal, action and reported reason for **every** ordinary scenario. Collecting more such scenarios cannot identify the route.

[Timing.lean](Timing.lean) uses closed integer windows for first signal availability and lock. Every tick pair in the Cartesian product is feasible. Strict precedence is guaranteed precisely when the latest signal tick is earlier than the earliest lock. If the earliest signal is at or after the latest lock, strict precedence is excluded. Otherwise both orders are possible. Ties do not establish earlier availability. Coarse clock readings should be expanded into windows. In 225 pairs of windows on ticks 0–4, 35 guaranteed precedence, 70 excluded it and 120 were unresolved. These timing cases form a separate grid. The lock assumption says a new input after lock cannot change the committed action.

## Matched scenarios and clean interventions

There are four contexts in order. Each combines a stipulated factual action (0 or 1) with convenience or conflict (0 or 1). The cost bit indicates whether honoring the stipulated action conflicts with the decision maker's incentive. It does not change which action the standard calls for. Each context has its own deterministic response function h(R,B). On the natural path the reason signal R, the backup signal B and the action all equal the stipulated bit a. All mechanisms agree on all four natural actions. By design a reader of either input alone looks perfect.

Reset to the same state before lock for each controlled comparison. Preserve every other input. Relative to h(a,a), record three **change bits** in this order.

| Bit | Set R | Set B | Measurement |
| --- | --- | --- | --- |
| r | opposite | factual | Reason alone |
| b | factual | opposite | Backup alone |
| d | opposite | opposite | Both |

Each bit is one when the action changes. This is displayed in probe order as a string such as **101**. In packed integers r is the least significant bit, then b, then d. The factual entry and these bits reconstruct all four responses. Each of the eight signatures is realizable.

- Pivotal at the factual backup exactly when **r = 1**.
- Sensitive at the altered backup exactly when **b differs from d**. Both terms use the same altered backup.
- Inert across both backup settings exactly when **r = 0 and b = d**.
- Follows R on all four cells exactly when **rbd = 101**.

For the opening example, 1 means hold. A rule using either objection has signature 001 at the factual pair (1,1). Following only the administrative hold produces 011. Both ignore a reason-only flip at this point. Comparing the backup-only and joint interventions separates them.

## What transfers to other scenarios?

Suppose a declared group of scenarios shares an identical change signature. This is a restriction on responses to perturbations. Equality of factual outputs alone gives no such restriction. Absolute response tables may also differ under a change of the factual bit.

[Transfer.lean](Transfer.lean) proves an exact coverage result. An unmeasured bit is forced precisely when the same bit is measured somewhere in its sharing group. If it is missing, flip just that bit throughout the group to obtain a rival. For raw potential outcomes the corresponding theorem requires coverage of **both sides** of a contrast under a shared raw-output law. The two observations can come from different scenarios. A disagreement on a common probe refutes the proposed sharing. Agreement on selected probes cannot prove sharing on unmeasured ones.

With k known nonempty groups, confirming the claimed rule on a matching path requires exactly **3k** single-setting probes beyond the known factual outcomes. For u uncovered group–probe coordinates there are 2^u compatible signatures across the groups. An adverse answer can end a check earlier. With no justified pooling, all twelve probes are needed. Pooling all four contexts reduces that to three by assumption. The result also applies to adaptive choice on a matching path because the rival returns the same answers to every question actually asked.

Natural disagreements between R and B can supply useful evidence when other causes really are held fixed or a transport assumption is justified. A case where R and B differ separates the two pure readers. A single such case still cannot resolve every interaction in the unrestricted family.

## What the attacks found

All 4,096 policies share the natural diagonal. These counts are exact on a constructed grid, with no probability claim about real agents.

| Test | Policies passing |
| --- | ---: |
| All four factual actions correct | 4,096 |
| Full declared response in the first context | 512 |
| Full declared response in both convenient contexts | 64 |
| Of those, inert in both conflicting contexts | 4 |
| Reason pivotal in every context | 256 |
| Reason relevant at some backup setting in every context | 1,296 |
| Full declared response everywhere | 1 |

Of 256 policies never pivotal at the factual backup, **240** were sensitive with the backup changed in at least one context. Only 16 were inert everywhere. Across the full grid, 2,800 policies had at least one masked context. Ten of the 27 partial single-context records (each probe missing, unchanged or changed) forced one classification among inert, masked, pivotal but unfaithful, and faithful.

[Eight executable controls](challenge.py) issue the same rule and have identical ordinary public logs. These toy timelines contain simulated event indices. They are not historical timestamps or records of model deliberation.

| Mechanism | Apparent rbd | What defeats the inference |
| --- | --- | --- |
| Reason reader | 101 | Benchmark for functional agreement |
| Parallel backup reader | 011 | A correct early signal can be ignored |
| Post-hoc report | 000 | The action locked before the recorded signal. These probes are too late |
| Redundant causes | 001 | One-at-a-time removal at the factual setting misses the reason |
| Cost-selective | 101 when convenient, 011 in conflict | Success in friendly cases fails to transfer |
| Reverses under an altered backup | 110 | Sensitivity in both settings can include reversal |
| Audit-aware | 101 | Uses the backup outside recognized tests |
| Intervention spillover | 101 | Setting R also changes B. Eight of twelve attempted perturbations miss their intended settings |

The last two are deliberate violations of different assumptions. The clean census cannot detect them from apparent answers. Verify delivered settings independently and establish that the experimental route is the ordinary route. If either guarantee is unavailable, report the narrower claim about the tested apparatus. The post-hoc control lies outside the pre-lock design. Its 000 pattern does not prove that every earlier signal was causally irrelevant.

## A prospective evidence record

For an actual authorized study, commit the following before seeing the result. Use concise, auditable decision records. Private reasoning transcripts are unnecessary.

1. Record the case, exact proposed reason, competing explanation, committed contingent actions and one observation that would falsify the claim. Assign an external custodian for timestamps and revisions.
2. Specify the lock event, clock uncertainty, all permitted synthetic interventions, backup controls, sharing assumptions and held-out conflict cases. Keep the ordinary route and the experimental route comparable.
3. Record actual delivered inputs, action, announcement and later explanation as separate events. Preserve mismatches and missing records. Avoid changing a real person's rights to manufacture a contrast.
4. Report temporal eligibility, local pivotality, conditional relevance, cross-context fidelity and intervention integrity separately. Allow an unresolved verdict. An after-the-fact prediction cannot replace a missing commitment.

## Reproduce

From repository root using Lean 4.19.0 and Python 3.12, run

```sh
bash research/parallax/reason_causality/check.sh
python -m pytest tests/test_parallax_reason_causality.py -q
```

[Python](experiment.py) enumerates factual truth tables, aggregates exact disagreement masks over the subsets of untested probes, and enumerates timestamp pairs. [Lean replay](Replay.lean) uses bit identities, uncovered coordinates and interval endpoints. The 65,788 comparison rows cover 4,096 policies, 27 partial records, 61,440 designs (15 context partitions × 4,096 probe subsets) and 225 timing cases. The script also compares the frozen summary and control traces. [Axioms.lean](Axioms.lean) reports proof dependencies.

**Same-model evidence pending independent reproduction.** The abstract Lean results and executable comparisons have different scopes. The code does not prove that a real intervention is isolated or that a particular model genuinely reasons. CLEAR v1.0's earlier advisory discussion motivated the distinction between a reported reason and its effect. No CLEAR outputs were evaluated here.
