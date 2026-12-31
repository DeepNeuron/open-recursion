# AGPI-Zero 009 — The Geometry of Evolutionary Memory

When does it pay to keep more information than you expect to need?

[008](https://github.com/DeepNeuron/open-recursion/pull/442) supplied a temporary flag and a conversion rule.
Here the environment supplies the timing and a price for activity.
All memory contents, updates and predictions vary. We ask whether selection
can independently arrive at the same **behavior** across populations.

**Conditional yes.** All 576 optimal four-state tables keep four histories
distinct until a hint arrives. Each then compresses them into three states,
with a different pair merged for each hint. In 32 selected populations, all
final champions did this and 31 reached the minimum. Neither happened for
any of the 32 neutral champions.

There is one register. The experiment gives it persistence, a hint event
and a chance to update. It cannot demonstrate the origin of persistence,
an internally timed consolidation process, distinct biological stores,
or a human evolutionary trajectory. Selection acts on whole tables. The
three measured behaviors can be consequences of the same decision.

## Replay

From the repository root with Python 3.12 and Lean 4.19.0 Std, run

```sh
bash research/agpi_zero_009/check.sh
python -m pytest tests/test_agpi_zero_009.py -q
```

The first command regenerates and compares [report.json](report.json),
checks the reverse search and runs [Lean](Evolution.lean). The simulator uses
only the Python standard library. All input data are the eight rows below
and the registered seeds. There are no weights, corpora or external services.

[Hypothesis](../../hypotheses/H-8466.yaml) · [Plan](../../prereg/PRE-8466.yaml) ·
[Record](../../results/RES-8466.yaml)

## A winter with two caches

Each cache has one fair, independent bit of information. An individual
sees both once. After encoding them, an independent fair hint names A or B.
The eventual question names the hinted cache 39 times in 40. On the
remaining occasion it asks about the other cache and an error costs twice
as much. The hint predicts **which question**, never the answer.

A type is four unrestricted functions. For K = 4 its 16 digits give the
initial state for each history, the new state for each old state under A,
the same under B, and the two-bit prediction for each final state. A is
the low bit, B the high bit. No side channel carries the hint to readout.
Only the requested prediction counts in a particular encounter.

For each history and hint add 1 for a nonzero early state and 4 for a
nonzero late state. Add 39 for an incorrect hinted answer and 2 for an
incorrect other answer. This is an integer score summed over eight rows.
Equivalently the expected loss per encounter is the score divided by eight
with ordinary error damage 40 and surprise damage 80. Lower is better.
Zero is a cheaper physical state and can predict any pair. This price
asymmetry is a strong assumption. Equal prices for all states at each
stage just add a constant to the free-storage control.

An optimum with identity encoder and readout has the following complete
trace. The first and last columns of state values are in decimal.

| History BA | Early | After hint A | After hint B |
|---|---:|---:|---:|
| 00 | 0 | 0 | 0 |
| 01 | 1 | 1 | 0 |
| 10 | 2 | 0 | 2 |
| 11 | 3 | 3 | 3 |

The A hint makes 00 and 10 indistinguishable. B separates that pair and
merges 00 with 01 instead. With A = 1 under hint A, an active state is
already needed. Keeping B then costs nothing extra. The optimum forgets
only where forgetting saves resources. It answers all eight indicated
questions and six of eight surprise questions correctly. The unconditional
error probability is 1/160. Perfect recall costs 30. Optimal selective
recall costs 6 early + 16 late + 4 damage = **26**.

## Why this holds for every optimum

An indicated error alone costs 39, above the exhibited 26. Correct answers
under either hint require an injective encoder, costing at least six.
Measure each input bit relative to the corresponding prediction at zero.
If the hinted bit differs, activity costs at least four and equality
requires both answers correct. If it agrees, zero costs at most two and
every active state costs at least four. Each branch therefore costs at
least 0 + 2 + 4 + 4. Equality forces the displayed pattern up to relabeling.

Lean proves invariance under this coordinate change, the lower bound,
attainment, early separation, indicated accuracy, the optimal update
condition and a different merger for each hint. The union of required
active predictions contains all three nondefault pairs. Both encoder and
decoder must be permutations. Their choices fix every update entry,
giving 24 × 24 = 576 optima. Counting, controls, capacity and population
statistics are computational checks outside the Lean theorem.

## Attempts to break the result

| One change at K = 4 | Minimum | Optimal tables | With joint behavior |
|---|---:|---:|---:|
| Primary | 26 | 576 | 576 |
| Same update for both hints | 30 | 576 | 0 |
| Free storage | 0 | 576 | 0 |
| Equal question weights 20 and 20 | 30 | 576 | 0 |
| Surprise damage weight raised to 8 | 30 | 576 | 0 |
| Late activity price raised to 50 | 164 | 1,048,576 | 0 |

At high surprise damage, paying for perfect recall wins. At late price
50, even the worst damage of 41 is cheaper than activity. Storing anything
early then wastes resources. Absolute scores across different loss rules
have different meanings. The shift in behavior is the comparison.

| Available states | Hint after encoding | Hint also available before encoding |
|---:|---:|---:|
| 1 | 164 | 164 |
| 2 | 92 | 28 |
| 3 | 59 | 26 |
| 4 | 26 | 24 |

The fourth state saves **33 versus 2**. An illustrative extra construction
cost of 10 per available state would favor four states with late information
and two with advance information. This last calculation is exploratory.
A state counts distinguishable alternatives, with no mapping to tissue
volume or neuron counts. Nature motivates the timing question only.

## Search, population dynamics and limits

[Forward search](ecology.py) covers 4^16 = 4,294,967,296 primary tables
by grouping equivalent encoders and minimizing each update entry for
a fixed encoder and decoder. It counts tied choices and unreachable
entries. With advance information the encoder may differ by hint, while
readout remains shared. [Reverse search](independent.py) instead enumerates
pairs of final maps, derives the coarsest feasible early partition and
assigns the largest block to zero. It independently scores each output bit
by weighted majority. It also constructs all 576 equality cases and
recounts 40 events per row for every champion. Both methods are by the
same author. External reproduction remains open.

The finite simulation draws 64 uniform immutable tables per seed,
keeps one elite, and fills 63 slots by size-three tournaments with
replacement and one changed digit per offspring for 80 generations.
The matched neutral arm uses constant ranks during reproduction. Both
arms report the best final score. The results describe champions, not
fixation or population averages. Selection uses expected damage in a
stationary distribution, without individual mortality or learned forecasts.
All 64 champions appear in seed order in the report. The missed optimum
at selected seed 3 scores 28 and misses three surprise cases. An exploratory
check found 45 worse and three tied single changes. Changing the last
readout digit to 2 and then the ninth digit to 3 reaches 26 via a tie.
No run was replaced.

The strongest alternative explanation survives. A resource-priced
conditional code suffices to generate the whole signature. Functional
consolidation here means retaining the indicated information through a
later interval while selectively losing another distinction. The data do
not establish three independently evolved mechanisms.
