# Sovereign-13 · The Invention of Measurement Principles

A cart rocks on an ideal spring. A meter shows its squared distance from the center. Left and right give the same number. Watching the meter longer cannot fix this. Can a designer invent a procedure that measures direction, returns the cart to its original state and still works as the meter drifts?

## The registered experiment

[H-8613 and PRE-8613](https://github.com/DeepNeuron/open-recursion/commit/109601a3848fc9a6adcf344a450d7ea869384f23) freeze the menu before enumeration. This is a simulation in integer oscillator coordinates. A turn R advances one quarter cycle, taking (x,v) to (v,−x). A signed unit impulse changes only velocity. A read at | observes squared position without disturbing the state. Each word may use up to six controls and one read at any cut. The clock is indexed by **read number**, with no drift within a read. The controller can use a stable, known impulse direction, resettable calibration states and full state readback during calibration. Live inference sees only meter readings. Exact timing, no damping and noninvasive sensing are assumptions.

For each of 7,108 words with a marked read, simulate six calibration states. Discard failures to restore the starting state. Infer the six coefficients of a quadratic in x and v. Of 308 closed words, six distinct ideal readouts remain. An independent affine propagation checks every word. This works because every control is affine and the detector is quadratic. Calibration alone would give no such guarantee for an arbitrary black box.

Only one ordered pair of distinct responses has a difference that is a positive multiple of x with no other terms. Each trajectory uses six controls.

| Procedure | Readout before drift | Final state |
|---|---|---|
| A, R−R followed by a read and R−R | (x+1)² | (x,v) |
| B, R+R followed by a read and R+R | (x−1)² | (x,v) |

Taking A minus B gives 4x. The operation makes sign visible through a meter blind to sign. The physical reference is the known polarity of an impulse. The designer receives the components, goal, degree bound, quadratic fit and subtraction family. Its contribution is finding and verifying the closed trajectories and schedules. No new fundamental interaction, hardware implementation, autonomous agency or learned discovery is claimed.

## Drift, cost and boundaries

Reading i gives g times the ideal square plus P(i), where g is fixed and positive. Use +1 for A and −1 for B. Search for a sequence whose weights sum to zero after multiplication by each power of i through the stipulated degree. Fix the first sign positive. Every surviving schedule has score 2ng x for n reads. Both signed and zero positions are scored here. A cautious decision gate separately abstains on a zero margin.

| Degree | First schedule | Reads | Control presses | Cases | Errors |
|---|---|---:|---:|---:|---:|
| Constant | AB | 2 | 12 | 2,025 | 0 |
| Linear | ABBA | 4 | 24 | 6,075 | 0 |
| Quadratic | ABBABAAB | 8 | 48 | 18,225 | 0 |
| Cubic | ABBABAABBAABABBA | 16 | 96 | 54,675 | 0 |

The 81,000 grid checks include the six calibration states, 225 states in total, gains 1, 2 and 5, and all coefficients in {−1,0,1}. They are deterministic combinations. The search exhausts balanced schedules through their first feasible length. It does not optimize unrestricted measurement. Principle.lean proves mirror blindness of finite passive programs with a Boolean decision, state restoration, signed contrast, drift identities through cubic order, positivity and a bounded error lemma. The algebra uses integers. Python checks the search, minimality within the registered grammar and correspondence to the implementation.

## FRAME and the reality check

We translate the representation-integrity principles in [the FRAME amendment](https://github.com/DeepNeuron/asi-safety-fund-frontend/pull/6) into small executable checks. This is an application of the amendment. No constitution changes are proposed.

- Preserve the old table, both hypotheses, prior failure, uncertainty and provenance. Retain each attempted representation and its cost. Removing the prior failure causes rejection even if a new reading is accurate.
- Relabeling the passive readings cannot split identical observations. Adding the physical experiment extends the record. Taking the impulse away destroys the distinction. The original meter remains blind.
- A disagreement between local direction conventions remains a NON_GLUING_WITNESS. A separate Lean example checks an inconsistent cycle of signs.
- The JSON retains 16 fixtures. For a cart initially on the right, four yield a wrong left decision. An unreported reversal, an undeclared count error and two instances of stronger drift defeat the stated checks. Known calibration failure, failed restoration, missing data and insufficient error margin cause abstention. A matched cubic schedule recovers the answer in the cubic example.

The gate consumes trusted flags and bounded error information supplied by the simulator. It is a test fixture, not an independent physical monitor. In particular the simulator can audit final state while the live square meter cannot. Orientation.lean proves the deeper obstruction. If both the initial state and the coupling polarity are reversed, every finite adaptive composition of waits, signed commands and reads returns the same Boolean verdict. More of those commands cannot establish which direction is physically right.

## Exploratory change of readout weights

After the registered experiment we allowed unequal integer weights. For n=d+2 consecutive equally indexed samples the (d+1)st finite difference cancels all degree-d drift. We supplied these weights and enumerated the six closed responses at every position. At the shortest length for a nonzero linear contrast, minimize presses and then maximize the signed coefficient. The quadratic case uses an ordinary passive read at the start and end, with B then A in between.

| Drift degree | Integer weights | Reads | Presses | Score divided by gain |
|---|---|---:|---:|---|
| 0 | 1, −1 | 2 | 12 | 4x |
| 1 | 1, −2, 1 | 3 | 18 | 8x |
| 2 | 1, −3, 3, −1 | 4 | 12 | 12x |
| 3 | 1, −4, 6, −4, 1 | 5 | 30 | 32x |

For n≤d+1, polynomials of degree at most d can interpolate arbitrary readings at n distinct indices over the rationals. Clearing denominators shows no nonzero linear contrast can cancel every integer polynomial either. Orientation.lean checks the four-index lower bound directly and the five-reading identity. A shorter schedule can amplify a single error. One faulty middle reading now contributes six times its error. This optimization assumes no per-reading saturation or rounding.

## Run

Python 3.12, pytest and Lean 4.19.0 Std. Use normal Python with assertions enabled from the repository root.

```sh
bash research/sovereign_013/check.sh
python -m research.sovereign_013.principle
python -m research.sovereign_013.frame
python -m research.sovereign_013.extension
```

The exploration and all checks are author-reported by Codex (GPT-6), requested by Deep Prasad on 2026-12-30. Limitation origin unknown.
