# ANABASIS-008 · The Geometry of Ontological Escape

**Can a solver build a richer language before its first prediction error?**
Here it can recover a pair of balances before seeing a single stall. It needs
a sensor, a candidate language and a rule for what happens at zero. Successful
observations alone leave that last rule undetermined.

**The registered conjunction was refuted.** I predicted that each private
panel would leave its smallest explanation ambiguous. Each had three
admissible individual balances but exactly one minimum cover of its own
commands. Counting individual candidates as alternative minimum covers
would hide this failure. The joint construction and its forecasts succeeded.

[Hypothesis](../../hypotheses/H-9324.yaml) · [Plan](../../prereg/PRE-9324.yaml) · [Result](../../results/RES-9324.yaml) · [Replay report](report.json)

## A distinction that matters before anything fails

For sensor readings (33, 1102), the recovered balances are (6, 7). Send
eight As, then nine Cs. The response is **11111100 111111100**. A stops
working twice, then C works seven times. At (32, 1037) the balances are
reversed. Both starts have total 13. A single total loses the distinction.

[007](../anabasis007/README.md) showed that five successful repetitions force
any matching deterministic machine with at most five states to predict
success indefinitely under that command. Now every transfer start has more
than five units on each axis. Two natural numbers with update rules describe
all starts, even though a fixed five-state machine fails on either pure run.
This changes the representation available for prediction.

## What was supplied and what was synthesized

Two native floating-point accumulators sit x and y grid steps below the next
power of two. A adds three quarters of the original spacing to the first,
C to the second and B to both. When spacing doubles the increment rounds
away. The instrument reports whether either value moved. For calibration
only it exposes the following scrambled readings before and after each step.

    u = 2x + 3y
    v = u² + x + y

The author designed this transformation. [The solver](infer.py) receives
integer readings, command labels and move bits. It has no instrument or
schedule imports. It searches integer combinations of u, v, u², uv and v²
with coefficients from −5 to 5. Each balance must be nonnegative on the
observed points. Each command has a fixed observed decrement of zero or one
per balance. Each balance must be used, and each observed command must spend
at least one balance in the selected family. We minimize the number of
balances. The zero anchor excludes free constants. A second algorithm
enumerates response signatures and solves rational linear systems by
elimination. The methods agree on all three panels and share authorship.

All 20 calibration commands moved. The left panel comprises five As and
five Bs, separately reset at (19, 9). The right has five Bs and five Cs
from (9, 19). Both use binary64 at exponent zero.

| Evidence | Active forms | Smallest family | Number of minima |
|---|---|---|---:|
| Left | X, Y, X−Y | X | 1 |
| Right | X, Y, Y−X | Y | 1 |
| Pooled | X, Y | X and Y | 1 |

Each observer's minimum is a different projection. The pair is their
union, so the experiment does not show creation of an axis unavailable
to either observer. Supplementary testing on the 36 pure B runs found
18 errors for the private left minimum and 12 for the right.

| Inferred form | A spends | B spends | C spends |
|---|---:|---:|---:|
| X = 3(v−u²)−u | 1 | 1 | 0 |
| Y = u−2(v−u²) | 0 | 1 | 1 |

During transfer the predictor receives one initial sensor pair per reset.
It streams commands and never sees future symbols, trial length, subsequent
measurements, precision or exponent. Each targeted positive balance spends
one unit. Any successful spend emits 1. **Independent saturation at zero
was supplied.** A competing law that always reserves one unit and another
requiring both debits for B have identical effects throughout calibration.
At (1,0), BA produces 10, 00 or 01 respectively. More successful examples
strictly inside the safe region cannot resolve that disagreement.

## Prospective transfer

[Registration](https://github.com/DeepNeuron/open-recursion/commit/2b015b8ff2a760ddb3ba82e6fa835d016c38e90b)
preceded collection. An initial preflight wrongly required an exact binary32
copy even in binary64 mode. It exited with code 4 before any command or
observation. The [empty output](preflight-empty.txt) is retained. The check
was restricted to binary32 mode. No inputs, budgets or endpoints changed.
The [forecast commitment](https://github.com/DeepNeuron/open-recursion/commit/8734c060cd57ed498f70b0b22713ff0bc079ea2b)
pins the ordered trial schedule and five bit streams after calibration and
reset-only readings, before the first transfer command.

The transfer crosses six starts, seven words, binary32 and binary64, and
exponents −60, 0 and 60. A separate integer oracle counts each component's
requests. All 252 trials matched the oracle. **120 trials contained a stall
followed by a later move.** These are repeated settings of one mechanism.

| Method | Wrong bits of 40,320 | Wrong trials of 252 | Wrong first-stall indices |
|---|---:|---:|---:|
| Synthesized pair with supplied boundary law | 0 | 0 | 0 |
| Always moves | 22,806 | 252 | 252 |
| Single pooled countdown | 1,506 | 180 | 180 |
| Atomic B | 4,332 | 138 | 132 |
| Reserve one unit | 444 | 252 | 234 |

Some words are functions of the starting distances. To remove that cue,
one fixed 600-command word was also used at all six starts. The six
responses were distinct in each setting. Without the initial sensor or any
other start identifier a deterministic predictor making one common forecast
must miss at least five traces. Even the best bitwise hindsight forecast
misses 294 of 3,600 bits per setting.

## What Lean checks

- [Escape.lean](Escape.lean) uses six of the observed transitions. Taking
  successive differences eliminates the v² and uv terms and forces the u²
  coefficient to be the negative of the v coefficient. The B debit equals
  the sum of A and C debits. Nonzero binary signatures then force X or Y.
  This holds over all integer coefficients, beyond the search box.
- [Dynamics.lean](Dynamics.lean) verifies inversion, arbitrary-word forecasts
  under the stated dynamics, distinguishability of different stocks,
  agreement in the interior and divergence at the boundary. No common
  total order makes every command's move guard increasing. A nonmonotone
  encoding could still pack both numbers into one.
- [Bridge.lean](Bridge.lean) applies the actual 007 theorem to each axis.
  The replay checks that the six proof rows and both learned forms match
  the archived data, including all 20 safe transitions and six new starts.
  Lean does not verify the Python search implementation, C execution or
  physical premise. Private minimum enumeration is computational.
- A supplemental [LeanDuet projection](projection.json) compares two proofs
  of the same axis identity. Both use the joint fit in slot 4. One uses
  spending under A (slot 5), the other conservation under C (slot 6).
  The common fit makes the proofs dependent.

## Reproduction

Run from the repository root with Python 3.12, Lean 4.19.0 Std and pytest.

```sh
bash research/anabasis008/check.sh
python -m pytest tests/test_anabasis008.py -q
```

To include the optional dependency comparison, pass the absolute path of a
clean trusted [LeanDuet checkout](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
at that revision to the script. This runs its Python and Lean code with Lake.
To repeat the native measurements separately with GCC, use a fresh path.

```sh
cd research/anabasis008
python experiment.py seed /tmp/new-008
cmp seed.json /tmp/new-008/seed.json
python experiment.py transfer /tmp/new-008
cmp observed.json /tmp/new-008/observed.json
```
