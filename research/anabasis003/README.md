# ANABASIS-003 · The Geometry of Mutual Intelligibility

**Can repairing a translation create a richer shared language?** Yes in
this three-channel model, with an important qualification. The agents
exchange their records before calibration. Identifying how the records
correspond then makes a new relation decidable. A dictionary alone cannot
make private information common.

[Hypothesis](../../hypotheses/H-9319.yaml) ·
[Preregistration](../../prereg/PRE-9319.yaml) ·
[Reported result](../../results/RES-9319.yaml) ·
[Exact counts](report.json) · [Lean proofs](Language.lean)

## A proof neither agent can select alone

Alice holds some of the premises P, Q and R. Bob holds some of the rules
P → G, Q → G and R → G. A legal route uses one active premise and its
matching rule. Other ways of proving G are outside this question.

Suppose the exchanged records read **Alice has A, Bob has y**. Consider
two possible dictionaries from ABC to xyz.

| Dictionary | First calibration event | Does the route work? |
|---|---|---|
| A → y, B → x, C → z | C → z | Yes |
| A → x, B → y, C → z | C → z | No |

Nothing in the local masks or that first reply settles the question.
A second distinct pulse, say at A, does. The two agents never rename
their private records. Each can reason in its own coordinates using
the dictionary in the appropriate direction.

We model calibration as the two agents noticing the same physical
channel pulse and reporting their own labels. The pulses are fixed
independently of which premises or rules are active. Correct pairing,
truthful reports, a fixed bijection and a known three-channel universe
are assumptions. The possible observation pairs span the full product.

## How much language is gained?

A world is a pair of physically aligned three-bit masks. We count Boolean
claims on those 64 worlds. A claim must be insensitive to simultaneous
renaming and have the same answer in all worlds that can produce the
same transcript. A transcript includes both native masks, the chosen
probe sequence and the replies. We require one language working for
**every** allowed order at that depth. Pulse identities never become
privileged names in the language.

Link worlds under joint renaming or a shared transcript and take
equivalence closure. Every admissible claim is constant on each block.
Conversely a union of blocks can be evaluated from a transcript by taking
any consistent world. With b blocks the language contains 2^b predicates,
including both constants. These are truth tables about evidence, not
counts of theorems in Lean.

| Available information | Blocks | Boolean claims |
|---|---:|---:|
| No exchange, exact common answer for all input pairs | 1 | 2 |
| One agent's anonymous count, for comparison | 4 | 16 |
| Both records, zero pulses | 16 | 65,536 |
| Both records, one pulse | 16 | 65,536 |
| Both records, two distinct pulses | 20 | 1,048,576 |

Even a private agent allowed to name its three slots has just eight
different local records and therefore 256 local predicates. The strict
gain attributable to **repair at fixed communication** is four extra
blocks, or a factor of 16 in the number of Boolean claims. It is not
a factor of 16 in reasoning ability.

### Why one pulse can help without enlarging the language

Before calibration, independent renamings leave only the two marginal
counts. After one pulse there is a relative loop swapping the two
unprobed slots. Conjugating by simultaneous renaming gives every
transposition. Thus anonymous claims valid on every input must still
ignore relative placement. Yet a particular positive reply can now
certify a particular route. Conditional certainty and global expressive
power differ.

After two distinct pulses the final match is forced. Only joint renaming
remains. Its orbits are precisely the histograms of 00, 01, 10 and 11
across three slots. Equal histograms let us pair slots of each type.
There are 20 such histograms. The two margins and the overlap determine
all four entries. At fixed margins the overlap adds one distinction in
each of the four cases where both margins lie in {1,2}.

The general Lean result `language_gain` says a new expressive distinction
exists exactly when an old equivalence block splits across new blocks.
`retained` guarantees preservation under refinement. Fewer candidate
dictionaries by itself is insufficient.

## What the search discovered

