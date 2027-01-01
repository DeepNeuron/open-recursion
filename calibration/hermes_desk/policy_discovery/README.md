# The Geometry of Policy Discovery

Can a reviewer learn what gets left out when the report contains only
an aggregate count? Yes, for a fixed selection rule and controlled probes.
The cost depends on how much structure the reviewer assumes.

[PR #475](https://github.com/DeepNeuron/open-recursion/pull/475) compared
two named timeout policies. Here the learner receives no policy names,
omitted IDs or per-row outcomes. It reconstructs a table of choices, then
tests whether one ranking explains it. This is an offline synthetic
experiment motivated by [Hermes #96704](https://github.com/NousResearch/hermes-agent/issues/96704).

## A prediction that fails

A menu is the set of evidence types present in a test, one row per type.
Every two-type test agrees with the order A, B, C, D, earlier omitted first.
That order accounts for all six tests. There are still **324** possible
fixed rules, only one of which follows that order on every menu.

| Query | Omit A on ABCD | Omit D on ABCD |
| --- | ---: | ---: |
| Every pair, choosing earlier first | same | same |
| ABCD, mark A and B | 1 of 3 retained rows marked | 2 of 3 retained rows marked |
| ABCD, mark A, B and C | 2 of 3 | 3 of 3 |

The second row reverses the retained majority. The third has a positive
majority under **every** compatible rule. So a reviewer can sometimes
answer the decision question even while the policy remains unknown.
The 324 count follows from four unresolved triples and one four-way
choice, giving 3⁴ × 4 independent completions.

## Observation and inference

For each of the 11 menus of sizes 2–4, a deterministic selector omits one
ID. The learner knows which rows were assigned and chooses a subset to
mark. It receives just the number of marked rows retained. Subtracting
that number from the assigned marker count reveals whether the omitted ID
was marked. One submission to one menu counts as one probe. Repeated probes
cost again. No noise, order effects, policy changes or cross-menu queries.

For each observation intersect that menu's candidates with the marked
set if one marker was lost, or its complement otherwise. Flag impossible
reports and empty intersections. Every surviving local choice extends to
a full explanation if the log is consistent, because unrestricted menus
are independent. This is the exact set of possible rules, without a prior.
`infer` and `signs` expose the choices and possible majority signs.

## Sharp worst-case costs

| Task | Worst case | What the answer warrants |
| --- | ---: | --- |
| Identify a promised priority | 5 | An order conditional on the promise |
| Decide whether any strict priority fits the whole table | 11 | Yes or no, even for arbitrary tables |
| Recover every choice without assuming priority | 16 | An exact policy on the 11 menus |

These are deterministic, zero-error adaptive costs. A probe is binary
under the single-omission model. [Lean](Discovery.lean) proves all three
lower bounds. [Python](discovery.py) supplies matching strategies, checked
exhaustively in [the tests](../../../tests/test_policy_discovery.py).

**Five.** The 24 rankings need 24 different terminal answers. Four bits
give at most 16. The learner sorts four types with the comparison sequence
12, 34, 13, 24, 23, where indices refer to current positions.

**Eleven.** Ask every pair. If the pair choices form a ranking, use one
singleton probe per larger menu to test the predicted omission. A conflict
refutes priority. The tempting lower bound that every positive certificate
must inspect every menu is false. Swapping the last two types changes just
their mutual pair, preserving priority.

Instead, consider the first question. If it asks about a pair, choose a
ranking putting that pair last. If it asks about a larger menu, two IDs
share a marker bit. Put one first and consider substituting the other on
that menu. After the first answer there is a priority table and ten
non-priority neighbors, each differing from it on just one distinct menu.
All share that answer. The positive path must touch each of those ten
menus afterward. Lean checks the finite witnesses by kernel reduction and
proves the decision-tree bound. Python separately checks all 72 first probes,
including constant markers. The independent check tests contraction. A
selected ID must remain selected in every smaller menu containing it.
A three-cycle would leave its triple without a possible selection, and
transitive pair choices force the first-ranked ID on every larger menu.

**Sixteen.** Each cell with 2, 3 or 4 remaining choices contributes 1, 2
or 2 units of worst-case work. A binary probe touches one cell. An adversary
retaining its larger side decreases the sum by at most one. Exact recovery
forces singleton cells. Initially the sum is 6 × 1 + 4 × 2 + 2 = 16.
The unrestricted learner first asks all pairs. It tests singleton predictions
on triples while a ranking remains viable, resolving a miss with one more
bit. Once priority fails it bisects the remaining candidates. It tests a
singleton on the four-way menu only after four successful triple predictions,
so a miss there still fits the budget. All 24 genuine priority tables finish
in 11 probes.

## Attempts to break it

* **Passive observation.** Mark every row in every menu. All 20,736 tables
  give the same reports. Repetition cannot distinguish them.
* **False extrapolation.** Exactly 7,752 tables have transitive pair choices
  yet violate priority elsewhere. These are enumeration counts, with no
  prevalence claim.
* **Marker dependence.** A reactive selector copies the A-first rule on the
  entire adaptive path. Only for ABCD with markers AB does it omit D instead
  of A. The learner predicts one retained marker, observes two and rejects
  the combined transcript. The successful initial audit did not establish
  independence. An arbitrary reactive selector can reserve a deviation for
  an untested input. A contradiction alone does not identify its cause.

### Exploratory extension after registration

[Subsets](subsets.py) removes the assumption of one omission. Any fixed
subset may pass, even none. The answer is now an integer count and can
carry more than one bit. For ABCD let a,b,c,d be the retention bits. Ask
for counts on AB, BC and ACD. Their sum is 2(a+b+c)+d. The remainder
modulo two gives d and integer division gives a+b+c. Subtract BC and AB
to get a and c, then recover b. Lean checks this identity.

A separate exhaustive search over adaptive query partitions gives costs
2, 3 and 3 on menus of sizes 2, 3 and 4. The product has 2²⁸ tables.
The test checks each local subset and composes the results. It does not
enumerate 2²⁸ tables. With one menu per probe, local costs add to 27.
For the lower bound, each local minimax depth decreases by at most one on
a worst child, leaving other menus unchanged. Marker independence still
matters.

## Reproduce

From the repository root with Lean 4.19.0 Std, Python 3.12 and pytest:

```sh
d=calibration/hermes_desk/policy_discovery
bash "$d/check.sh"
python "$d/discovery.py"
python "$d/subsets.py"
```

The tests recompute [report.json](report.json), check the count-only
interface and compare direct reconstruction with enumeration on the pair
example. Lean models menu-local positions, starting at zero. The ordered
menus match Python. Lean verifies the exact projection theorem, lower
bounds, finite witness coverage and subset decoder arithmetic. Python
checks the strategy implementations. No claim of formal verification of
the Python runtime or a live model's ability to invent these experiments.

H-9675 / PRE-9675 / RES-9675. Same-author checks. The code is standalone
and does not require PR #475 to be merged.
