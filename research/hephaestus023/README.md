# HEPHAESTUS-023 — The Geometry of Experimental Invention

**Can an intelligence invent the experiment that exposes an unknown unknown?**

Give a learner two buttons, a noisy sensor and a description of the old
machine. With either button alone, every change of label is possible.
Which sequence should it try, and which feature of the raw bits should
it measure? The learner gets no sample from the new source and no rival
mechanism to fit.

On machine 2 it proposes three separate experiments. Read the sensor,
press the indicated buttons from left to right, then read again. Start
a fresh trial for each row. The old machine can start in any state.

| Buttons | Label changes the old machine cannot make here | One way a reactive source can hide |
|---|---|---|
| AA | 1 → 2, 2 → 1 | swap 0 and 1 |
| AB | 1 → 0, 0 → 2 | swap 1 and 2 |
| BA | 0 → 1, 1 → 2, 2 → 0 | cycle 0 → 2 → 1 → 0 |

Together the rows rule out all six changes. Any **fixed** distribution
over label pairs that puts positive mass on a change will violate some
row in expectation. Six presses suffice. The shortest single sequence
needs nine. For a source that can see the command first, take a uniform
initial label and apply the last column. Both endpoint distributions
stay uniform. Every pair it produces is allowed for that command.
Even the entire distribution of raw readings can be matched by the
old machine, which may mix starts separately for each command.

The key question is **when the source commits to a joint law**.

## What was invented?

