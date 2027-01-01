# HEPHAESTUS-020 — The Geometry of Sufficient Observation

**Under what conditions can an intelligence earn the right to stop observing?**

Suppose a detector sees two units in its first two shells. The hidden total
matters to within one unit. With a cap of six units and a first moment
budget of eleven, the location of those two hits changes the answer.

| Visible counts | Moment spent | Possible final count | Estimate within one | At least four? |
|---|---:|---|---|---|
| (2, 0) | 2 | 2 through 5 | No common estimate | Unresolved |
| (0, 2) | 4 | 2 through 4 | 3 works | Unresolved |

The more distant hits spend more of the budget. Both histories already
settle whether there are at least two units. The question determines
when the identical instrument can stop.

[HEPHAESTUS-019](../hephaestus019/README.md) asked which questions are
worth their cost. Here we fix a standard of correctness and ask when the
present evidence suffices. A budget deadline can force a decision while
this test still fails.

## One answer that works in every remaining world

For a possible history h, take the nonempty set W(h) of worlds consistent
with the observations **and the stated assumptions**. Give each world w a
set A(w) of acceptable outputs. A deterministic answer with a worst-case
guarantee exists exactly when

$$\bigcap_{w\in W(h)} A(w) \ne \varnothing.$$

This is the definition of certification used in [Stop.lean](Stop.lean).
Existence alone supplies no algorithm for finding the answer. Refining the
set of worlds preserves a certificate if the task stays fixed. Checking
only pairs can fail. With acceptable sets {0,1}, {1,2} and {2,0}, every
pair agrees on an available answer but no answer works for all three.
An impossible history requires model review. The empty intersection
convention must never turn inconsistent evidence into permission.

## A sharp stopping rule

Shells start at 1. Every unit on shell i costs i units of moment. Assume
an integer total cap C and a first moment bound B. After observing all
shells through r, write S for the visible count and J for its moment.
For a feasible history, define

$$D=\min\left(C-S,\left\lfloor\frac{B-J}{r+1}\right\rfloor\right).$$

Every hidden unit costs at least r+1. Put any number from 0 to D on
shell r+1 to realize every total from S to S+D. This construction makes
the following tests necessary as well as sufficient.

| Requested output | Stop exactly when | Answer |
|---|---|---|
| Integer estimate within e | D ≤ 2e | S + floor(D/2) |
| Is the total at least T? | T ≤ S or S+D < T | Yes in the first case, no in the second |

The all-zero prefix leaves both budgets intact. The first radius sufficient
for **every** history is zero if C ≤ 2e, otherwise floor(B/(2e+1)).
The Lean statements use residual budgets. The proof covers unboundedly
many shells with finite mass. A known last shell can shorten this radius.

**Attack the premise.** Remove the moment bound and let C ≥ 2e+1. On
the all-zero path of any terminating deterministic adaptive query tree,
take the largest radius asked. Hide 2e+1 units just beyond it. Every reply
is unchanged and no estimate meets both tolerances. The proof permits
nonsequential queries and arbitrary branching on counts. Observing a
plateau cannot establish a tail bound. Even one extra unit of assumed
budget can overturn a certificate at the boundary.

## A different failure on one fixed sequence

The preceding construction chooses a different hidden world after seeing
a strategy. [Diagonal.lean](Diagonal.lean) instead fixes one sequence for
an entire evaluator E. Its output at stage s is a dyadic number in [0,1).
For each i below s, simulate program i on input i+2 through step s. Turn
on bit i, of weight 2^(-(i+1)), only if an output has appeared and is
strictly below s. All comparisons use integer numerators.

1. If reported outputs persist, bits only turn on. Every finite prefix
   eventually settles, so the sequence is monotone and Cauchy.
2. Suppose program i represents a total proposed schedule m. At stage
   m(i+2), bit i is still off. Later it switches on. The increase is at
   least twice the tolerance 2^(-(i+2)). Thus this schedule fails.
