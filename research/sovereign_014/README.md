# Sovereign-14 · The Discovery of Invariants

Two cameras watch a cart pass three marks in time. They can disagree
about zero and which way counts as positive. Can you tell that it turned
around? Can you tell that it went east? These have different answers.

Run `bash research/sovereign_014/check.sh` from the root with Lean 4.19.0
(Std), Python 3.12 and the repository tools requirements. To inspect
the three JSON reports, run audit.py, repair.py and consensus.py with
Python. Each prints its result to stdout. The tests also replay
motion.ecanary.json. See H-8614, PRE-8614 and RES-8614.

## What the solver receives

Sovereign-13 asked for a signed measurement. Here the only supervision
is which views correspond. We supply ordered time slots, a feature family,
and the preference to retain all solutions. Those choices matter. The
system doesn't invent its own notion of a legitimate change of observer.

Take all 27 triples of −1, 0 and 1. Pair each with a shift by 2 and with
its reflection. Pass only the 54 pairs to discover.py. Each pair gives
one homogeneous linear constraint on nine coefficients of degree one or
two. Constants drop out. Exact rational elimination returns every solution
up to linear combination. No property name, step formula, chart parameter,
oracle class, negative example or audit score enters the search.
Compression adds a designer-selected zero sum of square coefficients.
It was fixed before scoring. Other bases could express the same information.

The full rank is six. The three recovered functions of positions a,b,c
are (b−a)², (c−a)² and (c−b)². Write them A,B,C. Compression gives
(A−B,A−C). For 0,1,2 this is (−3,0). For 0,1,0 it is (1,0).
Both trips move one unit twice. Only one returns home.

## What remains knowable

Let u=b−a, v=c−b. An independent evaluator groups by (u,v) up to
simultaneous negation. Steps run from −9 through 9, with three disjoint
origins outside calibration and both signs. Repeated records are deliberate.
2,166 records contain 1,083 different triples in 181 classes. This is a
finite census. Pair counts are dependent and carry no sampling error bars.
A split assigns different codes to a matched pair. A merge assigns the
same code to genuinely different motions.

| Method | Codes | Split pairs | Merged pairs |
|---|---:|---:|---:|
| Full | 181 | 0 | 0 |
| Compressed | 181 | 0 | 0 |
| Constant or degree one | 1 | 0 | 2,332,800 |
| Keep both step lengths | 100 | 0 | 11,664 |
| No mirror pairs | 361 | 6,480 | 0 |
| No translation pairs | 1,083 | 10,812 | 0 |
| Stationary calibration | 1,081 | 10,800 | 0 |
| Add one false match | 172 | 0 | 5,832 |

The counter test independently checks all 2,344,695 unordered pairs by
solving for a common shift or reflection directly. Neither finite test
can establish generalization on its own.

**Lean.** In Invariants.lean, identify and span show why six of these
particular calibration equations force any integer solution into the
rational span of the three squares. rows matches the compressed coefficient
vectors. The key identity is (A+B+C)² = 2[(A−B)²+(A−C)²+(B−C)²].
The sum is nonnegative, so the differences recover all three squares.
exactOrbit proves equality iff there is a common shift or reflected shift
for arbitrary integer triples. sufficient shows that *every* function
unchanged by those charts factors through this code, even outside the
polynomial family. The decoder is an existence result using choice.
oneFails shows why one homogeneous integer quadratic in u,v always
collides. Arbitrary encodings and finite tables need no such lower bound.
Lean checks these statements independently of the Python implementation.

## What breaks and what can be repaired

FRAME keeps the original views. REFRAME proposes a changed set of trusted
links and retests it. Earlier failures stay visible. A blank disclosure
field cannot establish that the physical assumptions hold.

- The eleven replay fixtures include five undisclosed failures. A reversed
  clock or new unit falsely splits a trip. Clipping, a drifting origin
  or independent offsets falsely merge trips. With disclosure the gate
  withholds by policy. It cannot detect these breaches from the code.
  driftingOrigin proves that requiring invariance to arbitrary per-reading
  translations makes every function constant.
- One added link declaring rest equivalent to 0,1,2 erases *every* constant
  velocity distinction in this family (poisoned). It passes every positive
  calibration check. Agreement alone is an inadequate objective.
- **Exploratory repair.** Removing each link in turn reveals exactly one
  rank drop, without using the audit labels. Removing that link recovers
  181 classes. Duplicating the bad link defeats the diagnostic completely.
  A real change of observer could also explain a rank increase. Rank alone
  cannot establish which pairing deserves trust.
- A second, stronger assumption is a known clean rank of six. consensus.py
  branches over independent sets of seven, since each must lose at least
  one member to reach rank six. It returns *all* minimum deletion sets
  within budget two. Both a duplicated and a distinct pair of replacements
  have a unique repair. Three copies exceed budget. The tied case in tests
  preserves both solutions. Search gets no identity of damaged links.
- Why redundancy helps here is checkable. For an out-of-space polynomial,
  at least one clean residual block is nonzero. Under a shift the residual
  is affine and under reflection it is linear. Fixing two variables leaves
  at most one zero among three values of the third for a nonconstant block.
  So at least 18 of 27 rows disagree. A constant nonzero block fails all.
  repair.py also checks the finite bound and a tight witness a−b.
  With up to eight replacements the true functions miss at most eight
  rows and any outsider misses at least ten. consensusGap proves the
  conditional counting argument. The search experiment only runs budget two.

Every claim concerns an ideal discrete observer. Relative turns survive
these changes. Absolute direction does not. The problem of inferring which
observers belong in the same comparison remains open.
