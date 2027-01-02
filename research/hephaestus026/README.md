# HEPHAESTUS-026 — The Geometry of Reflexive Contamination

**Can an intelligence distinguish changes it would have undergone anyway
from changes caused by repeatedly examining itself?**

Sometimes it can establish that observation mattered even when it cannot
recover who it would have become without observation.

Consider an observer that has five opportunities to review its own
reasoning. We have a matched replay for every schedule that includes
at least one review. The one history we want most, with no reviews at
all, is missing. The terminal recorder sees how the observer distributes
256 evidence requests among four sources.

| Primary simulation | Counterexample | Replication | Base rate | Source |
|---|---:|---:|---:|---:|
| Starting allocation | 70 | 66 | 62 | 58 |
| Never reviewed, reconstructed | 68 | 68 | 63 | 57 |
| Reviewed all five times | 66 | 65 | 62 | 63 |
| Change without review | −2 | +2 | +1 | −1 |
| Effect of five reviews versus none | −2 | −3 | −1 | +6 |

The observer appears to have become slightly less interested in
replication. In the withheld replay it became **more** interested.
Repeated self-observation reversed the direction of that change.
This interpretation depends on the assumptions below.

## Read the archive

From the repository root, with Python 3.12 installed,

```sh
python -m research.hephaestus026.recover research/hephaestus026/lock.json
```

The [reader](recover.py) accepts the frozen example or a JSON array of
31 rows of four nonnegative integer counts summing to 256. Number the
five occasions 1, 2, 4, 8, 16. A schedule's mask is the sum of the
numbers of its review occasions. Rows go from 1 through 31. For example
mask 5 reviews at the first and third occasions. Row zero is withheld.
Use `--start 70 66 62 58` to specify the initial allocation.

The reader gives two levels of inference. It returns the first even if
the second fails. A reported mismatch is relative to a fitted model.
A genuine interaction outside that model can look like a damaged record.

### 1. How many schedules must matter?

Suppose that at most three rows are wrong, the schedule labels are
trusted, and replays hold everything else fixed. Let $m$ be the largest
number of repetitions of any one recorded allocation. Whatever the
unknown quiet allocation is, at most $m$ records already match it.
Repairing three records can add at most three matches. At least

$$\max(0,31-m-3)$$

exposed schedules must therefore give a different endpoint from silence.
The bound is sharp without a restriction on response shape. Choose a
most common allocation as the silent one and correct up to three
disagreements to it. On the primary archive $m=2$, so **at least 26
schedules matter**. This conclusion does not tell us which 26, whether
the all-review schedule matters, or which way silence would have gone.
Across the 64 simulations these lower bounds ranged from 21 to 27.
This was an [exploratory extension](sensitivity.py).

### 2. What would the observer have done in silence?

Assume each of the four terminal counts has the following response to a
set $S$ of review occasions.

$$Y(S) = q + \sum_{i\in S} a_i + \sum_{i<j,\ i,j\in S} b_{ij}.$$

This allows delayed, opposing and synergistic effects of any two reviews,
including the first and last. It excludes irreducible interactions of
three or more occasions. The missing value is $q$. For starting vector
$B$ and full schedule $F$, the observed change splits as

$$Y(F)-B = (q-B) + (Y(F)-q).$$

The first term describes what would change under the same task stream
without these reviews. It can include learning, fatigue and ordinary
drift. The second is the total effect of scheduling all five reviews
relative to none. Neither term measures improvement, consciousness or
the inner sequence of thoughts. The decomposition concerns endpoints.

**Why three bad records are tolerable.** Fix two occasions. For each of
the seven nonempty subsets of the other three occasions, take a four-way
difference by toggling the selected two. Every contrast equals the same
pair coefficient when clean. Their records are disjoint, so at least four
contrasts are clean. Subtract the inferred pair effects. Each main effect
now has 15 disjoint two-row contrasts. Subtract those main effects and
take the majority of 31 estimates of the quiet count. Require a legal
allocation at every schedule and at most three bad rows across all four
coordinates together. These steps assume at most three arbitrary wrong
allocations. They do not require random errors.

**Why the answer is unique.** Two different response functions of
interaction order at most $d$ differ on at least $2^{n-d}$ schedules for
$n$ occasions with $d\le n$. Split at the first occasion. If both halves
differ, add their bounds. If only one differs, taking the difference
between halves preserves that disagreement and lowers the interaction
order by one. At order zero the halves are identical. Removing the
quiet schedule loses at most one disagreement. Here the remaining
distance is at least seven, while two explanations with three errors
each can differ in at most six exposed rows.

