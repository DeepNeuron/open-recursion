# PARALLAX XVII — The Resurrection of a Forgotten Value

*Could a future civilization recover what we valued from the futures we repeatedly prevented?*

A future archaeologist finds an old car with a painstakingly restored engine.
They also find a city that dismantled its last combustion bus while the engine
still worked. Both histories can leave fossil carbon, roads and engine parts.
Which comparison did the restorer face? Which comparison did the city face?
Whose preference would the archaeologist be reporting?

[XVI](../resurrection/) showed how an interaction can reveal a use even when
the maker's purpose is lost. Here we ask what remains when a society leaves
many traces of use, repairs, refusal and substitution. **A trace can establish
an activity without establishing a preference for it.** A documented choice
between real alternatives can reveal a priority even when the rejected future
never occurred.

## What a future observer should look for

The examples are hypothetical reconstructions. The linked sources ground
the types of traces, not the proposed interpretations or the synthetic counts.

| Question | What might survive | Rival history with the same trace | A more discriminating comparison |
|---|---|---|---|
| Did people value combustion itself? | Atmospheric carbon, isotope shifts, refinery and engine remains | People valued mobility under a transport system that left them no workable alternative. Other sectors also burned fuel. | Follow the same operators after credible substitutes arrived. Match route, range, price, refuelling access, reliability and rules. Did they pay to retain combustion or pay to remove it? |
| Did the wearer value body art? | Pigment, patterned marks, worn implements | A compulsory identifier and chosen ornament may leave similar marks. The craftsperson and wearer may disagree. | Look for wearer-controlled renewal, concealment or removal when sanctions lapse and all options are accessible. A preference for a mark could still reflect affiliation or remembrance. |
| Did consumers value new devices? | Dense layers of discarded electronics | Failed batteries, software support ending, or unavailable repairs could force replacement. A dump may aggregate distant users. | Compare the same users' paid repairs and upgrades when repair, continued support and replacement are actually available. Separate user, manufacturer and buyer. |
| Did someone value making music? | Carved wood, string anchors, wear and patches | A ceremonial object, display copy or signaling device could share that form. | A concealed repair restores tension and pitch while leaving appearance unchanged. Check repeated retuning, playable replicas and performance contexts. Sound production alone leaves aesthetic enjoyment, ritual and signaling open. |

For the last case, also look in the other direction. A community that
repeatedly **prevented silence** by replacing perishable strings could leave
fewer instrument bodies than one that accumulated untouched display pieces.
The hypothesis needs evidence of upkeep opportunities, comparable failure
rates and who paid. A missing layer of objects alone cannot certify a veto.

