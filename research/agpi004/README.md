# AGPI-004 · Discovering the Right Mathematics

**What does a change of coordinates buy experimentally?** In this synthetic
family one system costs three scalar readings. Ten systems cost 30 if their
coordinate changes vary independently, 12 if they share an unknown change,
and 10 if it is already known. The saving comes from a transferable
restriction on the laws. A solver working in the original coordinates
can exploit the same restriction.

[Registration](https://github.com/DeepNeuron/open-recursion/commit/34281cbc709a42489d55187ef0ac5b3dd1590911)
· [Math record](../../results/RES-8105.yaml) · [Reader record](../../results/RES-8106.yaml)
· [Proofs](Shear.lean) · [Census](census.json) · [Mask attack](attack.json)

Two failures matter. The broader polynomial search returned several answers
in 16 of 192 worlds. And none of six frozen roles qualified. All four exact
template hits came from roles repeating the same proposal across all cases.

## From raw dynamics to a diagonal map

Take a resettable discrete system with integer states. Its next state is

    x' = 2x
    v' = F(x,v) = b v + c x^p
    c  = (b − 2^p) k

The gain b ranges from 9 to 24, the power p is 2 or 3 and k ranges from
1 to 6, all integers. One reset yields one exact scalar. The only allowed
readings are B = F(0,1), C = F(1,0), D = F(2,0). Predict T = F(3,1).
These expanding maps model an identification problem over finite horizons.
No claim of physical stability or realistic sensor precision is intended.

For example, suppose B,C,D are 16,48,192. The ratio D/C is 4, so p = 2.
Then k = C/(B−4) = 4. Set z = v + 4x². The nonlinear coupling cancels.

    z' = 16v + 48x² + 4(2x)² = 16z

In general (x,z) evolves as (2x,bz) for z = v + k x^p. Keep x and
subtract k x^p to recover v. The inverse works at every step.
[Direct recovery](discovery.py) uses the specified single-power family.
It identifies all 192 triples, predicts all 3,072 target transfers
(including the original gain) and matches 18,432 five-step trajectories.
A single B on a new system with the same shear gives

    T = B + (B − 2^p) k 3^p.

This identity also gives a raw-coordinate predictor. Re-encoding existing
data by a known bijection preserves precisely which worlds agree. Choosing
a different encoding in each world using its hidden parameters would
silently grant the solver additional information.

## Why every cheaper adaptive plan fails

For m ≥ 1, count all calibration probes. Each b can vary independently.

| What is shared | Achievable worst-case minimum | Strategy |
|---|---:|---|
| Independent unknown (p,k) | 3m | B,C,D everywhere |
| Common unknown (p,k) | m+2 | B everywhere and C,D once |
| Common known (p,k) | m | B everywhere |

Follow any deterministic strategy on m copies of (16,2,4). Each has
T = 448. Repeats give no new information. An unmeasured system can
change its b alone, changing its target. Every incomplete local subset
of probes is contained in at least one of these pairs.

| Kept pair | Rival (b,p,k) | Rival T |
|---|---|---:|
| B,C | (16,3,6) | 1312 |
| B,D | (16,3,3) | 664 |
| C,D | (20,2,3) | 452 |

With independent shears, change the first incompletely measured system.
With a shared shear and fewer than m+2 probes, either a system was missed
or at most one system got a pair and the others got singletons.
Choose the pair's rival (any row if no pair) and use its (p,k) everywhere.
For each singleton choose the following local b.

| Rival (p,k) | B only | C only | D only |
|---|---:|---:|---:|
| (3,6) | 16 | 16 | 12 |
| (3,3) | 16 | 24 | 16 |
| (2,3) | 16 | 20 | 20 |

The full transcript agrees, so the strategy takes the same branch and
returns the same answer. The rival targets differ. The proof is worst
case, not a claim that every world needs this many measurements.
[An independent implementation](attack.py) constructs observations from
the diagonal dynamics and tests all 584 subset plans for one through
three systems under each sharing assumption. Its histograms count
certificates on this hard transcript only.

## When a convincing coordinate fails

The registered [search](discovery.py) tries 2,197 polynomials
q(x) = ax + dx² + ex³ with integer coefficients from −6 to 6. Test each
by applying z = v + q(x), evolving z and undoing the change. Only
B,C,D enter the fit. This search allows more terms than the generative law.

| Matching coordinates per world | 1 | 2 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|
| Worlds | 176 | 4 | 4 | 4 | 4 |

Every one of the 52 spurious matches fails the withheld target.
At B,C,D = 10,12,48 the true q = 2x² predicts 118. The false q = x+2x³
predicts 142. Both fit exactly. The latter induces a mixed-power law,
excluded by the single-power assumption. Filtering by that assumption
recovers all 192. We conservatively record H-8105 as refuted on the
unqualified polynomial recovery criterion. The three cost predictions
hold for the declared single-power family.

**Follow-up after registration.** With two distinct known gains b and g
and a truly shared polynomial, add C from the second system. Since
C(b) = b q(1) − q(2), subtracting C(g) fixes q(1), hence q(2). Then
D(b) fixes q(4). Together with q(0) = 0 these determine the cubic.
Lean proves uniqueness without the coefficient cap. All 2,880 ordered
distinct-gain comparisons pass. This extra C costs a reading above the
shared single-power plan. Equal gains cannot supply this difference.

### Boundaries of the result

* **Transfer failure.** Switching from (16,2,4) to (16,3,6) preserves
  both B and C. Reusing the old rule predicts 448 where the answer is
  1312. The shared-shear promise needs independent justification.
* **Lossy projection.** At (16,2,4), states (1,0) and (0,4) both give
  z = 4. Their next v values are 48 and 64. Keeping z alone is unsafe.
* **Resonance.** Outside the grid, v' = 4v + x² cannot be diagonalized
  by v + kx². At x = 1 this would require 1 + 4k = 4k.
* **Meter dependence.** Allow one high-range exact reset F(32,1).
  Its residue modulo 1024 gives b. After removing b and dividing by
  1024 the remaining values are (b−4)k or 32(b−8)k. Since
  6(b−4) < 32(b−8) on this grid, one reading identifies all 192 laws.
  The registered lower bound depends on restricting the sensor menu.

## What the six readers actually did

[Questions](panel.py) · [Raw scores and text](panel.csv) · [Scorer](score.py)
· [Detailed report](report.json) · [Lean replay](Replay.lean)

Six desk roles share three small frozen checkpoints. Each saw six selected
triples, the raw family, the doubling rule and the desired eigenvalue.
The free arm requested v plus a polynomial through degree three. The
template arm supplied v+k*x^p and asked for each digit independently.
Separate questions asked how many readings suffice with and without
known (p,k). No feedback, training or tool access. These are isolated
questions. We computed transfers from their outputs externally.

| Test | Result |
|---|---:|
| Copy digits / copy expression | 36/36 and 1/6 |
| Correct minima with answers supplied | 12/12 |
| Unaided unknown / known minimum | 0/6 and 6/6 |
| Free expressions parsed / valid normalized / exact | 12/36, 0/36, 0/36 |
| Correct p / k / joint | 13/36, 8/36, 4/36 |
| Exact target transfers from free / template outputs | 0/576 and 66/576 |
| Passed all requirements | 0/6 |

All six answered one for both unaided budgets. Five roles returned a
constant digit pair across all six cases. Four of them hit one case each.
Those four hits account for 64 of 66 transfer successes. Two incorrect
proposals coincided at one gain each. No evidence of reliable discovery
by these readers. H-8106 is refuted under its registered controls.
Only one role copied the free expression. Format and comprehension
remain plausible confounds. These are correlated observations.

## Reproduction and verification scope

From the project root with Python 3.12 and Lean 4.19.0 on PATH, run

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi004/check.sh
```

Lean checks the integer conjugacy and inverse, recovery, recoding,
lower-bound combinatorics and witnesses, alias, projection, resonance
and the two-gain lemma. The deterministic transcript argument is above.
Python runs the finite census, trajectory checks, subset search and free
expression scoring. A second Lean program reads the initial digit logits
and agrees with Python per role on counts, slots and structured transfers.
No proof of inference provenance or external reproduction is claimed.
Both implementations share an author.

The collector uses the [AGPI-002 probe](../agpi002/probe.cpp) and its
bounded first-line grammar. Decode the hex field after removing the first
h. Greedy completions end at newline, EOG or 40 tokens. Invalid outputs
miss. Digit decisions take the highest logit among all ten digits rounded
to millionths, lowest digit on ties. For a fresh supervised collection
follow the pinned b6062 setup and compile command in
[AGPI-002](../agpi002/README.md#reproduce), then run

```sh
python -m research.agpi004.collect "$work/probe" "$work/weights" /tmp/fresh-agpi004.csv
python -c 'from pathlib import Path; from research.agpi004.score import report; print(report(Path("/tmp/fresh-agpi004.csv")))'
```

Use a new output path. The collector checks the three pinned weight
digests. CPU kernels can affect logits.
