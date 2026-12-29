# AGPI-006 · The Emergence of Universality

**A larger change can disappear while a smaller change survives.**
At a block length of 32, two random walks first depart from the baseline
variance of 12. One rises to 13 and tends to 14. The other rises to 14,
returns to 12 at length 64 and stays there. Up through length 16 even
the joint laws of the steps inside a block agree.

[Registration before execution](https://github.com/DeepNeuron/open-recursion/commit/8c109c9d3afb3c9c21983452e40952a0c217808d)
· [Lean proofs](Emergence.lean) · [Profiles](worlds.json) · [Measurement record](../../results/RES-8109.yaml)
· [Reader record](../../results/RES-8110.yaml) · [Panel results](report.json)

Open [explorer.html](explorer.html) locally in a browser. Its default
view hides the length-32 observation. With all seven other readings at 12
one flat and two temporarily changing profiles remain. Turn on 32 to
separate them, then switch meters. The explorer runs offline.

## The coarse-graining operation

Let S_n be a sum of n consecutive microscopic steps. The block variable
is Y_n = S_n / √n. Doubling the block combines two adjacent variables as
(Y_n,left + Y_n,right)/√2. Adjacent blocks may be correlated. In particular

    V(2n) = V(n) + Cov(Y_n,left, Y_n,right).

V(n) alone cannot tell us what the next scale will do. At n = 16 in
the opening example V = 12 in all three systems, but their next
variances are 12, 13 and 14. We ask separately what happens to
V = E[Y²] and K = E[Y⁴] − 3V², the fourth cumulant. All means are zero.

### Microscopic systems

A step sums six independent channels. Each uses its own independent,
identically distributed innovations indexed over all integers. The
binary law gives ±1 with equal probabilities. The sparse law gives ±2
with probability 1/8 each, otherwise zero. They have variance 1 and
fourth cumulants −2 and +1 respectively. One world uses a single law
throughout.

An independent channel contributes U_i + W_i using separate streams.
An echo channel contributes U_i + s U_(i−L), with sign s = ±1.
At base lag L = 1,2,4,…,128 we use these profiles.

| Profile | Six channels | Long-run variance |
|---|---|---:|
| Baseline | Six independent | 12 |
| Single | One echo at L, five independent | 12 + 2s |
| Balanced | Two at L with s, three at 2L with −s, one at 4L with s | 12 |

There are 33 variance profiles and 66 microscopic worlds. Universality
here concerns specified block observables of these stationary walks.
The construction uses exact population moments and a declared finite
family. No experimental sample count or generic critical exponent follows.

## What survives?

For a lag l, exactly (n−l)₊ innovation indices occur in both parts of
the sum. At each overlap, two coefficients of magnitude one become
one coefficient 1+s. Put H(l) = (n−l)₊ / n. Then

    Single       V(n) = 12 + 2s H(L)
    Balanced     V(n) = 12 + 2s [2H(L) − 3H(2L) + H(4L)]

The balanced deviation is nonzero precisely for L < n < 4L. Only 2L
falls inside that interval on the dyadic grid. The coefficients in
brackets cancel both the constant and 1/n terms once n reaches 4L.
A single echo instead has a limiting gap of 2s.

| Block length n, L = 16 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | Limit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Independent | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| Single positive | 12 | 12 | 12 | 12 | 13 | 13.5 | 13.75 | 13.875 | 14 |
| Balanced positive | 12 | 12 | 12 | 12 | 14 | 12 | 12 | 12 | 12 |

**Finite observation trap.** If the lag can exceed any chosen window,
the two sets of innovation indices inside the window are disjoint.
By symmetry even a negative sign leaves all within-window joint laws
unchanged. For any finite span we can therefore match the independent
walk with an echo whose limiting variance differs by 2. This concerns
a bounded time span. Sampling widely separated steps can extend the
span. Identical block marginals alone do not give independent blocks.

**Innovation shape.** If κ is the microscopic fourth cumulant, independence
gives K(n) = κ M(n)/n², where M is the sum of fourth powers of the
coefficients of independent draws. An echo channel contributes
2n + ((1+s)⁴−2)(n−l)₊. Thus M ≤ 96n and |K| ≤ 192/n. Both innovation
laws give the same V at every scale and K tends to zero. Yet in the
baseline n K equals −24 or 12. The information visible to a rescaled
observable can survive even while the original gap vanishes.

For fixed finite lags one can also see the Gaussian limit directly.
For either symmetric bounded innovation the log characteristic function
near zero is −u²/2 + O(u⁴). The independent coefficients have magnitude
at most 2. Summing the expansion at u = t times each coefficient divided
by √n gives −t²V(n)/2 + O(t⁴/n) for fixed t. This analytic argument
identifies the limiting one-block distribution. The formal checks
below concern overlap arithmetic and the finite design.

## Which measurements suffice?

One query returns V at n = 2^t for one t in 1 through 8. Error is bounded
separately for every reading. For two worlds to be distinguishable, some
selected gap must be strictly larger than twice the error radius.

| Required answer | Exact | Error ≤ 1/4 | Error ≤ 1/2 |
|---|---:|---:|---:|
| Limiting variance | 1 (256) | 2 (128 and 256) | Impossible |
| First dyadic departure, including none | 8 | 8 | Impossible |
| Full variance profile | 8 | 8 | Impossible |
| Binary versus sparse from variance | Impossible | Impossible | Impossible |

These are minimum fixed designs. [The algebraic implementation](scale.py)
compares coordinate gaps and [the second implementation](attack.py)
constructs microscopic coefficient counts, expands fourth moments and
tests closed interval intersections. They agree on 1,056 moment checks
and all 2,304 design decisions (256 subsets, three targets, three radii).

* At n = 256, a positive single with L = 1 reads 13.9921875. A positive
  balanced profile with L = 128 reads 14. Their limits are 14 and 12.
  An error radius of **1/256** first defeats that one-scale design.
  Every earlier scale misses the last single onset. Taking 128 and
  256 gives separation at least 1 between distinct limiting variances.
* Omit any scale and the balanced profile peaking there matches the
  baseline everywhere else on the grid. The all-flat transcript also
  proves the worst-case lower bound for adaptive localization.
* A last-onset positive single and the baseline share an admissible
  transcript at radius 1/2. Report 12 everywhere except 12.5 at the
  final scale. Repeating a query cannot force adversarial errors to cancel.

## Follow-up after registration · change the meter

An exact K at n = 256 identifies the innovation law, first break and
limiting variance in all 66 worlds. The sign of K identifies κ. Divide
65536 K by κ to obtain M. Its ranges separate the cases.

| Profile | M at n = 256 |
|---|---:|
| Baseline | 3072 |
| Positive single | 6656 − 14L |
| Negative single | 2560 + 2L |
| Balanced with L ≤ 64 | 12288 − 72L |
| Balanced with L = 128 | 6656 positive, 2560 negative |

[The follow-up](fourth.py) finds 52 distinct K values. The 14 tied pairs
differ in the sign of an earlier balanced excursion. Those ties preserve
the three targets but conceal whether the temporary change was a rise
or a dip. The smallest gap across different targets is 2/65536. Thus
**1/65536** error already breaks the one-reading guarantee. This is a
different instrument from the registered variance meter. One population
cumulant may require substantial data to estimate.

## Frozen readers

[Questions](panel.py) · [Raw digits](panel.csv) · [All scores](report.json)

Six AGPI roles sharing three frozen checkpoints received 714 isolated
prompts. Each saw the exact eight-scale trace once per task. The first
task asked for the index of the first change, or zero if none. A second
asked for a limiting difference given the equations. A third supplied
the jump rule directly. A matched pair fixes lag and sign while swapping
single and balanced. To count as discriminated both answers must be
correct. No feedback, retries or tools. The two innovation laws give
identical variance traces, so we tested each profile once per role and
task. These are correlated digit decisions under supplied hypotheses.

| Test | From equations | Jump rule supplied |
|---|---:|---:|
| Correct limiting difference | 98/198 | 93/198 |
| Correct first index and limit | 8/198 | 9/198 |
| Discriminated matched pairs | 0/96 | 1/96 |
| Answers predicting persistence | 132/198 | 91/198 |

All six roles gave a constant binary answer across all 33 profiles
when given the equations. Four always predicted persistence and two
always predicted its absence. Always answering no would score 102/198,
always yes 96/198. Supplying the rule changed 41 decisions. Five of
six roles still gave a constant answer within that arm.

* First index 18/198. The best fixed index would achieve 24/198.
* All six correctly withheld a permanence guarantee after the first
  four flat readings. All six also withheld after eight flat readings,
  when the stipulated lag bound makes permanence certain.
* Elementary limits 11/24. Digit copies 54/54. Answer-supplied controls
  29/30. Five roles met both controls. None passed the full task.

H-8109 is supported for the declared model. H-8110 is refuted by its
registered rule. These results concern small frozen models, one interface
and a bounded inverse problem. They do not establish free-form discovery
or inability to reason about scale in general.

## Verification and replay

From the repository root with Python 3.12 and Lean 4.19.0 on PATH, run

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi006/check.sh
```

Lean checks the integer overlap identities, delayed onset, return,
fourth-power bounds, late-scale values, finite sensor separations and
collision witnesses, and the follow-up code ranges. The probability
model, characteristic function argument and reduction of measurement
plans to box separation are explained here. The finite Python checks
include a direct integration over the microscopic paths of a lag-one
channel. The [second decoder](Replay.lean) reads the raw digits and
compares all main predictions, task scores and matched-pair totals to
[the Python scorer](score.py). The checks have the same author. They do
not authenticate model execution or constitute external reproduction.

For a fresh supervised panel, follow the b6062 downloads and build in
[the probe setup](../parallax/wild/rerun.sh) through the PYTHONPATH export
and replace the last invocation with

```sh
python -m research.agpi006.collect "$work/probe" "$work/weights" /tmp/fresh-agpi006.csv
python -c 'from pathlib import Path; from research.agpi006.score import report; print(report(Path("/tmp/fresh-agpi006.csv")))'
```

Choose an unused destination. Weight digests are checked. The inherited
CSV column named rotation holds the prompt block index. Each row stores
the ordered prompt digest and all ten digit logits rounded to millionths.
Highest score wins among 0..8 for copies and first-index responses and
0..1 otherwise, with ties going to the lower digit. CPU kernels can affect
logits. Replay uses the archive without downloading any weights.