The [second reader](interpolate.py) uses exact linear interpolation.
It prepares 62 full-rank subsets of 16 exposed schedules and checks that
each possible triple of damaged rows is disjoint from at least one
subset. It fits a candidate from each subset until the other rows and
allocation constraints agree within budget. The selection is seeded.
Coverage is checked exhaustively.

## Where the inference breaks

- **Four corruptions.** Compare a constant starting allocation with a
  world that switches to (66,70,62,58) exactly when both early reviews
  are absent. This response is quadratic. The worlds disagree only at
  masks 4, 8, 12, 16, 20, 24, 28 and zero. Report the switched value on
  four of the seven exposed disagreements and the constant value on
  the remaining three. Both worlds fit a four-error budget and reverse
  the quiet preference between counterexamples and replication. In
  the second world all five reviews exactly cancel the quiet drift.
- **One extra interaction.** Switch only when the first three reviews
  are absent. Even an immaculate archive now looks like a constant
  response with three bad rows at masks 8, 16 and 24. Both readers
  agree on the wrong quiet answer under the pair assumption.
- **A persistent first-review effect.** One world changes naturally
  to (66,70,62,58). Another stays at the start until any review makes
  that change permanent. They agree on every exposed history, even if
  every record is exact. Arbitrarily many repeats cannot distinguish
  them at this interface.
- **Ranks alone.** One world always allocates (84,80,55,37). The other
  allocates (80+4k,84−4k,55,37) after $k$ reviews. All 31 exposed
  rankings agree. At zero the first two priorities reverse. Both
  models are additive.
- **Unmatched replays.** The same initial state, external inputs,
  task horizon and random tape must be available across schedules.
  The recorder must capture completed actions without changing them.
  Knowing which schedule one is assigned to can itself be an
  intervention. A single autobiographical trace supplies none of these
  guarantees by itself.

### How much persistent influence would overturn a conclusion?

Allow an unknown fixed vector $c$ added to every nonempty schedule.
Replacing the quiet intercept by $q-c$ leaves all exposed counts
unchanged. Any legal quiet allocation can arise this way if the shift
is unrestricted. Measure the shift by the number of requests moved,
half the sum of absolute coordinate differences. On the primary
archive, moving three requests suffices to make the true quiet endpoint
equal the start. Moving six suffices to make it equal the all-review
endpoint. Smaller shifts cannot erase those respective contrasts.
These are separate alternatives. This exploratory calculation assumes
a common additive shift and keeps the remaining fitted coefficients fixed.

## Evidence and verification

[Registration](../../prereg/PRE-9426.yaml) preceded generation. The
[lock](lock.json) contains the primary exposed archive and digests for
all 64 sets of exposed histories. [Chronological replay](machines.py)
applies exogenous transfers, then current review transfers and delayed
effects from earlier reviews. The readers receive only the 31 terminal
allocations. This is an algorithmic holdout with an inspectable generator.

Both methods recovered the quiet outcome in all **5,244 archives**.
The first reader also recovered every true exposed allocation and the
locations of all injected changes. Seed zero covers every placement of
up to three errors. The other 63 seeds each use one placement at each
error count. The injected values are examples. The proof supplies the
uniqueness guarantee under arbitrary replacements.

Of 64 simulated observers, 63 changed without review. All 64 showed a
net allocation effect of five reviews. Only 48 changed ranking between
quiet and full exposure, counting ties explicitly. Five returned to the
original ranking despite a different quiet ranking. No sampled machine
returned to the starting allocation after quiet drift. The exact
cancellation above is a constructed example. These are synthetic counts,
not estimates for humans or deployed models.

Run `bash research/hephaestus026/check.sh` with Lean 4.19.0, Python 3.12
and pytest. [Distance.lean](Distance.lean) and [Missing.lean](Missing.lean)
prove separation and uniqueness for integer responses via recursive
interaction order. [Attacks.lean](Attacks.lean) checks the threshold,
cubic, persistent and rank witnesses. [Sensitivity.lean](Sensitivity.lean)
proves the nonparametric counting bound and shift identity.
[Replay results](report.json), [sensitivity counts](sensitivity.json)
and [regressions](../../tests/test_hephaestus026.py) are computational
checks. The Python implementations are outside Lean. Both approaches
are same-author work. No external replication or live cognitive data.

[HEPHAESTUS-025](https://github.com/DeepNeuron/open-recursion/pull/514)
compared self-recognition within a single audit. Here prior exposure
can change the subject who arrives at the next one.