3. Each fixed dyadic comparison eventually has a stable answer. If one
   procedure supplied valid stages for **every** cut j/2^k, taking a
   finite maximum at precision k would bound the remaining increase by
   2^(-k). The diagonal argument excludes such a procedure whenever that
   maximum schedule is represented.

The last step concerns stable answers about finite readings. A sequence
can approach a threshold from below without attaining it. A permanently
negative finite comparison need not classify equality at the limit.

**Formal boundary.** Lean takes a persistent evaluator and proves defeat
of each represented schedule. With a computable bounded-step universal
evaluator, each stage is computable and every total computable schedule
is represented. That interpretation uses the usual external program
enumeration. We do not formalize a universal machine, prove universality
of a particular encoding, or construct real numbers in Lean. The theorem
uses the weaker requirement that later stages t ≥ max(s,k) stay within
tolerance. Defeating it also defeats the usual all-later-stages guarantee.

## What would license a physical stop?

[OpenAI family 391, Paper V, §13, Theorem 13.1](https://github.com/openai/math/blob/main/preprints/Newtonian-explosions-and-superlinear-escape-in-the-semiclassical-limit-December-29-2026/paper.pdf)
motivated the question. A miss may mean escape or a survivor beyond the
detector. The paper studies the semiclassical limit at fixed windows.
Our examples neither establish nor rely on the proposed dynamical results.

[Window.lean](Window.lean) isolates a supplementary arithmetic test. On a
common integer scale M, let q be actual hits, s the surviving mass, L a
certified lower bound on hits and G a separately justified lower bound on
escape. Assume L ≤ q ≤ s and s+G ≤ M. Then

$$s-q \le M-L-G.$$

This bound is attained by q=L and s=M-G. For example, with 100 units,
60 confirmed hits leave up to 40 missed survivors. Independently
accounting for 35 escaped units brings the worst miss down to 5.
Counting all misses as escapes would assume the conclusion.

The executable bounded search either returns a radius passing the gap
test or rules out every radius up to the supplied fuel for that test.
Its soundness needs valid lower bounds at the returned radius. Eventual
success needs a radius where the reports close the gap. No such source of
escape information is assumed for the Newtonian example. A separate
lemma accounts for both truncation and numerical error when estimating
survival. These integer lemmas are a possible companion to the paper's
modulus argument. They do not prove its computability equivalences.

## Exhaustive check

The [registration](../../prereg/PRE-9420.yaml) fixes five shells, C from
1 to 6, B from 0 to 12, radii 0 to 4, tolerances 0 to 2 and thresholds
1 to C. [The enumerator](detector.py) generates multisets of radii and
groups worlds by exact prefix. It intersects admissible estimates by
trying each candidate and separately evaluates every threshold label.

| Outcome over 53,232 combinations of history, error and threshold | Count |
|---|---:|
| Both questions settled | 42,615 |
| Decision only | 4,350 |
| Estimate only | 3,536 |
| Neither | 2,731 |

There were 2,167 worlds counted across models, 4,059 histories, 234
worst-radius checks and zero disagreements. The finite radius check caps
the prediction at five, when the entire test world is visible. These
counts depend on the grid and carry no population frequency claim.
[Raw report and witnesses](report.json) · [tests](../../tests/test_hephaestus020.py)

## Reproduce

From the repository root with Lean 4.19.0 and Python 3.12 plus the
dependencies in tools/requirements.txt, run

```sh
bash research/hephaestus020/check.sh
```

The script checks 29 axiom reports with warnings as errors, rejects
sorryAx and ofReduceBool, compares regenerated JSON byte for byte and
runs the focused tests. Lean uses Init only. The grid and formalization
are separate checks by the same author. The grid extension to stable
cuts and the arithmetic window supplement are exploratory. No external
reproduction or claim of priority. [Result record](../../results/RES-9420.yaml)
