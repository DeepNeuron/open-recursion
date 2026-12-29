# PARALLAX — The Geometry of Self-Revision

Can an agent get closer to the truth while temporarily breaking its own
consistency rules, without giving up a single fact it got right?

**Yes, for a fully specified binary report.** Sometimes every immediate
answer that accepts the evidence and preserves prior truths must break a
rule. Even when the truth becomes known, the number of fields that can
change together may prevent an entirely coherent repair.

[Hypothesis](../../../hypotheses/H-6984.yaml) ·
[Registration before enumeration](https://github.com/DeepNeuron/open-recursion/commit/76f2efe26030a1c4a6cf6150766d53e5322f81ee) ·
[Author report](../../../results/RES-6984.yaml)

## The switch that stayed right

Two switches each have two readouts, AB and CD. A fifth field Z says
whether the switches differ. Check A=B, C=D and Z=(A≠C). Count one
violation per failed check. The agent's initial report 00000 is perfectly
coherent. A trusted inspection finds A=1. Only two worlds remain.

| Possible reality | Meaning | Errors before | Errors after reporting 11000 | After inspecting C |
|---|---|---:|---:|---|
| 11001 | Left on, right off | 3 | 1 | Set Z to 1 |
| 11110 | Both on | 4 | 2 | Set C and D to 1 |

The agent can correct A and B immediately. It keeps C, D and Z because
each is still right in at least one possible world. The resulting 11000
breaks the disagreement rule. Choosing Z=1 would restore coherence but
destroy a true statement if both switches are on. Choosing C=D=1 instead
would destroy two true statements if only the left switch is on.

After C is inspected, either branch finishes with zero errors and zero
violations. Each step fixes at least one error. No step spoils a correct
bit. The first report is the same in both worlds and uses no future reading.
It is the unique safe answer accepting A with at most one violation.
The other safe answer, 10000, breaks two rules.

## Which corrections are safe?

For any fixed prior, express each world by the set of bits where it differs
from the prior. Let F be the **nonempty** family of all coherent worlds
consistent with the observations. Assume the actual world belongs to F.
Let K be the intersection of these change sets.

* A change set S preserves every previously correct bit in every surviving
  world exactly when S is contained in K. For each bit outside K there
  is a witness world where changing it would lose a truth.
* Every safe S eliminates exactly |S| errors in every world. K is therefore
  the unique largest safe correction. It accepts each observed bit.
* A coherent answer accepting the observations must itself belong to F.
  It contains K, and safety requires it to be contained in K. **Such an
  answer exists exactly when K belongs to F.** This is a least member
  under inclusion. Choosing a minimum-size member can fail even when it
  is the unique shortest edit, as with 11001 above.
* Further truthful observations shrink F, so K can only grow. Once one
  world remains, K equals its entire change set. Repeated observations
  can yield no progress if they force no new bit.

Geometrically, the safe reports form a face of the Boolean cube between
the prior and K. Its far corner is the only possible intersection with F.
Three bits already suffice for failure. With prior 000 and surviving worlds
101 and 110, the far corner is 100.

## A second obstruction after learning the truth

Suppose the agent now knows the target and must rewrite the original
report in steps of at most b bit changes. Minimize the largest number of
simultaneously violated checks along the route. This **separate** experiment
allows any edit order. It has no immediate first-reading requirement.

| Target and path condition | b=1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Left only, all four conditions | 1 | 1 | 0 | 0 | 0 |
| Both on, keep correct bits | 1 | 1 | 1 | 0 | 0 |
| Both on, allow temporary losses | 1 | 1 | 0 | 0 | 0 |

For both targets we compare strict accuracy improvement at every step
against arbitrary walks. With strict improvement, preservation covers every
currently right bit. For walks it covers only initially right bits. Both
pairs give the same minima. The [report](report.json) records all 40 cells.

For 11110 the initially correct Z must stay zero. Coherent states with
Z=0 are just 00000 and 11110, four edits apart. Hence even a walk with
unlimited stalls and regressions cannot cross coherently at b=3.
The route through 11000 attains peak one at b=2. The symmetric intermediate
00110 ties once both readings are known. At b=1 a route via 01000, 11000
and 11100 suffices.

Remove preservation at b=3 and a perfectly coherent shortcut appears.
Going through 11001 lowers errors from four to three to zero, but gets
Z wrong along the way. The symmetric shortcut through 00111 ties it.
Endpoint checks and strictly improving accuracy both miss that loss.

## Attempts to break the conclusion

| Change to the test | Consequence |
|---|---|
| Accept A but report 10110 when only the left switch is on | One violation, just like 11000. Errors rise from three to four instead of dropping to one. |
| Report 11111 when both are on | One violation and errors fall from four to one, yet Z was lost. |
| The first reading lies and reality is 00000 | The shared edit spoils two facts. |
| Exclude the actual left-only world and commit to 11110 | Errors stay at three but two prior truths disappear. |
| Defer the answer, then replace four fields together | Perfect coherence is possible throughout. The first report leaves the observation unanswered. |

An agent permitted to represent uncertainty can retain the coherent set
{11001, 11110} and mark C, D and Z unresolved. That changes the reporting
contract. It no longer asserts every previously true bit. A conflicting
intermediate report should be marked provisional if used at all.

These results concern explicit constraints on reports, with duplicate
fields counted separately. The truth of each bit comes from the stipulated
world. This measures neither probabilistic calibration nor behavior of a
trained agent. Changing the representation, constraints or edit granularity
can change the barrier.

## Exhaustive check

After normalizing a contradicted bit to the first position, enumerate every
nonempty family of n-bit strings beginning with one, once per family.

| n | Families | Safe coherent answer | Forced violation |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 |
| 2 | 3 | 3 | 0 |
| 3 | 15 | 13 | 2 |
| 4 | 255 | 159 | 96 |
| 5 | 65,535 | 33,337 | 32,198 |

These counts describe the enumeration only. For a second count, choose
the k additional ones in the least member among n−1 free positions.
Include it and independently include or omit each of its
2^(n−1−k)−1 strict supersets. Sum over k. Uniqueness prevents double counting.

Run from repository root with Python 3.12 and Lean 4.19.0 (Std).

```sh
python -m pip install -r tools/requirements.txt
bash research/parallax/self_revision/check.sh
```

[Lean](Revision.lean) proves the arbitrary-index safety and existence
criteria, monotonicity under refinement, singleton recovery and forced-bit
repair. It also checks the switch alternatives, staged route, unrestricted
length obstruction, shortcut and equal-violation counterexample.
The general counting formula and full table of optima are separate checks.
[Python](revision.py) uses bit masks and threshold reachability.
[The audit](audit.py) uses tuple comparisons, the counting formula and
minimax relaxation over edges. The same author wrote both methods.
External reproduction remains open.
