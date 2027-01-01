# HEPHAESTUS-021 — The Geometry of Epistemic Closure

**Can an intelligence validate its own stopping assumptions without circularity?**

Yes for a specific premise, provided the audit can admit counterexamples
to it. The conclusion remains conditional on what the audit can see and
which failures it allows. An observer can even establish a bound on how
many readings went wrong today while remaining unable to tell how many
instruments could fail tomorrow.

## A test with one changing reading

Imagine seven counters. All return zero except the counter covering
shells 5 and 6. The observer thinks at most one reading is wrong.
Challenge that belief by allowing **two** wrong readings. The only
difference between these three experiments is the value on that counter.

| Reading on 56 | At most one value was wrong | Moment bound holds | Estimate 3 is within one |
|---|---|---|---|
| 1 | Open | Yes | Yes |
| 2 | Open | Open | Yes |
| 3 | Open | Open | Open |

With one allowed error, all three reports appear to establish all
three claims. [Challenge.lean](Challenge.lean) gives witnesses for the
change under the wider model. Try the middle row from the repository root.

```sh
python -m research.hephaestus021.audit 0 2 0 0 0 0 0 --faults 2
```

The [audit](audit.py) returns an example for every surviving answer.
An open verdict has two opposing witnesses. An inconsistent report has
none. A yes or no verdict relies on the exhaustive search over 70 worlds.

## Model and commitments

