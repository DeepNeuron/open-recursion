# ANABASIS-004 · The Geometry of Joint Discovery

**Can two solvers turn a shared mistake into a testable theorem?**
In this bounded experiment they did. A polynomial solver and a lookup
table solver both preferred rounding halfway cases upward. One native
addition contradicted them. Combining their separate records with that
measurement forced a symmetry neither local record could establish.

[Preregistration](../../prereg/PRE-9320.yaml) ·
[Forecast committed before the holdout](https://github.com/DeepNeuron/open-recursion/commit/d7da803f489c68b83240604a4a49e19988b39034) ·
[Raw measurements](observed.json) · [Report](../../results/RES-9320.yaml) ·
[Lean proofs](Reflection.lean)

## The decisive addition

Start at 1 and call the gap to its next larger binary64 neighbor one step.
Move up two steps. Add half a step. The choices are to stay at step 2 or
advance to step 3. Both solvers initially preferred 3. The instrument
returned **2**. Earlier, starting at step 1, a half step had rounded up to 2.
The same increment behaves differently at adjacent starting points.

[The instrument](meter.c) constructs a positive normal binary64 base
directly from its exponent and fraction bits. It adds a volatile runtime
operand and reports the change in encoding. For exponent e the spacing
is 2^(e−52), base offset n is in whole steps, and addend d is in quarters
of a step. The first run used GCC 14.2.0, x86-64, with a scalar `addsd`
instruction in the compiled program. No hardware identity or absence
of virtualization is assumed.

## What the solvers learned

Let k = 4n + d be an integer number of quarter steps from the origin.
We supplied a common coordinate system and a **period-eight** hypothesis
class. The unknown increment f is 0 or 1. The two solvers span the same
256 functions, once as multilinear polynomials over three bits modulo
two and once as eight-entry truth tables. They share candidate functions
by comparing their outputs. The preference for half-up is a supplied
default, never evidence.

| Compatible functions | A | B | Intersection |
|---|---:|---:|---:|
| Private seed records | 32 | 16 | 2 |
| With the same public measurement | 16 | 8 | 1 |

The split deliberately leaves one context unobserved. Given two remaining
functions, [the planner](discovery.py) minimizes the larger answer branch
over 16 candidate additions. Only (n,d) = (2,2) and (4,2) split the pair.
Lexicographic order selects (2,2). The new increment table in increasing
residue order is 00010011. A single solver with the pooled record would
also suffice. The claim concerns complementary evidence at this budget.

The search tests all eight reflections of the signed error, one for each
axis parameter b. Define

$$
R(k)=\lfloor k/4\rfloor+f(k),\qquad E(k)=4R(k)-k.
$$

Only **b = 0** satisfies E(i) = −E(b−i mod 8) at every residue.

| Quarter-step residue | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Learned error | 0 | −1 | −2 | +1 | 0 | −1 | +2 | +1 |
| Half-up error | 0 | −1 | +2 | +1 | 0 | −1 | +2 | +1 |

The difference between the two rows is one entry. It determines whether
the two halfway errors cancel or reinforce each other.

## What Lean proves

For **all natural** i,j, the recovered arithmetic model satisfies

$$
i+j\equiv 0\pmod{8}\quad\Longrightarrow\quad
4(R(i)+R(j))=i+j.
$$

* `identify` and `earned` derive the model and symmetry from periodicity,
  the two records and the probe. `unique_axis` excludes the other seven axes.
* `nearest_iff` identifies the output as a nearest lattice point with
  ties to the even endpoint. The evidence proof does not require that
  rule as a premise.
* `shared_mistake` and `neither_alone` supply concrete alternative models.
  The first fits both initial records. The others fit each private record
  plus the public experiment but violate symmetry.
* `finite_limit` changes just k = 154, corresponding to n = 38, d = 2.
  It fits every measured coordinate but breaks both the period assumption
  and the law. This is a mathematical countermodel, not a further reading.

The kernel checks the arithmetic implications. It does not establish the
behavior of the processor, compiler, or an unobserved physical input.

### Two proofs with the same statement

Following [ANABASIS-003](https://github.com/DeepNeuron/open-recursion/pull/404),
we used a separate LeanDuet control for evidence provenance. The two audit
declarations include the same hypotheses, including an optional oracle
specification. The [saved projection](projection.json) confirms statement
equality. `viaData` uses slots 1–4 (period, A, B, probe). `viaSpec` uses
only slot 5 (the specification). Only the former demonstrates learning
from observations. The actual discovery theorem `earned` omits the oracle
entirely. Dependency here means use by these particular proof terms.

## Frozen tests and attempted falsification

The two solvers generated identical [predictions](forecast.json) before
the new additions. Each exponent row stores 128 increments, ordered by
n = 6 through 37, then d = 0 through 3. All raw rows are retained.

| Exponent | Inputs | Joint misses | Half-up misses | Reference misses |
|---:|---:|---:|---:|---:|
| −500 | 128 | 0 | 16 | 0 |
| −53 | 128 | 0 | 16 | 0 |
| 0 | 128 | 0 | 16 | 0 |
| 52 | 128 | 0 | 16 | 0 |
| 500 | 128 | 0 | 16 | 0 |
| **Total** | **640** | **0** | **80** | **0** |

The [reference](audit.py) compares integer distances to the neighboring
lattice points and breaks ties by parity. Tests also check exact rational
rounding. These checks share the input design. The 640 inputs are new
operands but repeat eight residue classes. They test extrapolation to
other scales and offsets, not 640 independent laws.

Substituting the default's answer for the shared reading leaves **one
unanimous but wrong** explanation, half-up. It fails on 80 inputs and
supports no signed reflection. A single shared measurement can create
false certainty even with different internal representations.

This is a preregistered rediscovery of familiar rounding behavior. The
author knew the usual rule, selected the withheld context and supplied
the reflection grammar. The program chose a separating query and searched
that grammar. No claim of historical novelty, training, independent
external reproduction or general discovery ability follows.

## Reproduce

Use Python 3.12 and Lean 4.19.0 with Std. From the repository root:

```sh
bash research/anabasis004/check.sh
python -m pytest tests/test_anabasis004.py -q
```

The first script replays the records, verifies the pinned forecast,
connects its table to the Lean definition, checks the proofs with
warnings as errors and prints their axiom dependencies. The tests need
pytest. To regenerate the optional dependency projection, pass an absolute
path to a clean trusted checkout of
[DeepNeuron/leanduet](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
at the linked revision to `check.sh`. This executes that project's Python
and Lean code and requires Lake.

For a **separate native replication**, use GCC with binary64 double,
nearest mode and the usual binary64 encoding. Pass a fresh absolute output
path to the script. It compares the seed and prediction record before
collecting the holdout. Preserve any disagreement for review.

```sh
bash research/anabasis004/replicate.sh "$(mktemp -d)/observations"
```
