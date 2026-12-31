---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Self-Discovered Physics

A prisoner can predict every outward trip in the cave. Then they turn around.

[Try the experiment](explorer.html) by saving the page and opening it locally.
The first panel lets you choose the evidence. The other panels replay
predictions made before the next reading was revealed.

[Discoverable Constraints](https://github.com/DeepNeuron/open-recursion/pull/443)
asked what an observer can rule out. Here the observer must also construct
a replacement. Deep Prasad's [What If We Had Never Invented Mathematics?](https://deepprasad.substack.com/p/what-if-we-had-never-invented-mathematics)
asks how far an observer could get without inheriting our abstractions.
We can remove counting from one observer's decision procedure. We still
supply recurrence, distinguishable inputs, a goal and a space of operations.

**Prediction failure can select a new representation within a language.**
The strongest evidence here is transfer. With two home readings and a dial,
a timing law needs degree four in our grammar. Allowing reuse of the first
discovery reduces the next law to degree two. The experimenter supplies
the opportunity to reuse a rule. The successful pairing is selected by data.

## Two ways to travel without a map

Nine ports have opaque names. The fixture is a single line with home at
one end. A walk supplies one click per move followed by a stop. Record
home-to-A and home-to-B. Predict the tape for A-to-B before making the trip.

One observer can only sense which of two tapes still have clicks, consume
one head or both and optionally emit a click. It has no counter or hidden
state. On the two single-tape states it has two choices each. With both
tapes present it has six. We start with all 24 tables and discard those
whose output disagrees with the recorded trip.

| Evidence in the scripted order | Tables remaining |
|---|---:|
| First trip, empty and one click | 12 |
| Second trip, one and three clicks | 2 |
| Three more outward trips | 2 |
| Five clicks back to home | 1 |

The survivor consumes paired clicks silently, then copies the rest.
**Exactly two trips suffice if chosen well.** Give it the one-to-three
trip and its reverse. Each produces two clicks. Any single trip leaves
one solo action of the correct table untested, even if the trip is
arbitrarily long. [Tapes.lean](Tapes.lean) proves both claims and proves the
result for every pair of finite unary lengths. The proof uses numbers to
describe behavior. The controller in [words.py](words.py) only reads
emptiness and removes heads. Unary tapes already encode multiplicity.

A second observer counts the clicks. With inputs a and b and target d,
it initially settles on d = b − a. A reversed trip would demand a negative
reading. After further failures the surviving equation is d² = (a − b)².
Both observers match all 71 unseen ordered pairs. They are translatable
here. This experiment gives no evidence for mutually untranslatable physics.

**Break the cave.** Put the two ports on different branches. The same
one-click and three-click home recordings can now demand four clicks
instead of two. Feed both outcomes to either deterministic observer and
it has no valid answer. A path identifier or a different intervention
would add information that more arithmetic on the same inputs cannot.

## What the numerical observer receives

[discover.py](discover.py) receives rows of exact nonnegative rational
numbers in separate experiments. We designate a target column and supply
the input grouping, units, order, repeated measurements and noiseless
stability. Column names below are the reader's interpretation. The
search has no catalog of physics equations. [cave.py](cave.py) contains
the forward laws and the fixed splits. It does not design probes adaptively.

| Reading to predict | Frozen early rule | Frozen hits | Final equation | Final hits |
|---|---|---:|---|---:|
| Trip length d | b − a after 5 | 38/71 | d² = (a − b)² | 71/71 |
| Arrival t | d after 3 | 10/88 | vt = d | 88/88 |
| Mirror contact p | b/2 after 3 | 60/494 | (h + k)p = bh | 494/494 |
| Screen shift y | 51x/257 after 2 | 0/48 | (225 + 16x²)y² = 9x² | 48/48 |

Frozen rules are deliberately chosen early explanations. We count
abstentions as misses, including all 33 reversed trips missed by the
frozen distance rule. Each split has distinct input tuples. These are
synthetic regression checks, with shared apparatus and deliberately
selected inputs. The 701 checks are not independent physical experiments.

- **Propagation.** The learned distance and a positive rate dial v predict
  elapsed time. The simulator advances one step at a time. Timing alone
  cannot fix an absolute unit for distance and speed.
- **Reflection.** A source at (0,h) and receiver at (b,k) lie above a flat
  mirror. Equal heights hide the effect. At (b,h,k) = (3,1,2) the midpoint
  prediction is 3/2, but the contact is 1. Rearranging the final equation
  gives p/h = (b−p)/k, equal angles to the normal.
- **Refraction.** A source lies at depth 3, lateral offset x from a fixed
  crossing point. A screen one unit beyond the interface records unsigned
  displacement y. The simulator uses index ratio 5/3 and squared direction
  components. To keep both readings rational we select x = 10q/(16/9−q²)
  on two disjoint grids of q. Only x and y enter synthesis. The grid
  designer knows the law. The observer receives neither angles nor indices.
  Within this planar interpretation the fitted relation is equivalent to
  Snell's law for this setup. We have not inferred a universal law across
  arbitrary materials. The angular check uses a separate trigonometric
  calculation. See [OpenStax, University Physics III, chapter 1](https://assets.openstax.org/oscms-prodcms/media/documents/UniversityPhysicsVolume3-WEB.pdf#page=25).

## When an explanation changes

1. Predict before each reveal. An initial absence of a rule counts as an
   abstention. Keep the current prediction rule on a hit. Recompute the
   space of alternatives after every reveal.
2. Enumerate products up to total degree four, with at most two factors
   of the target. At each degree, solve the homogeneous linear equations
   for coefficients by exact elimination. Expand only when the current
   space contains no nonzero equation.
3. At the first nonempty space, try basis vectors in deterministic order
   by support, coefficient size and lexicographic order. A candidate must
   give exactly one nonnegative rational answer on every observed input.
   Withhold if none of the basis vectors works. A combination might work.
   This heuristic is incomplete in higher-dimensional spaces.
4. Only a one-dimensional space with a working rule identifies an equation
   up to scale **at that degree**. An early unique linear relation can
   still be wrong. The final degrees are 2, 2, 2 and 4. Their feature
   counts are 10, 10, 15 and 12. Identification at those degrees first
   occurs on rows 9, 9, 14 and 11 respectively. Fewer rows cannot impose
   that many independent linear constraints on coefficients. This is a
   bound on equation identification, not on predicting a specific target.

The timing transfer control uses a separate full grid of 125 triples
(a,b,v), with a,b from 0 through 4 and v from 1 through 5. The 34
degree-at-most-three columns have full rank. At degree four the rank is
64 of 65 and the relation is (a−b)² = v²t². Try the previously learned
binary rule on each of the three input pairs, keeping the spare column.
Only (a,b) admits a quadratic equation. The degree saving concerns the
next equation. It excludes the cost of building or evaluating distance.
This control does not select the split or train the primary timing replay.

## Limits and independent checks

- [Span.lean](Span.lean) checks integer linear combinations. For every
  coefficient i and pivot p the rows imply v[p] c[i] = v[i] c[p] for
  every fitting c. It checks a nonzero pivot and that v itself fits.
  Clearing denominators covers rational equations. [Laws.lean](Laws.lean)
  contains the four concrete certificates. Regeneration checks for drift.
  The translation of observations into monomial rows is Python code.
  Lean verifies the rows supplied to it, not the simulator or that translation.
- [The tests](../../tests/test_self_discovered_physics.py) rebuild powers
  in a different order and check ranks modulo 1,000,003. They also reverse
  row order, perturb a reading, replay angles, vary the material, and
  exercise ambiguous, missing and irrational answers. A one-unit change
  to the final reading destroys every equation at each reported degree.
  No noise tolerance is claimed.
- [Tapes.lean](Tapes.lean) also constructs a rival to any integer-valued
  law on any finite list of integer probes. Add the product of squared
  differences from the tested inputs. It vanishes at all of them and
  changes every fresh prediction. Even perfect agreement cannot force
  a unique unrestricted theory or prove an external physical cause.

## Reproduce from the repository root

```sh
python -m calibration.self_discovered_physics.cave
python -m pytest -q tests/test_self_discovered_physics.py
sh calibration/self_discovered_physics/verify.sh
```

The experiment uses the Python standard library. The proof replay uses
Lean 4.19.0 and Std. It checks generated certificates against the committed
file and compiles in a temporary directory. No model updates or network
access are involved.
