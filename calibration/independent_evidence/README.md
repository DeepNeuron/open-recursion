---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Independent Evidence

[Minimum coverage evidence](../coverage_evidence/) asks which observation
settles an ambiguous claim. Here the claim is a single Boolean fact. We ask
which witnesses can establish it when the dependency map is uncertain.

**One faulty domain, four sources, at most one shared pair.** Even knowing
there are at least three domains, answers alone cannot guarantee a decision.
One targeted, accurate dependency check suffices after the votes. Requiring
all dependency checks before voting has a provable cost.

[Explore the four-source example offline](explorer.html) by saving and
opening the HTML file. No data leaves the page.

## What can be known from answers alone?

A fault set lists sources that can be wrong together. Each admissible set
can include sources that give correct answers. Honest sources report the
same truth on one snapshot. Allow overlapping sets and uncertainty about
which sets describe actual dependencies. The family must cover the true
possibilities.

For a fixed committee Q, a unique truth is guaranteed for every possible
transcript exactly when

> For every two admissible fault sets F and G, including identical ones,
> at least one member of Q lies outside their union.

That member is honest under both explanations. Conversely, if the union
covers Q, have the members of F say yes and everyone else say no. This
fits false with F faulty and true with G faulty. Replaying those same
answers defeats any adaptive repetition within Q. See
[Evidence.criterion](Evidence.lean). This identifies a truth, while the
actual dependency map may remain ambiguous even under unanimity.

The smallest fixed committee hits every complement of a two-set union.
With known disjoint domains and one possible faulty domain this requires
three different domains. More generally, [Evidence.threshold](Threshold.lean)
proves that b possible faulty domains require exactly 2b+1 distinct
represented domains when any b can be faulty. If any set of at most b sources may be wrong,
the threshold is 2b+1 available sources. With unrestricted shared failures
even the whole panel can be faulty. No amount of agreement certifies a
finite number of independent domains in that model.

[panel.py](panel.py) searches for a smallest fixed committee in an explicit
finite model. Its collision method returns a pair of conflicting scenarios when a
committee is insufficient. The search is exponential and intended for
small examples. From the repository root run the following in Python.

```python
from itertools import combinations
from calibration.independent_evidence.panel import Panel

ids = tuple("ABCD")
singletons = [{x} for x in ids]
star = Panel(ids, singletons + [set(p) for p in ("AB", "AC", "AD")])
triangle = Panel(ids, singletons + [set(p) for p in ("AB", "AC", "BC")])
unknown = Panel(ids, combinations(ids, 2))
print(star.minimum())      # ('B', 'C', 'D')
print(triangle.minimum())  # ('A', 'B', 'C', 'D')
print(unknown.minimum())   # None
print(unknown.decide(dict(A=True, B=True, C=False, D=False)))  # unresolved
```

The first two models have three possible links each, but need different
committees. Each model also permits individual faults. The third includes
all singleton faults implicitly. A partial report is judged against all
compatible worlds. Missing answers contribute nothing. If neither truth
fits, the result is `inconsistent`. If both fit, it is `unresolved`.

## Which dependency should we check?

Specialize to A, B, C, D. Either all four are separate or exactly one
unordered pair shares a fault domain. At most one domain can be faulty.
Its members can give different answers. Votes and links refer to one
fixed snapshot. A vote asks one source for the Boolean fact. An audit
asks whether two named sources share the domain. Each action costs one.
At most e audit replies can be arbitrarily wrong across the entire run,
including repeats. This is a distinct guarantee about the audit channel.

Suppose A and B say yes while C and D say no.

| Actual truth | Faulty pair | Do A and B share a domain? |
| --- | --- | --- |
| False | AB | Yes |
| True | CD | No |

Three matching votes already decide the fact. In a tie the two wrong votes
must come from the unique shared pair. Ask about one voting bloc. A link
means that bloc is wrong. With e possible audit errors, 2e+1 answers to
that question suffice by majority. An early stop at e+1 identical audit
answers is safe. The Lean witness always uses the full allowance, including
on easy paths, to simplify the proof of the worst case.

| Allowed audit errors | Adaptive optimum | All audits first | Extra actions |
| ---: | ---: | ---: | ---: |
| 0 | 5 | 6 | 1 |
| 1 | 7 | 10 | 3 |
| 2 | 9 | 14 | 5 |
| e | 2e + 5 | 4e + 6 | 2e + 1 |

The comparison allows arbitrary adaptive questions within each permitted
phase. The upfront strategy needs only a safe triple. Check AB, AC, BC
until a link is confirmed or all three are excluded. After a confirmed
link, exclude one endpoint. Otherwise choose ABC. Take a majority on the
selected triple. Each comparison stops at e+1 identical replies. Across
three tests there are at most 3(e+1) correct replies and e errors.

### Why cheaper strategies fail

- [Evidence](Evidence.lean) defines legal worlds and plans. Two opposite
  truths with identical votes and remaining audit budgets r and s require
  at least r+s+1 actions. Adversarial replies can spend one budget unit at
  a time. A third world sharing the first link and the second truth forces
  an additional vote. The proofs are `duel` and `triangle`.
- [Prefix](Prefix.lean) and [Lower](Lower.lean) initially answer audits
  negatively and give opposite votes to the first two distinct IDs.
  Of the three possible two-versus-two splits, two separate those IDs.
  After at most 2e+1 negative audits one such split has received at most e
  questions across its two sides. On the next vote, select the side
  containing that voter. It could be the faulty pair, the opposite pair
  could be faulty, or only the lone dissenter could be wrong with the same
  link as the first world. The three-world bound applies. If audits came
  first for 2e+2 actions, a possible layout still needs three votes.
- [Upper](Upper.lean) proves `Evidence.optimum` for every natural e.
  [Order](Order.lean) shows that after 3e+2 initial negative audits some
  split has at most e questions. At least e+1 more audits can be forced
  before votes may start, followed by at least three votes. [Race](Race.lean)
  and [Upfront](Upfront.lean) construct the matching strategy and prove
  `Evidence.upfront_optimum`.

The lower bounds use fixed votes, a restriction on the adversary. The
upper strategies never ask the same source twice, so the bounds also
hold if faulty sources may change later votes. The proofs cover deterministic
trees with unit costs. They do not estimate probabilities or discover real
shared causes. A shared service that can corrupt every audit, a second
faulty domain, a second linked pair or an incomplete scenario family can
invalidate the conclusions. For example, if AB and CD both share domains,
the same tied transcript and the same audit answers can support either truth.

## Reproduce

From this directory with Lean 4.19.0 (Std) and Python 3.10+ with pytest

```sh
sh verify.sh
python -m pytest -q ../../tests/test_independent_evidence.py
```

[The Python tests](../../tests/test_independent_evidence.py) enumerate all
64 families of possible links with singleton faults, all 16 committees
and all 81 partial vote vectors per family. They separately search adaptive
trees over 82 complete profiles for e = 0 and 1 in both orderings. Further
checks inject errors in the tie-break and the upfront policy. On ties,
e+1 flipped replies in a 2e+1 vote audit majority reverse the conclusion.
This is an author-run cross-check. Lean verifies the mathematics. Python
and the interactive demo are separate implementations. No production
system or real source independence was tested.
