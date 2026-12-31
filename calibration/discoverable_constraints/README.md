---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Discoverable Constraints

In [Book VII of the Republic](https://en.wikisource.org/wiki/The_Republic_of_Plato/Book_7),
Plato gives the prisoners shadows and even an echo. Suppose a prisoner
could stay inside and ask the cave questions by changing one condition
at a time. What could they discover about the machinery producing the show?

[Experimental Reality](https://github.com/DeepNeuron/open-recursion/pull/440)
assumed limits on interference. Here we ask whether the observer can
discover limits from experiments. We study **observable state capacity**,
the number of histories distinguishable by future experiments. This is
one concrete resource. It does not determine an interference rank, a
physical component count or what a mechanism could do if reprogrammed.

[Save and open the interactive cave](explorer.html). Ask which competing
account would give a different answer. Then try the hidden wheel.

## The answer depends on what “discover” means

| Goal | What the experiments establish |
|---|---|
| Refute a proposed ceiling of n states | Exhibit n+1 histories with pairwise distinguishing follow-ups |
| Learn the exact observable count of an unknown finite deterministic apparatus | Possible in the limit with resets, exact observations and a finite action menu |
| Always announce a correct finite upper bound after finitely many experiments | Impossible even if the apparatus is known to be finite |
| Certify a closed table now | Possible conditional on a predictive reading and complete action menu |
| Prove that a particular physical object exists outside | Requires excluding alternative causes of the same record |

**Convergence and knowing when to stop are different.** No device count
is supplied to the enumeration. The existence of a finite implementation
is a premise of the convergence theorem. If a finite test could also
certify that the count had stopped growing, the hidden clock below would
let it certify a false bound.

## A prisoner’s sequence of questions

### 1. Does the shadow locate its object?

Use a pinhole at lateral position a, with a screen 6 units behind it.
Under direct straight-line projection a point at lateral coordinate X
and depth Z appears at

    u = a + 6(a − X)/Z.

In the first-order experiment the interval on the screen is [−3,−1]
at a = −1 and [0,2] at a = 1. Each endpoint moves by 3. Thus 1+6/Z = 3/2.
The apparent depth is 12, lateral center 1 and width 4. This recovers a
cross section under a planar silhouette model. Interior structure and
the unseen back are unconstrained. See [pinhole geometry](https://cs.wellesley.edu/~cs307/readings-s21/Camera.html)
and [Laurentini on visual hulls](https://iris.polito.it/handle/11583/1401917).

At a flat refracting interface let r be the ratio of the screen-side
index to the object-side index. The near-axis model replaces Z by rZ.
A depth of 8 with r = 3/2 has the same apparent depth as 12 with r = 1.
This is an equality of the **approximation**. Do not treat the two as
exact optical twins at all angles.

### 2. Which experiment could disprove that approximation?

Track a point marker. Find its axis by moving the aperture until there
is no lateral displacement. Let x be the nonzero aperture offset from
that axis and Δ the displacement on the screen measured from the aperture.
For a single flat interface, Snell's law gives

    sin(θin) = x / √(Z² + x²)
    sin(θout) = sin(θin) / r
    Δ = 6 tan(θout)
    (6x / Δ)² = r² Z² + (r² − 1) x².

Two **different squared offsets** fix the intercept and slope. Adding
one to the slope gives r². Dividing the intercept by r² gives Z².
Moving from +x to −x repeats the same constraint. A third magnitude tests
the proposed law. The direct world gives 144 at offsets 1 and 2.
The depth-8 world gives 145.25 and 149. The Python tests trace the
angles independently and check the algebraic inverse.

[Optics.lean](Optics.lean) verifies uniqueness for the scaled linear
equations. The ray model is a supplied hypothesis. See OpenStax on
[refraction](https://openstax.org/books/university-physics-volume-3/pages/1-3-refraction)
and [apparent depth](https://openstax.org/books/university-physics-volume-3/pages/2-3-images-formed-by-refraction).
Introducing a lens would require a new transfer law and tests, for
example changes in focus as the screen moves. Agreement with this model
alone cannot establish the existence of glass or of a lens.

### 3. Can sound distinguish the worlds?

Send pulses to an on-axis reflector with calibrated propagation speed
one unit per tick. A steady periodic experiment observes only the phase
of one return. We assume one path, integer delays and synchronized timing.

| Candidate | Optical path depth Z in unfolded coordinates | r | Round trip | Phase mod 8 | Phase mod 5 |
|---|---:|---:|---:|---:|---:|
| Direct | 12 | 1 | 24 | 0 | 4 |
| Refracted | 8 | 3/2 | 16 | 0 | 1 |
| Folded | 12 | 1 | 24 | 0 | 4 |
| Longer | 32 | 3/8 | 64 | 0 | 4 |

The acoustic paths are independently stipulated in the toy worlds.
An eight-tick train leaves all four. A five-tick train removes the
short path. Together those phases imply exactly 24+40k ticks for
nonnegative integer k. [Echo.lean](Echo.lean) shows that **every**
finite adaptive sequence of positive integer periods still permits
arbitrarily long delays. A separately timed isolated pulse adds a new
kind of observation. Waiting for its return has no uniform finite cost
without a delay bound and a guaranteed return.

### 4. Does a path length of 12 prove an object beyond a wall at 9?

Only under further geometric assumptions. A mirror can fold the ray
path inside. A separately folded acoustic path can preserve its timing.
The model uses ideal unfolded coordinates with compensation for image
orientation. A shutter placed on the side route distinguishes this
specific folded world. An unrestricted display and speaker that reproduce
the direct world's response to every intervention remain indistinguishable.
The lab's five hypotheses are a teaching set, not an exhaustive ontology.

### 5. Would the shadows force quantum mechanics?

No. Even interference has a [classical wave description](https://openstax.org/books/university-physics-volume-3/pages/3-1-youngs-double-slit-interference).
A more demanding experiment asks two separated stations for bits a and b
given settings x and y, aiming for (a XOR b) = (x AND y). Local fixed
response tables win at most three of the four equally weighted settings.
[Correlation.lean](Correlation.lean) checks the bound and a joint
controller that sees both inputs and wins four. Averaging fixed tables
preserves the bound if their distribution is independent of the settings.

This is the deterministic core of the CHSH game. It is not a Bell
experiment, a derivation of quantum theory or a finite-sample inference.
A violation tests a conjunction of assumptions. See [Bell's theorem](https://plato.stanford.edu/entries/bell-theorem/)
and [the Nobel physics background](https://www.nobelprize.org/uploads/2022/10/popular-physicsprize2022-3.pdf).

## What can be learned without a state bound?

Assume a fixed deterministic machine, faithful resets, a finite menu of
actions and exact observations. At horizon h, enumerate every action word
of length at most h. For each prefix u, collect the readings after u
followed by every suffix of length at most h. The largest experiment has
length 2h. Count distinct vectors. This is exponential reference code.

* Two different vectors require two internal states. The same state
  under the same continuation must give the same reading.
* Increasing h preserves every earlier distinction. In a finite machine
  the attainable integer counts have a maximum, witnessed at some
  finite horizon. Every later horizon attains it.
* A finite adaptive inquiry on a dark chamber examines some longest
  word. A rival finite counter can stay dark longer than that word and
  longer than the proposed bound, then reveal a new symbol. Histories
  before the change differ in how long they must wait. The rival needs
  arbitrarily many distinguishable states while matching the whole inquiry.

[Closure.lean](Closure.lean), [Horizon.lean](Horizon.lean) and
[Capacity.lean](Capacity.lean) prove the continuation, closure, convergence
and impossibility claims. The hidden clock needs no awareness of the
prisoner's future actions.

### The hidden wheel

Two identical visual motifs yield four apparent positions per half-turn.
A click occurs once every eight forward steps. Sight alone admits a
four-state machine forever. Adding sound eventually requires eight.
With forward and backward steps the witnessed counts at horizons 0–4
are 1, 3, 5, 7, 8. With forward steps alone eight requires horizon 7.
A richer instrument can initially make a description less predictive.
The same visual phase and silence can precede different next clicks.

### What does a closed table cost to check?

If equal readings always have equal next readings for each action, the
readings are **predictive**. Start with the reset reading. Test every
action from a representative history for each reading. If all successors
are already represented, induction proves that the list contains every
reachable reading. Exploring one representative cannot verify predictivity
itself. The hidden clock even passes a one-row closure check.

For a fixed proposed table of N distinct rows, each query asks whether one
row matches. Assume arbitrary independent row truth values and a global
budget of up to f false Boolean reports. The exact minimum worst-case
number of checks for N > 0 is

    N(f + 1) + f.

Race to f+1 matching replies per row. Each contrary answer spends one
of the global f errors. For the lower bound, follow the all-good branch
while maintaining one rival per still-possible bad row. A yes answer
can retire only one unit of that work. Near the last distinction, f
false replies can still mimic the rival. [Lower.lean](Lower.lean) and
[Audit.lean](Audit.lean) prove optimality over finite adaptive trees.
The eight-state, two-action table costs 33 checks at f = 1. This price
excludes discovery, resets, primitive action costs and validation of the
predictive premise.

## Reproduce

From the repository root with Lean 4.19.0 (Std), Python 3.12 and pytest run

```sh
sh calibration/discoverable_constraints/verify.sh
python -m calibration.discoverable_constraints.cave
python -m pytest -q tests/test_discoverable_constraints.py
```

[Tests](../../tests/test_discoverable_constraints.py) include 216 unary
three-state machines checked by separate partition refinement, a minimax
query search, fault enumeration, hidden clocks, a display mimic and
independent angle calculations. Different methods, same author. The
[implementation](cave.py) and interactive lab are outside the Lean proofs.
No apparatus was tested. The work supplies hypotheses and controlled
counterexamples. It does not demonstrate an agent inventing physics
unaided from raw sensory input.
