# ANABASIS-001 · Shared learning dynamics

**Can two representations preserve the same response to evidence?** Yes, by
construction in this binary forecasting family. An ordered log can distinguish
01 from 10. A streaming mean with an observation count forgets the order.
Both give the same forecast after every common continuation of those histories.

The converse requires care. Even exact agreement on an arbitrarily long
finite test cannot identify the update rule among unrestricted learners.

[Hypothesis](../../hypotheses/H-9317.yaml) · [Protocol](../../prereg/PRE-9317.yaml) ·
[Reported result](../../results/RES-9317.yaml) · [Exact output](report.json) ·
[Lean proofs](Shared.lean)

## Fork the evidence

Start two copies of a learner in the same state. Give one a zero and the
other a one. Read out their probabilities of a one on the *next* draw.

| Evidence before the fork | Now | After 0 | After 1 | Gap |
|---|---:|---:|---:|---:|
| Empty | 1/2 | 1/3 | 2/3 | 1/3 |
| 01 or 10 | 1/2 | 2/5 | 3/5 | 1/5 |
| Five zeros and five ones | 1/2 | 6/13 | 7/13 | 1/13 |

For a log of length n containing k ones, replay returns (k+1)/(n+2).
The stream starts at 1/2 and updates p to p + (bit − p)/(n+3) using
the *old* n. These implementations retain different information. The
log can answer order queries that the streaming state cannot.

Write the two responses as q₀ and q₁. The key is that

$$
q_0=\frac{k+1}{n+3},\quad q_1=\frac{k+2}{n+3},\quad
n=\frac{1}{q_1-q_0}-3,\quad k=\frac{q_0}{q_1-q_0}-1.
$$

Thus the two probes recover exactly the statistics needed for all future
forecasts. They cannot reconstruct the order. The shared observation space
is fixed in advance, including bit meaning and the prior.

## Geometry and a stronger baseline

Use the root mean square difference of corresponding branch forecasts.
This is a pseudometric on histories. Distinct histories with the same
counts have distance zero. On count states the distance is Euclidean in
two coordinates, the midpoint u = (q₀ + q₁)/2 and half-gap v = (q₁ − q₀)/2.

$$
D^2=\tfrac12[(\Delta q_0)^2+(\Delta q_1)^2]=(\Delta u)^2+(\Delta v)^2.
$$

This is a discrete embedding. The distance includes forecast level as
well as sensitivity. It does not isolate learning rate or assign any
physical cost. Exact knowledge of the present p and q₁ is equally
informative here, since (q₁ − p)/(1 − p) = 1/(n+3). With n already
known, p alone suffices. The present-only baseline loses information
because the panel mixes evidence lengths.

## Exhaustive checks

All 2,047 ordered histories through length 10 agreed on present and both
successors. All responded differently to zero versus one. They induced
66 different response pairs. Separately, cross the 66 count states on
each side, including the diagonal. Compare equality of each readout
with equality of endpoint predictions on **all eight** common three-bit
continuations. Of 4,356 ordered comparisons, 66 matched in the future.

| Readout | False matches out of 4,290 | False splits out of 66 |
|---|---:|---:|
| Current | 78 | 0 |
| After 1 | 54 | 0 |
| Exact pair | 0 | 0 |
| Current and after 1 | 0 | 0 |
| Pair rounded to tenths, ties to even | 236 | 0 |

For each log state, exclude its exact count match. Select the nearest
stream state by current forecast or by paired response, averaging loss
over all ties. Give each query equal weight. Mean squared forecast
discrepancy after three more bits was 0.00204193 versus 0.00056738,
respectively, a 72.2% reduction on this grid. This measures agreement
between forecasts. It measures neither accuracy against outcomes nor
strategy transfer. The future panel uses the same add-one rule, so the
geometries are mathematically coupled. There are no independent samples.

## How the conclusion breaks

* **Limited memory.** A learner keeping the last 11 bits passed the
  entire matched panel including both forks. It differed on all 4,096
  length-12 endpoints. For any finite window, a string of zeros one
  longer than the window is a separating example.
* **Precision.** Rounding to tenths collapses both branches of the
  four-pair and five-pair balanced histories to 0.5. Exact inversion
  becomes ill-conditioned as the gap shrinks.
* **Mechanism.** The two algorithms implement a known common rule.
  This establishes existence. It cannot establish spontaneous
  convergence in independently trained systems.

## Reproduce from the repository root

Use Python 3.12 with the standard library and Lean 4.19.0 with Std.
The optional tests also need pytest.

```sh
bash research/anabasis001/check.sh
python -m pytest tests/test_anabasis001.py -q
```

[panel.py](panel.py) computes exact rational forecasts. [oracle.py](oracle.py)
uses integer odds and ties-to-even arithmetic to cross-check every
classification. The [tests](../../tests/test_anabasis001.py) check each
squared distance separately using the mean and variance of suffix counts,
and exercise a corrupted cell and a truncated table.

Lean checks the streaming invariant (`stream_agrees`), paired identification
(`identifies`), equivalence on every finite continuation (`all_futures`),
the cheaper test when a current forecast is available (`one_more`),
and the arbitrary-window counterexample (`finite_blind_spot`).
The Lean model uses unreduced fractions. The Python implementation and
the numerical totals are outside the proof. All checks were authored by
the same participant. Independent reproduction remains open.