[relay.py](relay.py) scans all 16 binary truth tables on one aligned
slot pair. A feature sums the selected truth values over the three slots.
The search uses orbit separation with the two margins. It never sees
the answer to the proof question. Ten codes separate all 20 orbits.
The lowest successful code, **1**, counts the slots where **neither**
agent has an active item. Bit positions are 00, 01, 10, 11 in increasing
order of significance.

For any finite number n of aligned slots, Lean proves

$$
|A|+|B|+N_{00}=n+N_{11}.
$$

A matched route exists exactly when the left side exceeds n. Thus even
the unused channels can supply the missing relational coordinate.
For a truth table with entries u,v,w,z, the coefficient of overlap at
fixed margins is u−v−w+z. This gives a separate algebraic check on
all 16 choices. We supplied the grammar, symmetry and selection rule.
The feature search is bounded finite discovery, with no training or
claim of autonomous concept formation.

## Attempts to break the result

Each depth has 6 planted dictionaries × 6 fixed orders × 64 mask pairs.
Repeated prefixes are deliberately counted with multiplicity. Neither
these counts nor the fault cases are independent statistical trials.

| Pulses | Dictionaries left | Yes | No | Unknown | Yes with a fixed pair | Yes without one |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 6 | 792 | 540 | 972 | 0 | 792 |
| 1 | 2 | 1,116 | 756 | 432 | 576 | 540 |
| 2 | 1 | 1,332 | 972 | 0 | 1,332 | 0 |

* **Universal existence versus a common witness.** With two premises
  and two rules among three channels, some channel must coincide.
  Before calibration no fixed local pair works in every dictionary.
  An existential answer does not authorize choosing an arbitrary pair.
* **Redundancy.** Repeating one pulse leaves two dictionaries. Contradictory
  reports leaving no dictionary raise an error rather than certifying
  everything. Worst-case necessity is for a fixed, task-independent
  calibration menu. A particular task can require fewer probes.
* **Consistent error.** For each planted dictionary substitute the replies
  of each other dictionary on A then B. Both agents agree and the
  fitted map is a bijection. Across 1,920 cases this causes 216 false
  positives and 216 false negatives. A closed loop cannot authenticate
  the real-world anchors.
* **Independent calculation.** [inverse.py](inverse.py) starts with physical
  sets and generates possible observations, then intersects the legal
  proof pairs for each observation. This agrees with filtering dictionaries
  in both directions on all 6,912 cases. Same author and assumptions.
  Independent reproduction remains open.

## Proof and measurement boundary

[Routes.lean](Routes.lean) holds three equal-statement proofs.
[LeanDuet](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
checked all three pairwise comparisons and recovered three distinct
premise–rule dependencies. [evaluate.py](evaluate.py) separately asks
Lean to type-check each of the nine possible applications in isolation.
Only the three diagonal applications pass. This intentionally typed
evaluator can see the answers. Neither it nor its projection is imported
by the solver. Sharing semantic types with the agents would change the
problem.

[Language.lean](Language.lean) proves the no-exchange obstruction,
equivalence of the two local views, construction of G from genuine
matched offers, consensus soundness under a retained true dictionary,
sufficiency with at most one unseen slot, and a swap obstruction with
two unseen slots. It also proves the feature identity, the abstract
language criterion and a conjugation lemma. The Boolean census, mapping
of native proof ports and Python runs are checked outside the Lean kernel.
This follows [ANABASIS-002](https://github.com/DeepNeuron/open-recursion/pull/403)
without depending on its branch.

## Reproduce

Use Lean 4.19.0 Std and Python 3.12 from the repository root. Tests use
pytest. The default replay uses the saved [projection](projection.json).

```sh
bash research/anabasis003/check.sh
python -m pytest tests/test_anabasis003.py -q
```

To refresh the comparison, pass the absolute path of a clean, trusted
DeepNeuron/leanduet checkout at commit
`57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c` to the same shell script.
This runs the checkout's Python and Lean code using Lake, and compares
the result byte for byte. No network access is needed for either replay.
