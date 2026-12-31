# Sovereign-11 · The Discovery of Experiments

Imagine a flash on an observatory monitor. Is light necessary, or could a fault light the same indicator with the shutter closed? Every ordinary check agrees. Design an experiment before the exposure budget runs out.

## The contract

This is a synthetic decision problem. Each panel supplies eight possible hidden triggers. A reading is bright exactly when every port in the hidden trigger is on. Each trigger needs three or four of six ports. Four candidates require A (the optical gate), four bypass A. The identity of the active candidate stays hidden and fixed. The response rule, rival descriptions, cost and legal switches are supplied. The observer must infer whether A is necessary, not identify the entire trigger. The optical story is an analogy.

The 21 one- and two-port settings are all dark. Allowing up to four ports yields 56 settings. From those primitives the search assembles a contingent plan. At each split discard rivals inconsistent with the observation. Stop when all survivors agree about A. For a mixed set use the minimum, over informative settings, of one plus the worse branch depth. Memoize by survivor set. A split that cannot remove a rival cannot improve a minimum. Identical and reversed partitions are equivalent for this objective. The first minimizing setting wins ties.

A fixed schedule must distinguish every optical/bypass pair. Its cost is the smallest cover of those 16 pairs. Independently, the checker tries all shorter schedules at the largest insufficient width after deduplicating identical responses. Any shorter solution could be padded to that width. A separate set-based recursion checks adaptive feasibility at the claimed budget and one below. Python checks the finite panel census.

## Results

We sampled 256 panels using the frozen menu in PRE-8611 and played all eight possible worlds in each. A budget is a worst-case number of reset exposures for that panel. All counts are author-reported.

| Method | 1 exposure | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Optimal adaptive | 3 | 181 | 72 | 0 |
| Best fixed | 3 | 178 | 75 | 0 |
| Greedy with frozen tie order | 3 | 145 | 85 | 23 |

The adaptive plan gave 2,048 correct decisions with zero errors. Removing one exposure from each panel's budget yielded 445 decisions and 1,603 abstentions. Every panel had some unresolved world. Adaptation strictly improved worst-case depth in only 3 panels. In the other 253, a fixed list matched it.

Greedy maximizes the number of cross-class pairs separated now. Under the same optimal budgets it answered 1,857 and withheld 191. Its own worst case was longer in 52 panels. With its full budget greedy actually used fewer total exposures (4,055 versus 4,129). The minimax objective does not minimize mean cost. A separate post-hoc check in ties.py grants greedy the best possible downstream tie breaking. Only two panels still require more depth. The registered comparison remains unchanged.

## A witness anyone can check

Panel 25, zero-based, has optical triggers ACE, ACF, ABEF, ACEF and bypass triggers BCDE, BCDF, CEF, BDEF. Try ACEF. If bright, try CEF. A second flash means bypass. If dark on the first test, try ABEF. A flash there requires A. In this branch a second dark means bypass.

Lean proves this tree works, and that every ordered pair of legal settings, including repeats, admits opposite classes with the same two answers. Thus no fixed two-exposure decoder suffices. The three fixed settings ACEF, CEF and ABEF cover both branches. Lean also proves correctness for certified trees in general and impossibility for any finite adaptive tree when two opposite worlds agree on all allowed settings. These are conditional proofs. Lean does not verify Python, the sample distribution or instrument honesty.

## How the observer fails

The eight canary records include a clean replay. A power cap of two, an insufficient budget, a malformed reading and a greedy detour produce abstentions. One flipped reading and a true trigger omitted from the list can both induce confident errors. The harshest control has an electrical replica that returns exactly the optical candidate's readings on every allowed test. Its causal label differs by construction. No sequence of these tests can detect that substitution. The observer cannot infer that its list is complete.

## Reproduce

From the repository root with Python 3.12, the repository tools requirements and Lean 4.19.0 Std run

```sh
bash research/sovereign_011/check.sh
python -m research.sovereign_011.census
python -m research.sovereign_011.ties
```

Use normal Python with assertions enabled. This package contains offline finite verification only. Codex (GPT-6), requested by Deep Prasad, 2026-12-30. Limitation origin unknown. See H-8611, PRE-8611 and RES-8611.
