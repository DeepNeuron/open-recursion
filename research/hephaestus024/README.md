# HEPHAESTUS-024 — The Geometry of Instrument Invention

**Can an intelligence invent an instrument that reveals a distinction all its existing instruments erase?**

Four coherent beams arrive together. Each has amplitude +1 or −1. Flip
the sign of beam D and every individual brightness meter still reads 1.
The search has to build a device that notices the change, even if one
output goes dark and is flagged as missing. Its only data are the names
of the surviving ports in order from dimmest to brightest.

The answer depends on where the inventor can intervene. **Access to the
waves before detection** makes the relative signs observable. Access
only to old readings leaves them invisible, even with adaptive queries.
We supplied a component menu, an error model and the goal of separating
every relative sign pattern. The solver chose the connections. This is
a synthetic design study. No optical hardware was operated.

## Try the invented instrument

The protected design forms a four-beam loop. Every link goes to a pair
of detectors. One receives the difference and one the sum.

| Beam pair | Difference port | Sum port |
|---|---:|---:|
| C, D | 0 | 1 |
| B, C | 2 | 3 |
| A, B | 4 | 7 |
| A, D | 5 | 6 |

Equal signs make the sum bright and the difference dark. Opposite signs
reverse that order. Losing one port can spoil one link. The other three
still form a path through all four beams. Take A as positive and propagate
the signs along that path. Flipping all four together remains invisible.

Here is an example with port 0 lost on the first reading and port 7 lost
on the second. Run from the repository root.

```sh
python -m research.hephaestus024.read 2 4 5 1 3 6 7
python -m research.hephaestus024.read 2 4 5 1 3 6 7 --after 1 2 4 6 0 3 5
```

The first order gives effective signs `++++`. The second shows that D
changed relative to A. The [decoder](read.py) rejects duplicate ports,
orders outside the model and more than one loss. It checks all the
comparisons, including comparisons across links.

A possible ideal layout splits each beam equally between its neighbors,
then mixes each pair on a balanced sum/difference coupler. The physical
amplitude at a port is half the signed sum in our units. For the eight
rows $W$ in [plans.json](plans.json), $W^T W = 4I$, so the normalized
map $W/2$ preserves total power. Path lengths, phase locking, bandwidth,
detector matching and shot noise would need separate engineering.

## What the search found

Each row has four coefficients from −1, 0 and +1. The all-zero row is
excluded. Negating a whole row changes no magnitude, leaving 40 possible
ports. The detector ranks perturbed **magnitudes** after one common
strictly increasing response. Squaring nonnegative magnitudes preserves
their order. Ties can break either way. Errors can differ arbitrarily
between ports, including coordinated worst cases. Loss is flagged before
ranking. A silent replacement is outside that guarantee.

The objective minimizes the number of distinct ports, then the total
number of nonzero taps. Each row uses the same nominal amplitude scale.
The price counts neither optical losses nor routing components.

| Setting | Minimum ports | Minimum taps at that size | Cheaper banks ruled out |
|---|---:|---:|---:|
| Exact magnitudes, intact | 4 | 7 | 11,209 |
| Error strictly below 1, intact | 5 | 14 | 427,546 |
| Error strictly below 1, one flagged loss | 8 | 16 | 23,511,933 |

The five-port solution uses C−D, B−C, B−D, A−B−C−D and A+B+C+D.
The protected optimum uses only two-beam comparisons. All minima are
within this menu of fixed, distinct rows. The search does not establish
optimality for general optical networks or unequal gains.

[The synthesizer](synth.py) represents each comparison by the pairs of
worlds it separates. It removes a symmetry by fixing one minimum-weight
row. Permuting and reversing input paths can take any such row to the
first one of its weight, merely permuting the eight scene classes. With
one loss the comparison masks must still cover all pairs after each
possible deletion. At least four surviving ports are needed because
three ports give only six orders.

A [second implementation](budgets.cpp) independently generates the
40 rows from disjoint sets of positive and negative taps. It enumerates
every cheaper nonempty bank without the search symmetry reduction and
tests whether a common sorting key survives. Its [counts](budgets.txt)
are checked combinatorially. Both programs use the mathematical criterion
below. A separate [permutation replay](replay.py) avoids that criterion
and tests feasibility directly.

## Why ranking is enough

Let $x_i$ and $y_i$ be the nominal magnitudes at surviving port $i$
in two scenes. Let $r$ be the absolute error bound. A reading can take
any value in $[\max(0,x_i-r),x_i+r]$. A ranking is feasible exactly
when it respects every strict inequality forced by those intervals.

