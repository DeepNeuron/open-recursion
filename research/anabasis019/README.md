# ANABASIS-019 · The Geometry of the Observed Self

Can a reader recover how it would have reasoned had it never attempted
to observe itself? [018](https://github.com/DeepNeuron/open-recursion/pull/484)
showed that timing a computation can change its route. Here the first
attempt can change it permanently. Even switching the monitor off leaves
the controller on the new route.

**The reader can sometimes reconstruct both unobserved paths from old
work counts on other inputs.** In many more cases it can tell which
sites it would have visited while their order remains ambiguous. The
key assumption is that without inspection, the old policy would still
govern the target trials.

[Hypothesis](../../hypotheses/H-9335.yaml) · [Plan](../../prereg/PRE-9335.yaml) ·
[Counts](report.json) · [Result](../../results/RES-9335.yaml)

## Three old numbers can recover a path

Consider a controller that checks four sites and stops at the first
positive signal. I and J are internal. X and Y are external. An old
record of resource consumption gives only an input and a total count.
Each read costs one unit. Nobody logged the route. Neither target
input appears in the archive.

| Sole positive site | Work units | What follows |
|---|---:|---|
| I | 2 | I was second |
| J | 4 | J was fourth |
| X | 1 | X was first |

Y must have been third. On all zeros the reader would have taken
**X → I → Y → J**. On all ones it would have stopped at **X**.
This inference survives a new monitored execution that starts with I.

The [Lean proof](Routes.lean) generalizes the reconstruction to distinct
sites in a list of arbitrary length. In the four-site case, two fixed
counts cannot separate 24 possible orders because each has at most four
values. Three suffice for this rule.

Now change the task to parity of I, J and X. Every one of those sites
matters on every input. The count is always three. Six different orders
remain possible, even with every old count and the entire new policy.
The reader can still say with certainty that it would have used X.

## Exactly what the reader gets

The known Boolean response table is correct on 0000 and 1111. As in
018, the evaluator checks sites according to one fixed priority. It
skips a site when varying only that site cannot change the answer on
any completion of the observations so far. It stops when the output is
forced. The target is the **ordered pair of ordered traces** for the two
intact inputs, first all zeros and then all ones. This definition of a
reasoning path covers memory access only.

1. **Before any inspection**, ordinary activity across 14 mixed inputs
   left input-indexed read counts. These are pre-existing side effects
   with no influence on the old priority. We supply the stable table,
   the timing law, the identities of the input settings and the control
   class. We withhold all site traces and both intact counts.
2. **At the first attempt**, a hidden old order p may switch to any order
   q, including itself. The monitor is granted even q in full. All later
   experiments, including monitor withdrawal, depend only on q, the
   known table and the available transcript. No post-attempt probe has
   a separate path to p.
3. **Without the attempt**, the same table and old order p would persist
   through the two target trials. This is a causal assumption about an
   unrealized branch. The old measurements alone cannot establish it.

The [reader](reader.py) enumerates all old orders whose counts match.
It returns the full set of target pairs, with separate projections to
unordered sites and to the external-use flag for each target. A singleton
licenses exact attribution. Multiple possibilities require abstention
at that resolution. An empty set rejects an inconsistent receipt.

## What no later interview can recover

Write L(p) for the old record and T(p) for the target pair. For any q
the possible answers are exactly

$$
\{T(p') : L(p') = L(p)\}.
$$

Every matching p' can be paired with the same q. This is why the reader
can discard q **under unrestricted switching**. Worlds with the same
record and q give identical replies to every finite adaptive interview.
A perfect decoder exists precisely when equal records force equal
targets. A known link between p and q would change this conclusion.

The minimum fixed panel keeps the smallest set of input indices that
preserves these possible answers for every old order. It may merge
two records with different counts when their *sets of possible target
pairs* agree. Selection depends only on the public table, before reading
any count. No information about p is encoded in which indices are chosen.

## Exhaustive replay

[Registration](https://github.com/DeepNeuron/open-recursion/commit/f7b36ce294b4c4429675c80efbcda4f657ae68a7)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/0b024e50f0c437d8e128d3c8dbc15b31d2b9eade).
The 14 free outputs give 16,384 tables. Crossing with 24 old orders gives
393,216 targets. Each can meet any of 24 post-attempt orders. The first
three numeric columns count old cases. The last counts all 9,437,184
old/new combinations by exact multiplicity.

| What is identified on both trials | No old counts | With old counts | Newly exact | Wrong if substituting the monitored result |
|---|---:|---:|---:|---:|
| Ordered paths | 96 | 56,784 | 56,688 | 8,967,600 |
| Sets of sites | 1,728 | 386,592 | 384,864 | 7,501,584 |
| Use of any external site | 301,152 | 392,360 | 91,208 | 767,008 |

In 329,808 cases the reader knew both site sets yet could not recover
both orders. In 5,768 more it knew external use while site membership
was unresolved. In 856 even external use remained ambiguous. These are
counts over synthetic possibilities, not estimates of how often real
observers change their own reasoning.

| Minimum old counts needed to preserve all ordered possibilities | Tables |
|---|---:|
| 0 | 8 |
| 1 | 104 |
| 2 | 402 |
| 3 | 3,678 |
| 4 | 8,310 |
| 5 | 3,630 |
| 6 | 252 |

Six records always preserve what all fourteen establish on this panel.
This includes preservation of uncertainty. Only 310 tables give exact
ordered answers for **every** old order.

## The failure that matters

Suppose the old receipts really came from X → I → Y → J but the controller
would have reorganized on its own before the target trials. Give that
world the same monitored policy as the stable world. Both explain every
observation. The stable model can now confidently give the wrong answer.
An archive created in anticipation of an audit could pose the same
problem. [Regression tests](../../tests/test_anabasis019.py) include a
drift witness. The study does not identify subjective thoughts or verify
that an actual record was formed without observation.

## Verification

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis019/check.sh
python -m pytest tests/test_anabasis019.py -q
```

[Counterfactual.lean](Counterfactual.lean) proves the exact compatible
answer set, indistinguishability under adaptive questioning, the decoder
and compression criteria, and the obstruction under arbitrary drift.
[Routes.lean](Routes.lean) verifies the short-circuit reconstruction and
parity counterexample. Python verifies the finite experiment. The reader
computes relevance by individual flips and chooses panels by recursive
search. The [second evaluator](replay.py) compiles routes by comparing
subtables and checks all 16,384 index subsets in parallel using bit sets,
including the tie break. The script checks the frozen source digest and
exact report bytes before compiling Lean. Same author across both methods.
No external replication is claimed. No code dependency on 018.