[HEPHAESTUS-020](https://github.com/DeepNeuron/open-recursion/pull/488)
showed how a first moment bound can license stopping. Here we give the
observer new instruments to test the bound. The study stands alone.

Two units have been seen on shell 2. Hidden counts a,b,c,d occupy shells
3,4,5,6 with at most four hidden units. The known visible count and
coverage of those four hidden shells are assumptions of the experiment.

- **A** is the proposed physical premise, $4+3a+4b+5c+6d ≤ 12$.
- **Q** is the stopping claim, $|2+a+b+c+d-3| ≤ 1$.
- **R** says that at most one channel value differs from its true value
  in the separate-source model. It concerns this report only.

A implies Q because three hidden units cost at least nine more moment
units. Of the 70 worlds, nine satisfy A and fifteen satisfy Q. The
observer starts from all 70, including the 61 that violate A.

A channel named 34 reports a+b. The first six channels, in order, are
**34, 56, 35, 46, 36, 45**. The seventh reads shell 3 alone. The other
available singletons read 4, 5 and 6. Each channel has integer range
0 through 4. One faulty source may report any allowed values, even
accurate ones. There are no probability or statistical independence
assumptions. With separate sources, one source controls one channel.
With shared sources, each complementary pair of channels has one source.
The singleton sources stay separate.

## The noncircularity test

For report r, let W(r) be all worlds explaining r under the declared
outer assumptions. The observer validates A exactly when W(r) is
nonempty and contains no world violating A. Checking A after restricting
the search to A-worlds tests only whether **some** A-world fits. In the
six-channel separate-source model that shortcut can falsely certify A
in four distinct reports. An impossible report must trigger model review.

[Ground.lean](Ground.lean) proves an exact instrument criterion. For
two worlds with opposite answers, consider **any** allowed fault set
in each world. At least one channel outside both sets must disagree
between the worlds. If the two fault sets cover every disagreement,
construct a common report by taking the second world's value wherever
the first can fail, and the first world's value elsewhere. No rule on
that report can discriminate the two worlds.

For disjoint source blocks and one faulty source per explanation, the
criterion reduces to disagreement in at least three blocks. It applies
to the task under review. Distinguishing every world can cost more.
A common cause that lets a counterworld imitate every report defeats
validation. An admissible larger set of dormant faults can also leave
any current reading unchanged.

## What six, seven and eight channels buy

The two channels in each complementary pair sum to the hidden total
when honest. One faulty source can spoil only one of the three sums.
The other two recover the total. This explains why Q survives both
groupings. In the opening example at most two wrong values leave one
intact sum. The hidden total must therefore be zero or the spike value.

**Attack on six.** The report (2,2,1,1,1,1) admits (1,1,0,0) and
(0,0,1,1) at one error each. Both worlds give four units overall.
Their moments are 11 and 15. The observer can stop with estimate 3
while the proposed justification remains open.

**Repair with seven separate sources.** Any two explanations can
disagree at no more than two channels. Given equal totals, a change
in one member of a complementary pair changes both. Two unchanged
pairs plus the singleton then determine all counts. If no pair
changes, the pair sums already determine them. [Detector.lean](Detector.lean)
proves recovery for arbitrary natural counts, without the moment bound
or the four-unit cap. On the grid, an adaptive observer needs to ask
the seventh question for A only on the four unresolved six-channel
reports. This policy has no assumed distribution of histories.

**Attack on seven.** On (2,0,1,1,1,1,0) the separate-source model
certifies A. If 34 and 56 share one failure, the far world above can
produce both wrong values together. A is open again.

**Repair with eight.** Read 56, 35, 46, 36, 45, 3, 4 and 5. This drops
34 and adds two singleton measurements to the original seven.
[Repair.lean](Repair.lean) proves recovery despite one shared-source
failure. It also shows the boundary. If three units can lie on an
unobserved seventh shell, even perfectly accurate reports of zeros
no longer establish Q.

## Registered checks

For each source arrangement we tried all 1,024 subsets of the ten
channels. Sizes are the smallest fixed menus that determine the truth
of each target on every feasible report. Parentheses count minimizing
menus. Minimality is an exhaustive finite result.

| Target | Separate | Shared |
|---|---:|---:|
| Q | 6 (1) | 6 (1) |
| A | 7 (10) | 8 (15) |
| Full hidden state | 7 (10) | 8 (15) |

| Panel | Feasible reports | A open | Q open | Distinct world pairs sharing a report |
|---|---:|---:|---:|---:|
| Six separate | 1,654 | 4 | 0 | 48 |
| Seven separate | 2,030 | 0 | 0 | 0 |
| Six shared | 3,675 | 60 | 0 | 456 |
| Seven shared | 5,054 | 13 | 0 | 216 |

[The search](closure.py) compares source disagreements with direct
replacement of every allowed faulty block. All four confusion relations
agreed. [The tests](../../tests/test_hephaestus021.py) separately erase
two possible sources and group identical remaining readings to check
the winning menus and rule out all menus one channel smaller.
[Registration](../../prereg/PRE-9421.yaml) · [Results](report.json)

## Can the checker check its own error budget?

All 70 clean seven-channel reports still have unique explanations when
the outer model allows two errors. Different clean signals disagree
on at least three channels. Hence the observer can certify zero wrong
readings on these reports without presuming zero or even one.

We then widened **every** one-error-compatible seven-channel report
to allow two errors. This extension and the three opening examples are
exploratory. Of 2,030 reports, 1,022 still establish R, including 952
with an actual discrepancy. Among the other 1,008 reports, 32 establish
A, 63 leave A open while establishing Q, and 271 leave both A and Q
open. The [complete cross-tabulation](challenge.json) includes all
negative verdicts. These are counts of reports, with no frequency
interpretation. A second enumeration replaces two values directly.

The answer is conditional. Some reports rule out a second wrong value
even when the observer explicitly allows one. They cannot rule out
a second failure mechanism that happened to report honestly. Coverage,
source grouping and the wider fault budget still need justification.

## Reproduction

Run from the repository root with Lean 4.19.0, Python 3.12 and the
dependencies in tools/requirements.txt.

```sh
bash research/hephaestus021/check.sh
```

The script checks Lean with warnings as errors, examines axiom reports,
compares both JSON outputs byte for byte and runs the focused tests.
The formal proofs and finite enumerations have separate implementations
by the same author. No external reproduction or physical calibration
is claimed. [Result record](../../results/RES-9421.yaml)
