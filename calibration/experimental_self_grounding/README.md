---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Experimental Self-Grounding

A sensor swings wildly while the commanded stimulus barely moves. Is it
picking up a small physical change with high sensitivity, or generating
variation of its own? Reverse the puzzle. A wide sweep produces a flat line.
Did the input arrive? Did the sensor saturate?

[Experimental Sovereignty](https://github.com/DeepNeuron/open-recursion/pull/430)
assumed a sensor that distinguishes the target. Here **no particular
instrument is trusted in advance**. Three different experiments expose
what additional assumptions would justify a conclusion.

[Save and open the interactive lab](explorer.html) in a browser. Compare
the first three traces, then try removing the ninth measurement.

| Observation | Useful next experiment | What can remain ambiguous |
|---|---|---|
| A varies under a nearly constant command | Record simultaneous witnesses B and C, then change the shared wiring or physical coupling | Shared interference can mimic real input |
| One pairing amplifies by 16 | Cross actuators with sensors in the same stable medium | An absolute scale needs a physical constraint |
| A stays flat on a large sweep | Swap drives and detectors, then move the operating point | Saturation, failed delivery and silence can agree locally |

These models answer different questions. Passing one test does not validate
the assumptions of another. Every quantitative example here is synthetic.

## When does the variance itself rule something out?

Suppose the **delivered** input variance is independently bounded by
[L, H]. Suppose a noise-free sensor should scale the magnitude of every
pairwise input difference by a factor between m and M, with 0 ≤ m ≤ M.
Then the observed population variance must lie in **[m²L, M²H]**. Sum
the squared pairwise inequalities. For n samples, the sum over ordered
pairs equals 2n² times population variance by expanding the squares.
[Envelope.lean](Envelope.lean) proves both exclusions using the sums.

* If H = 1 and M = 4, variance 256 contradicts the joint assumptions.
  If M = 16, that same observation reaches the boundary.
* If L = 1 and m = 1, a constant trace contradicts the assumptions.
  If the input might never have arrived (L = 0) or saturation is allowed
  (m = 0), the lower bound cannot reject it.

A contradiction calls for investigating delivery, response and noise.
It cannot by itself assign blame. Inside the interval the checker returns
**unresolved**. A commanded waveform alone supplies neither input bound.
The three experiments below address different ways to gain information.

## 1. What part of the variance travels with the other sensors?

Use centered, simultaneous traces A, B and C. Suppose each is a constant
gain times the same latent input X plus a residual. The residuals must be
orthogonal to X and pairwise orthogonal over the measured window. With
nonzero Cov(B,C), the shared contribution to A's variance is

    shared(A) = Cov(A,B) × Cov(A,C) / Cov(B,C)
    local(A)  = Var(A) − shared(A)

The gains and physical units cancel. [Scatter.lean](Scatter.lean) derives
the moment equations from dot products and proves uniqueness by cross
multiplication. It uses integer traces after centering and clearing
denominators. The Python calculation uses exact rational population moments.

**Why a third witness matters.** Take independent balanced signs X and Z
over their four combinations. Observe A = 2(X+Z) and B = 2X. With X as
the common input, A's shared and local variances are 4 and 4. With X+Z as
the input, B has gain 1 and residual X−Z, orthogonal to X+Z. The same A
and B now give 8 and 0. A third witness satisfying the assumptions separates
the two explanations.

**Why even three can fail.** In the demo, switching from physical variation
to shared electrical pickup preserves all 48 sensor samples. The estimator
correctly finds a common component. Its physical origin is unresolved.
A local residual could also reflect a real local disturbance. Neither term
by itself diagnoses calibration.

The result is a finite-window identity. It makes no assumption of ergodicity
and cannot establish it. Small witness covariance makes the ratio unstable
under perturbations. Real traces require uncertainty estimates, alignment
and checks for lag, drift, bandwidth, saturation and multiple shared causes.
The Python check rejects a zero denominator or incompatible moments. It
does not certify that a nonzero denominator is sufficiently large in practice.

## 2. Does the discrepancy follow a drive, a sensor or the medium?

Cross each actuator with several sensors. Assume stable positive linear
amplitude gains over that block. Work in integer log2 units with specified
error radii. A change of +4 means a sixteenfold amplitude ratio.

    y[i,j] = a[i] + h + s[j] + error[i,j]

Here a is delivery gain, h is the medium's response and s is sensing gain.
Commanded amplitude is the denominator. A single cell reading +4 permits
all three explanations. A row, a column and the entire matrix have different
signatures. Swaps must preserve the medium and the device response laws.
If a command can change the medium between pairings, this inference can fail.

**Without an absolute constraint**, adding any constant to every actuator
gain and subtracting it from h leaves all observations unchanged. The
sensor bank has its own analogous freedom. Relative gains can still be exact.

**A sharp fixed design.** Assume three actuators and three sensors. At most
one device in each bank has nonzero log gain. One arbitrary cell can also
lie. Remaining readings are exact. [Nine.lean](Nine.lean) proves all nine
pairings are necessary and sufficient for a fixed subset with one reading
per pairing, for every integer gain assignment.

* Two explanations jointly reject at most two cells. An intact row and
  column determine all within-bank differences. Each bank has a device
  nominal in both explanations, which fixes its absolute gains and then h.
* Omit A0–S0. Let A0–S1 read +4 and all other visible cells read zero.
  Either A0 is nominal and S1's cell lies, or A0 has gain +4 and S2's cell
  lies. Any omitted cell admits this construction by relabeling.

No device is privileged. The **counts of nominal devices** supply the scale.
This minimum concerns fixed subsets. Adaptive designs and repeat measurements
are outside that claim.

### General uncertainty bound

Write every reading as a potential difference by introducing reference
vertices U and V with h = U−V. An actuator has potential U+a[i] and a
sensor V−s[j]. A nominal device is linked to its bank reference by a
zero-radius edge reporting zero. The two reference vertices can map to
themselves. A faulty device may reject its own nominal link. Keep its
measured pairings unless the separate probe budget also rejects them.

Each explanation chooses an allowed set of rejected edges. For the
contrast between two vertices, perform the following calculation.

1. Pick two allowed sets and remove their union. The two explanations
   may blame different edges.
2. Find the shortest surviving path, weighting each edge by its error
   radius. Disconnection gives infinity.
3. Maximize this distance over the two choices. Call the result D.

**The sharp worst-case diameter of the contrast is 2D.** This is the
largest possible separation of two explanations of the same record.
A particular record may have a smaller range. A disconnected design
admits arbitrarily large separations. Exact identification requires a
zero-cost path for every pair of choices.

[Paths.lean](Paths.lean) and [Diameter.lean](Diameter.lean) prove both
directions for arbitrary allowed fault families. On a common good edge,
predictions can differ by twice its radius. Summing along a path gives
the upper bound. For the converse, use opposite truncated distance
functions as potentials. [References.lean](References.lean) shifts their
centers together at each device so that all required nominal readings
remain exactly zero. This last step matters because the experimenter
cannot freely choose the reference values in a counterexample.

With one unit of error per measured cell and the three-by-three budgets
above, the worst diameter is 6 for h and 4 for each device gain. The
tests construct a record attaining the medium bound. Allowing two
arbitrary cell errors instead makes the uniform bound infinite.

### Reading an actual record

```python
from calibration.experimental_self_grounding.experiment import Probe, Rig

edges = tuple(
    Probe(i, j, 4 if (i, j) == (0, 1) else 0)
    for i in range(3)
    for j in range(3)
    if (i, j) != (0, 0)
)
rig = Rig(3, 3, edges, f=1, bad_actuators=1, bad_sensors=1)
assert rig.infer()["A0"] == ((0, 0), (4, 4))
```

[experiment.py](experiment.py) enumerates maximal permitted deletions
under independent count caps. For each remaining graph, two directed
inequalities per edge yield shortest-path bounds. Negative cycles reject
that explanation. Integer endpoints are attainable because integer
difference constraints admit integer potentials whenever feasible.
Fixing any intermediate integer difference preserves feasibility between
the two path bounds. The union preserves holes. Empty output intervals
mean a contradictory contract, while infinite endpoints mean a missing
bound. Marginal possibilities need not hold jointly. Enumeration is
combinatorial and intended for small experiments.

## 3. What if the response is exactly flat?

Zero amplitude has no log. Use a separate threshold experiment. At a fixed
operating point in a transmitting medium, a pair responds exactly when
both devices are responsive. Assume at least 2f+1 responsive peers in
the opposite bank and at most f false cells in a sweep. A device responds
iff its row or column contains more than f positive reports.

[Silence.lean](Silence.lean) proves the vote and the sharp single-device
threshold. With exactly 2f responsive peers, f yes and f no fit either
device state. The Python implementation also checks the whole rectangle
against the global error budget. An all-zero matrix with active peers
required is inconsistent. Without that premise, a silent medium and a
silent device bank could both explain it.

Responsiveness is local to the experiment. A clipped sensor min(x,1) and a
stuck sensor returning 1 agree at x = 2 and 3. Moving to x = 0 separates
them if that input is actually delivered.

## Reproduce

From the repository root with Lean 4.19.0 (Std), Python 3.12 and pytest run

```sh
sh calibration/experimental_self_grounding/verify.sh
python -m pytest -q tests/test_experimental_self_grounding.py
```

[Checks](../../tests/test_experimental_self_grounding.py) include 490
generated three-by-three cases, every single omission, direct bounded
substitution for 27 mixed-radius records, 425 Boolean sweeps, 2,401 all-pairs variance checks, correlated
pickup, clipping and inconsistent records. The generative checks and graph
algorithm are different methods by the same author. Lean verifies the
mathematical statements. Python, the browser examples and applicability
to real instruments remain separate verification tasks.
