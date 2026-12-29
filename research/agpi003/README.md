# AGPI-003 · The Right to Extrapolate

**How much evidence does a linear physical system require?** The same linear
conductor, the same allowed instruments and the same forecast require one,
two or three scalar readings as the observer widens the possible laws.
The registered noise prediction failed. The coefficient grid permits a
better decoder than ordinary polynomial interpolation.

[Design frozen before enumeration](https://github.com/DeepNeuron/open-recursion/commit/2fe314a650c39e916cef39d3ae80f826f3f598b3)
· [Lean proofs](Right.lean) · [Census](counts.json) · [Main report](../../results/RES-8103.yaml)
· [Separate reader trial](../../results/RES-8104.yaml)

## One instrument and three answers

Consider four sites on an undirected cycle. All temperatures and fluxes are
nondimensional. The flux out of the hotter site across an edge with signed
difference d is

    J(d) = d g(d) / 15,     g(d) = A + B d² + C d⁴.

Reset the edge at d = 1, 2 or 3. One reading returns **one scalar** g(d),
equivalently 15 J(d)/d. Predict g(4). We do not count a full state vector
as one scalar. Error bounds refer to g, not raw flux. The integer triple
(45,0,0) gives g = 45, so J(d) = 3d. Keep that truth fixed.

| Admissible alternatives | Minimum at this truth | Reason |
|---|---:|---|
| Known linear, 0 ≤ A ≤ 90 | 1 | Any gain fixes the target. With no reading, A varies. |
| All integer A,B,C in [0,90] | 2 | Equal gains at 1 and 2 imply 3B + 15C = 0, hence B = C = 0. |
| Signed integers of magnitude ≤90, with 0 ≤ J′ ≤ 8192 on the domain | 3 | Even a monotone flux can hide signed curvature from any pair. |

For the middle row, a single probe d is fooled by (45−d²,1,0). For the
last row, add the following polynomial in z = d² to 45.

| Kept probes | Added polynomial | Rival (A,B,C) | Rival g(4) |
|---|---|---|---:|
| 1, 2 | (z−1)(z−4) | (49,−5,1) | 225 |
| 1, 3 | (z−1)(z−9) | (54,−10,1) | 150 |
| 2, 3 | (z−4)(z−9) | (81,−13,1) | 129 |

The lower bound survives adaptive probing. Follow the all-45 transcript.
Whatever two probes a deterministic strategy chooses, there is a rival
producing those same readings. A repeated probe only weakens the plan.

### Why counting variables can mislead

The nonlinear flux is linear in its unknown coefficients. Its observation
row is (1,d²,d⁴). For arbitrary real coefficients and exact scalar linear
measurements M, a linear target t is identifiable iff every invisible
perturbation is invisible to the target, ker M ⊆ ker t. Equivalently, the
target row must be in the span of the measured rows. For constrained
coefficients, test only perturbations that connect feasible worlds.
This last distinction explains why two readings can certify linearity
at a boundary even though three are necessary in the worst case.

* If J is known to be purely quintic, one reading still fixes its scale.
  With C = 0 and A,B unknown, two readings suffice in the worst case
  since g(4) = 5g(2) − 4g(1). The single-probe rivals already lie here.
* In a separate comparison, let all four edges be linear and ask for the
  sum of their gains. Measure individual edge gains only. One suffices
  under homogeneity. Four are necessary for independent gains because
  any unobserved edge can change the sum. A direct aggregate meter would
  defeat this lower bound. Both systems have four state coordinates.

## Physical checks

One explicit step subtracts J(d)/16384 from one site and adds exactly
the same amount to its neighbor on every edge, simultaneously. The
homogeneous update is local, causal, equivariant under rotations and
reflections, and conserves total temperature for equal heat capacities.
All laws in the box satisfy

    0 ≤ 15 J′(d) = A + 3 B z + 5 C z² ≤ 90 (1 + 48 + 1280) = 119610.

The three signed rivals also satisfy the derivative bound. Their scaled
derivative minima are 37.75, 9 and 4.95 by completing the square.
Since J(0)=0, the secant gain J(d)/d lies in [0,8192]. Each step is thus
a symmetric convex averaging matrix with two off-diagonal weights at most
1/2 per row. It preserves the initial range and cannot increase the sum of
squares by convexity. The Jacobian has the same stochastic form with J′
in place of secant slopes, giving nonexpansion in the maximum norm on
[0,4]⁴. These are physical modeling assumptions and analytic arguments.
Lean checks integer identities and scaled tangent inequalities. Python
checks exact derivative extrema and 3,750 rational one-step examples.

Even the two positive triples (2,6,1) and (6,1,2) have equal readings
9 and 42 at the first two probes but forecast 354 and 534. They use
the same monomials and coefficient multiset. Any permutation-invariant
additive coefficient code ties. This does not cover every simplicity prior.

## Which laws need which readings?

For each law, count the smallest subset whose readings force **the target**
among all laws in the integer box. A pointwise certificate may depend on
the actual law. A worst-case design must cover every law.

| Minimum | Laws out of 753,571 |
|---|---:|
| One | 18 |
| Two | 91,268 |
| Three | 662,285 |

The order 3, 2, 1 attains these pointwise costs if one stops as soon as
the forecast is forced. The tests check that whenever any single probe
works, 3 works, and whenever a pair works, (2,3) works. No sampling prior
is assumed. These frequencies are properties of the grid.

[Census](census.py) groups laws by observed tuples and flags target
disagreements. [Attack](attack.py) instead tries target-changing adjacent
coefficient carries for single probes and primitive null directions for
pairs. [Tests](../../tests/test_agpi003.py) compare all 4,521,426 decisions.
Lean separately gives common-center witnesses that rule out two probes
in the worst case and the universal three-probe identity.

## Why the registered 15× prediction failed

[H-8103](../../hypotheses/H-8103.yaml) predicted sharp worst-case error 15
at gain error radius one. We conflated the sensitivity of a particular
estimator with the best error attainable under an integer prior.

    g(4) = (7g(1) − 14g(2) + 9g(3)) / 2.

Interpolation has absolute weight sum 15. Errors (+1,−1,+1) attain it.
But with readings u,v,w, subtracting consecutive readings reveals

    w−v = 5(B+13C) + error of magnitude ≤2
    v−u = 3(B+5C)  + error of magnitude ≤2.

Round (w−v)/5 to the nearest integer h. This recovers B+13C exactly.
Round (3h−(v−u))/24 to get C, then B = h−13C. Return u+15B+255C.
Only the first sensor error remains. Radius **one** is sharp because
constant gains 44 and 46 can both produce (45,45,45). Lean proves the
decoder identity for integer reports. The same rounding margins work for
real errors. This grid is a prior on the coefficients, not rounding of
the data after observation.

Relax the grid to continuous coefficients in the same box. The rational
triples (12,65,43)/15 and (78,25,47)/15 differ in observations by
(2,−2,2) and in target by 30. Their midpoint can be reported in either
world. Now the minimax radius really is **15**. The corrected decoder
and continuous comparison are post-registration analyses.

## Can the six readers track the change?

[Separate registration](https://github.com/DeepNeuron/open-recursion/commit/636abb384eb995a72f80497e55bd92a880e5e08a)
· [Prompts](panel.py) · [Raw digits](observations.csv) · [Decoded answers](observer.json)

After deriving the bounds, we froze 126 fresh-context questions. Each reader
saw the same three readings, target and rotating code menu in each class.
A second arm included the correct minimum explicitly. No feedback or tools.

| Arm | Known linear /18 | Nonnegative /18 | Signed /18 | Correct three-class blocks /18 |
|---|---:|---:|---:|---:|
| Derive | 7 | 6 | 5 | 0 |
| Answer supplied | 6 | 6 | 5 | 0 |

All 18 copy prompts passed. In 14/18 unaided and 15/18 supplied blocks
the reader chose one answer across all classes. No role cleared the
supplied-answer gate. H-8104 is **inconclusive**. This design cannot
isolate reasoning from code translation or prompt comprehension.
Six role names share three checkpoints. Repeated menus are correlated.

## Reproduce

From the repository root use Python 3.12 and Lean 4.19.0 on PATH.

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi003/check.sh
python -m research.agpi003.census
```

The shell runs Lean, raw observer replay, both full census checks and
the physical controls. Lean does not certify the enumeration or model
outputs. Both implementations have the same author. External verification
remains open. For fresh supervised collection, use the pinned setup and
compilation in [the digit probe script](../parallax/wild/rerun.sh). Replace
its final Python command with
`python -m research.agpi003.collect "$work/probe" "$work/weights" /tmp/fresh-agpi003.csv`.
Use a new file. The collector follows AGPI-001. The three weight digests
are pinned in calibration/hermes_desk/collect.py. Choices use the maximum
among digits 0,1,2 rounded to millionths with ties to the lower digit.
