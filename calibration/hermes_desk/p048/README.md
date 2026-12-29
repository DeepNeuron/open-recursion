# PARALLAX-048 · Recognition vs Construction

[Hypothesis](../../../hypotheses/H-4748.yaml) · [Plan](../../../prereg/PRE-4748.yaml) · [Panel](protocol.py) · [Scoring](score.py) · [Lean](Recognition.lean)

Can a role tell which routes are impossible on graphs where it fails
to produce **either** reachable route in two tries each?

[Ryan Bethencourt's matched maze experiment](https://github.com/DeepNeuron/open-recursion/pull/270#issuecomment-8134828411)
motivated the question. The flat model won 350 medium comparisons and
returned 30 exact paths. At least 320 wins therefore coincided with an
exact miss. A miss could still contain a valid route. And a higher score
on one twin could leave both on the same side of a decision threshold.

This is a separate experiment using the six Hermes roles from 047,
two per frozen model. Ryan's maze checkpoints and v1.1 controls stay
separate. These puzzles have a unique route from each start, and the
requested intermediate letters specify the entire path. Enumerating
all possible answers checks that no valid alternative gets rejected.

## One graph, four judgments

Follow these mappings in order, using the output of one step as the
input of the next.

| Step | A goes to | B goes to | C goes to | D goes to |
|---|---|---|---|---|
| 1 | B | C | D | A |
| 2 | D | C | B | A |

From A you reach C via B. From B you reach B via C. Ask separately
about A to C, A to B, B to C and B to B. A score of 2 or 3 calls a
route impossible. A 0 or 1 calls it possible. A pair win just means
the impossible query received a higher score. A perfect graph requires
four correct calls, including both possible routes.

Now exchange the destinations of B and C in step 2. Every correct
verdict flips. Each version has identical endpoints, degrees and edge
counts. An endpoint-only strategy that wins on one version will reverse
on its twin. Selection on construction failures may break that balance.
A start-only or goal-only rule cannot get all four right on either graph.

## Collection and interpretation

Each role receives six such switches per depth, in shuffled single-query
requests without answer history. Both depths use four lanes. At two steps
the witness is one letter. At four it is three. All choices of letters,
including repeats, are allowed. Grammar constrains syntax only. After all
96 judgments per role, each feasible query gets two fresh construction
requests. The second reverses the order of source entries within each
step. Both explicitly grant feasibility. There are 1,152 calls overall.

The primary stratum requires **zero valid witnesses out of four** for
the role on a graph. The criterion in H-4748 must hold at both depths.
One perfect graph in sixteen is the expectation for four independent
fair binary guesses. This descriptive hurdle has no significance level.
The roles, switched graphs, prompts and construction attempts are
dependent. Conditioning on misses can select for difficulty or response
bias. A failed construction measures performance in this format and
budget. It cannot establish an agent's underlying inability, a proof of
impossibility or a separation of complexity classes.

Run the following from the repository root with Python 3.12 and Lean 4.19.0.

```sh
bash calibration/hermes_desk/p048/check.sh
python -m pytest tests/test_parallax_048.py -q
```

Python checks completeness and pooling. Lean proves soundness of the
path checker, exclusion of witnesses for unreachable goals, the ranking
implication and shortcut bounds. Before release it also recomputes 68
counts from temporary anonymous graphs, ratings and routes by native
evaluation. Only pooled counts leave the runner. These checks cannot
authenticate model responses or recover discarded observations.

## Results

[Reported result](../../../results/RES-4748.yaml) · [Counts](pooled.json) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52199873110) · [One-time collector workflow](https://github.com/DeepNeuron/open-recursion/blob/a0d069334e2d32df12ce4b2c2d836f8a232f91ba/.github/workflows/parallax-048-inference.yml)

**H-4748 was refuted on this panel.** The roles called every query
possible. They classified 288/288 reachable and 0/288 unreachable queries
correctly. Every pair tied even before thresholding. This implies equal
ratings within each pair. The margins cannot tell us whether all pairs
received the same digit.

| Steps | Graphs | Count | All four right | All four wrong | Wins | Ties | Losses |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | All | 72 | 0 | 0 | 0 | 144 | 0 |
| 2 | No route built | 40 | 0 | 0 | 0 | 80 | 0 |
| 4 | All | 72 | 0 | 0 | 0 | 144 | 0 |
| 4 | No route built | 68 | 0 | 0 | 0 | 136 | 0 |

The primary subsets required at least 3 perfect graphs out of 40 and
5 out of 68 to exceed the fair-bit reference. Both also failed the
strict comparisons with reversals and ranking losses.

Each graph contributes two starts. The table below groups each start
by its own construction attempts. A zero here can coexist with a valid
construction from the other start on that graph.

| Steps | Valid attempts | Starts | Possible right | Impossible right | Both right | Both wrong | W / T / L |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | 0/2 | 109 | 109 | 0 | 0 | 0 | 0 / 109 / 0 |
| 2 | 1/2 | 17 | 17 | 0 | 0 | 0 | 0 / 17 / 0 |
| 2 | 2/2 | 18 | 18 | 0 | 0 | 0 | 0 / 18 / 0 |
| 4 | 0/2 | 140 | 140 | 0 | 0 | 0 | 0 / 140 / 0 |
| 4 | 1/2 | 4 | 4 | 0 | 0 | 0 | 0 / 4 / 0 |
| 4 | 2/2 | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |

There were 53/288 valid attempts at two steps and 4/288 at four. Each
start has one valid answer among 4 or 64 strings respectively. Uniform
guessing would yield 72 and 4.5 valid attempts in expectation. Construction
hits alone therefore offer weak evidence of a learned routing procedure.
The run used 142,916 tokens in 1,152 calls.

Even on the 18 starts where **both** attempts succeeded, the role gave
the impossible goal the same rating as the possible one. Changing the
cutoff alone cannot split a tie. A useful next experiment would test
obvious one-step cases, reverse the rating scale and compare direct
yes/no answers before drawing conclusions about recognition. Those
controls were outside this run. These results leave Ryan's maze findings
untouched.

[Published.lean](Published.lean) proves the exact-witness equivalence and
checks aggregate consistency and the decision against [published.py](published.py).
The one-time collection trigger was retired after the run. The private
recount and public checks use different inputs and serve different purposes.