To see sufficiency, go from dim to bright, assigning each port the
maximum lower endpoint encountered so far. If this ever exceeds the
current upper endpoint, an earlier port had to be strictly brighter
than the current one. Necessity follows directly from the intervals.

**Two scenes are distinguishable exactly when some two ports reverse
their forced order.** For some $i,j$ we need both

$$x_i+2r < x_j \qquad\text{and}\qquad y_j+2r < y_i.$$

Otherwise sort by $x_i+y_i$. If the first inequality holds and the
reverse one fails, then $y_i-y_j\le 2r$, so the sum key strictly
increases. The same argument holds with the scenes exchanged. Any
tie refinement of this common key is feasible for both. This gives a
collision witness as well as a design rule.

All nominal magnitudes are integers. At $r=0$ the required gap is 1.
For $1/2\le r<1$ it is 2. A design that succeeds there also succeeds
for smaller errors. The threshold is sharp. Change the sign of one
input. Every port's signed sum changes by at most two and the magnitude
changes by at most two. At $r=1$ the midpoint of the two magnitude
vectors can be reported in either scene, even with the entire menu,
exact numerical readout and no lost ports.

## Attempts to break it

| Replay | Orders considered | Unique | Ambiguous | Impossible |
|---|---:|---:|---:|---:|
| Four ports at zero error | 24 | 24 | 0 | 0 |
| Four-port design at half a unit | 24 | 0 | 24 | 0 |
| Five robust ports | 120 | 84 | 0 | 36 |
| Eight protected ports intact | 40,320 | 4,608 | 0 | 35,712 |
| One flagged loss, all eight positions | 40,320 | 9,216 | 0 | 31,104 |
| Two flagged losses, all 28 pairs | 20,160 | 8,448 | 384 | 11,328 |

An order includes its missing-port identities. Impossible orders fit no
scene. Counts are logical possibilities, not probabilities. For example,
lose ports 0 and 2. The order 4, 5, 1, 3, 6, 7 fits both `++++` and
`++−+`. [Raw report](report.json)

**Remove coherence.** Summing the powers of the individual contributions
instead of mixing amplitudes leaves just one image for all eight scenes.
Every old query also factors through the constant intensity vector.
Condition on a random tape and any finite adaptive protocol follows the
same transcript in every scene.

**Reverse an input path.** A sign error shared by all taps from one
input perfectly mimics a source change. All 32 single-input reversals
across the eight classes exhibit this ambiguity. Independent unknown
port responses would likewise destroy the shared ordering reference.

**Exploratory recovery under stable wiring.** Write each scene relative
to A as three bits. A fixed set of input inversions adds a common
three-bit mask modulo two. The mask cancels between two snapshots.
Even if the lost port changes, every fixed-wiring explanation agrees
on which relative signs changed. The regression checks all 512 ordered
scene-pair and mask combinations for two different losses. A wiring
change alone can fake a source change. Two snapshots cannot certify
that the wiring stayed fixed.

## Verification and scope

[Registration](../../prereg/PRE-9424.yaml) preceded search.
[Designs](plans.json) were frozen before replay. The two-snapshot
recovery and two-loss counts are exploratory. All checks are same-author.
The construction extends [023](../hephaestus023/README.md) by changing
the physical measurement interface. It assumes access to the pre-detection
signals, known sign relationships in the couplers and simultaneous
coherent inputs. It does not derive those resources from brightness data.

Run with Lean 4.19.0, Python 3.12, pytest and a C++17 compiler.

```sh
bash research/hephaestus024/check.sh
```

- [Ranks.lean](Ranks.lean) proves the common-key criterion and conditional
  interval feasibility in doubled integer units. The real-interval argument
  above explains why the same finite gap checks apply between endpoints.
- [Cycle.lean](Cycle.lean) derives the optical link truth table and proves
  uniqueness for the eight-port construction after any one flagged loss.
- [Limits.lean](Limits.lean) proves adaptive blindness, sign ambiguity
  and the simultaneous full-menu midpoint collision.
- [Stability.lean](Stability.lean) proves the strict error guarantee with
  a common integer scale and the fixed-wiring change theorem.

The optimizer, exhaustive minima and replay counts are computational
checks outside Lean. The script checks axiom reports, regenerates the
frozen artifacts, runs the independent budget audit and executes the
[regression suite](../../tests/test_hephaestus024.py).