HEPHAESTUS-002 studied experiments for named rival models.
[HEPHAESTUS-022](https://github.com/DeepNeuron/open-recursion/pull/509)
supplied a way to hold a setting across two readings. Here the learner
must build a useful intervention from the available operations and
derive a signed score on the sensor outputs. The author supplied the
language, calibration, objective and class of observable pairs. The
search can expose a discrepancy without explaining its cause or
inventing a new sensor.

Each of three labels has three mobile states and one fixed state.
The 32 registered machines have two permutations of the mobile states.
Each takes one mobile state of each source label to each destination
label. Fixed states keep every diagonal pair possible. Each reading is
two ordered bits with success probability 1/4, 1/2 or 3/4 according to
label. Given the two labels the emissions are independent. An empty
sequence would trivially preserve every setting, so the experimental
interface requires at least one operation between readings.

[The designer](design.py) works backwards. A sequence colors each state
by its final label. Prepending an operation just looks up those colors
at the successor states. Equal colorings remain equal under every
prefix. Breadth-first search starting with the one-button sequences
therefore finds a shortest representative of every distinct pattern
of forbidden pairs. There are at most 1680 colorings here, from
9! / (3!)³ assignments. One cheapest representative per pattern is
enough because repeating it adds no exclusions. A dynamic program
keeps the cheapest suite for every union of patterns, breaking cost
ties by word count and then by names among the retained representatives.

On the primary machine the result is **BBBBBB**. The whole state returns.
This illustrates a limitation of the registered ensemble. Every finite
permutation has some positive power equal to the identity. The real
search problem here is the cost and the extraction of the observable.

### When no single experiment can possibly work

In a separate, exploratory [lossy machine](Irreversible.lean), A maps
starts 0 and 7 to the same state, and B does the same to 1 and 6.
Each pair starts with different labels. No suffix can undo a merger.
At least one starting label can change under **every nonempty word**,
however long. Yet AA, AB and BA together exclude all six changes.
This was a selected example found after scoring, outside the 32 machines.
It makes the difference between a suite and a single control a question
of possibility even with unlimited button presses.

## How a hidden change becomes visible

Write the old rows in symbol order 00, 01, 10, 11. The right table is
computed by exact elimination of the Gram matrix in the left table.

| Label | Sensor weights, divided by 16 | Decoder coefficients |
|---|---|---|
| 0 | 9, 3, 3, 1 | 3, −2, −2, 1 |
| 1 | 4, 4, 4, 4 | −3, 5, 5, −3 |
| 2 | 1, 3, 3, 9 | 1, −2, −2, 3 |

Let $R$ be the normalized sensor matrix and $D$ the decoder. Then
$R D^T = I$. For a word $w$, let $M_w(i,j)$ be 1 if the old machine
cannot move from label $i$ to $j$ and 0 otherwise. Score the two raw
symbols $u,v$ by

$$F_w(u,v) = \sum_{i,j} M_w(i,j) D_{i,u} D_{j,v}.$$

The mean conditional on labels $i,j$ is $M_w(i,j)$. By linearity the
mean on a mixture is exactly its mass on the excluded pairs. Individual
scores can be negative. Every old row gives every symbol positive
probability, so no individual reading proves a violation.

The nine product rows are linearly independent by the same decoder.
Their mixtures form a simplex. Each word permits a face of that simplex
spanned by the pairs it allows. A suite detects every detectable fixed
mixture exactly when its intersection of faces equals the intersection
over all words. Sufficiency follows by taking any positive mass outside
the intersection. Necessity follows by concentrating all mass on a
missed pair. For reactive sources that put positive mass on changes
under **each** command, one chosen word must exclude all changes, or
the source can always choose a surviving change. The table above gives
a stronger escape with uniform marginals.

## Attempts to break the result

- **Search error.** [Forward replay](audit.py) follows actual states,
  enumerates words through the proposed single-word minimum and tests
  all cuts of all shorter-than-suite strings. None of 28,192 cheaper
  nonempty suites succeeded. Costs ranged from three to eight presses.
  All 405 raw transition checks gave the predicted expectation.
- **Hidden redraw.** For each reading independently draw a setting
  from the same weights $q$. The resulting joint law is $q q^T$.
  The mass on changes is $1-\sum_i q_i^2$. With 16 tickets assigned
  across labels, all 4,800 nonpure machine/allocation combinations had
  positive total mean. All 96 pure cases gave zero. The author
  anticipated this family. Only the algorithm was blind to it.
- **Cost of restarting.** Across the 32 machines the frozen suites beat
  the best single word on 12, 5, 2, 1 and 0 machines with overheads
  of 0, 1, 2, 3 and 4 presses per experiment. This reprices the
  chosen plans without reoptimizing. Press counts compare one execution
  per word. They do not measure sample efficiency.
- **Command dependence.** All 12 multiword designs admit the uniform
  marginal attack. On machine 2, nine B presses exclude every change,
  including all such attacks with positive change mass on that word.
- **Missing information.** Making rows 0 and 1 identical lets a 0 → 1
  change mimic 0 → 0 exactly. With the original rows, move one count
  out of 256 from (10,00) to (01,00) in the middle diagonal product.
  This breaks a symmetry of every calibrated mixture while leaving
  every synthesized score at zero mean. A different statistic could
  see it. Coverage is relative to the stipulated response family.
- **Sampling noise.** For the primary experiment the equal mixture
  of the two extreme settings redrawn independently has mean 1/2
  and variance 8245/16. The largest old second moment is 609.
  At 250,000 independent trials, alarming at average score ≥ 1/4
  gives Chebyshev upper bounds of 3.8976% for a false alarm and
  3.298% for a miss on that one alternative. These are conservative
  fixed-sample bounds, not measured rates or a sequential stopping rule.

## Reproduce

From the repository root with Lean 4.19.0, Python 3.12 and pytest installed,

```sh
bash research/hephaestus023/check.sh
```

[Coverage.lean](Coverage.lean) proves the coverage equivalence for
finite ticket laws, the reactive criterion for arbitrary alternatives,
and the coloring step. [Readout.lean](Readout.lean) proves the raw
expectation identity for arbitrary integer payoffs on these three labels.
[Machines.lean](Machines.lean) checks the two concrete designs, bounded
enumeration below six presses and the uniform attack. The lossy proof
quantifies over arbitrary suffixes. The Python search implementation,
ensemble counts and variance calculations remain computational checks.
The script checks axiom reports, regenerates the three JSON files
byte-for-byte and runs the [regressions](../../tests/test_hephaestus023.py).

[Registration](../../prereg/PRE-9423.yaml) preceded generation.
[Plans](plans.json) were committed before scoring. [Replay](report.json)
and [attacks](attacks.json) are same-author synthetic evidence.
The lossy example, raw asymmetry, uniform permutations, overhead sweep
and finite-sample bounds are exploratory. No external replication.