Background reading includes [NOAA on atmospheric source mixing](https://gml.noaa.gov/outreach/isotopes/mixing.html),
[IPCC on sectoral emissions](https://www.ipcc.ch/report/ar6/wg3/chapter/chapter-2/),
[experimental tattoo-tool wear and residues](https://www.sciencedirect.com/science/article/pii/S2352409X16301985),
[ITU and UNITAR on e-waste](https://www.itu.int/en/ITU-D/Environment/Pages/Publications/The-Global-E-waste-Monitor-2024.aspx)
and [the Met's partially restored wooden lyre](https://www.metmuseum.org/art/collection/search/546960).
The wooden frame and perishable strings are different evidence channels.

## From a residue to one defensible comparison

Let X have a focal feature and Y lack it. [Traces.lean](Traces.lean)
and [controls.py](controls.py) make the inferential steps explicit.

1. A trace appears if use survives or something else mimics it. Absence can
   mean nonuse or loss. Establish activity with independent context.
2. Establish the actor, a serious opportunity to choose either option,
   freedom to select, relevant knowledge, and a strict, stable choice rule.
   A verified choice of Y can be just as informative as a choice of X.
3. Even a voluntary choice identifies priority over the **whole package**.
   To isolate a feature, hold the other relevant differences fixed or
   independently bound their effect. Otherwise a dominant advantage can
   reverse the comparison. Do not turn willingness to accept a side effect
   into a claim that the side effect was desired.
4. Keep each actor and period separate unless a common decision rule is
   justified. Establish who is missing before making a population claim.

The Boolean control has 216 parameter assignments. It models a binary
preference, three feasible menus, three mandate states, three possible
dominant bundled advantages and two flags for preservation and mimicry.
The actor takes the only option in a singleton menu. With both available,
a mandate overrides a bundled advantage, which overrides the feature.
These are counterexamples and sufficient assumptions within a deliberately
simple model. They do not exhaust real reasons. An uncertain comparison
can be omitted. Ties, coercion and preference changes require separate
treatment. Nothing here confers moral approval.

## Which priorities survive uncertain records?

Use strict revealed comparisons, with arrows pointing from chosen to
rejected bundles. See [the Stanford overview of revealed preference](https://plato.stanford.edu/entries/preferences/revealed-preference.html)
for context. We explicitly assume strict comparisons here. An ordinary
choice with indifference would justify a weaker constraint.

One archive, school, law or copying tradition may account for many apparent
witnesses. Group by shared possible failure. A permitted deletion removes
all comparisons supported solely by the excluded groups. The theorem
accepts any family of permitted deletions. A numerical budget is one
special case. There are no probabilities or weights on motives.

**Recovery criterion.** A strict preference X over Y is forced exactly when

- at least one permitted deletion leaves an acyclic comparison graph, and
- in every such acyclic remainder, a directed path goes from X to Y.

A cycle rules out that particular remainder. If none is coherent, report
**inconsistent**, never a forced priority. If both directions are possible,
report **ambiguous**. These outcomes call for different next observations.

[Recovery.lean](Recovery.lean) proves the criterion for arbitrary strict
partial orders. Any such order containing the evidence contains its paths.
If a remainder is acyclic, its nonempty paths already form a strict order.
For distinct X and Y, if X cannot reach Y then Y can be placed above X.
The proof constructs this extension, adding every necessary chain through
the new comparison. On a finite graph a topological ordering completes it
to a strict total ranking. The finite replay checks both directions against
all linear orders. The kernel proof does not assume a finite vertex set or
a total ranking. Enlarging the budget cannot reverse an already forced
priority. It can restore consistency or destroy identification.

### An attack on counting witnesses

Take the following five comparisons. Letters in parentheses identify
the failure group.

| X over A | A over Y | X over B | B over Y | A over B |
|---|---|---|---|---|
| g | h | h | k | g |

The three paths have supports {g,h}, {h,k} and {g,k}. Every pair shares a
source. Removing any one source still leaves a path. Removing two can break
all three. In contrast, 1,000 copies of a single ledger can fail together.
If all three groups secretly share one authority, treat that common failure
as possible. Robustness is conditional on the grouping.

## Exhaustive archive test

For the ordered list XA, XB, XY, AB, AY, BY, each entry can be absent
(0), forward from groups g,h,k (1,2,3), or reversed (4,5,6). This gives
117,649 synthetic archives. Each pair has at most one listed source in the
census. The general theorem also allows duplicate support.

| Maximum discarded groups | X forced | Y forced | Ambiguous | Inconsistent |
|---:|---:|---:|---:|---:|
| 0 | 29,055 | 29,055 | 5,377 | 54,162 |
| 1 | 12,096 | 12,096 | 93,457 | 0 |
| 2 | 42 | 42 | 117,565 | 0 |

The counts describe a combinatorial panel, not frequencies in human history.
For example, on allowing one deletion, 4,998 archives retain a previously
forced X and 7,098 previously inconsistent ones now force X. No direction
flips. The absence of unresolved cycles at budget one is specific to this
panel. Among six edges split over three sources, one deletion always suffices
here as checked by enumeration. This is not a general graph claim.

At budget two the exhaustive test found a simple pattern. The direct
edge and both two-step routes must agree and each route must have its own
distinct source, with the two edges of each indirect route from the same
source. The A versus B comparison is free. That gives 3! × 7 = 42 per
direction. The check is executable, separate from the general proof.

## The civilization is not a single chooser

Actor 1 ranks Y above X above A. Actor 2 ranks A above Y above X. Pool
only the comparisons X over A and A over Y. The apparent X over Y priority
is **opposed by both actors**. Collecting more copies of those comparisons
does nothing to fix the attribution error.

### Supplementary question after the registered census

Can a majority be known while every individual's preference remains open?
Suppose three complete archives of the same three people agree that two
favored X and disagree on who favored Y.

| Archive | Person 1 | Person 2 | Person 3 |
|---|---|---|---|
| g | Y | X | X |
| h | X | Y | X |
| k | X | X | Y |

If at least one archive is correct as a whole, exactly two favored X.
No named person's vote is determined. Another missing person who favored
Y would erase the strict majority. The argument requires a defined roster,
a shared question, known coverage and a common source failure model.

For each coherent common deletion, classify each person as X only, Y only
or either. Assume no extra cross-person constraints within this scenario.
The possible X counts are every integer from the number forced X through
the number who can favor X. Each unobserved member extends the upper endpoint
by one. Take the **union** across scenarios. Do not vary which archive is
unreliable separately for each person. Two surviving alternatives XX and
YY permit zero or two votes for X but never one.

[Cohort.lean](Cohort.lean) proves the interval, missing-member, gap and
three-person claims. [cohorts.py](cohorts.py) compares interval unions
to direct ballot enumeration for every 3 by 3 report matrix with X, Y
or blank in each cell. Of 19,683 panels at budget two, 96 fix the majority
direction without fixing a single individual. Twelve of those fix the exact
count. There are 330 panels with gaps. This extension was added after the
original design and is reported separately.

## Reproduction

[H-6837](../../../hypotheses/H-6837.yaml) · [PRE-6837](../../../prereg/PRE-6837.yaml) ·
[RES-6837](../../../results/RES-6837.yaml). Use Lean 4.19.0 Std and Python
3.12 from the repository root.

```sh
bash research/parallax/value_traces/check.sh
python -m pytest tests/test_parallax_value_traces.py -q
```

[orders.py](orders.py) minimizes the number of distinct violated groups
over all 24 rankings in each direction. [Replay.lean](Replay.lean) deletes
groups and computes reachability, rejecting cycles. It tabulates 729
unlabeled directed graphs before evaluating source assignments. Each row
contains the archive, two minimum deletion costs and three verdicts.
The symbols X, Y, ? and ! denote the four table columns. The byte comparison
covers all rows and 352,947 budget decisions. [Axioms](Axioms.lean)
reports dependencies of 20 checked results. The programs and empirical
premises are outside the kernel proofs.

**Same-model evidence pending independent reproduction.** The two algorithms
share an author. CLEAR v1.0 provided earlier advisory context for this series.
No empirical population estimates, training, live decisions or governance changes.
