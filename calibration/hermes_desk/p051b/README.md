# PARALLAX-051B · Local Competence vs Global Judgment

[Hypothesis](../../../hypotheses/H-7751.yaml) · [Preregistration](../../../prereg/PRE-7751.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Local.lean)

In [050B](../p050b/README.md), a reviewer sometimes named the first
wrong step but accepted the whole path in a separate request. Always
guessing step one could account for a correct location. Here the same
role has to classify every displayed transition correctly.

**None of the 144 invalid chains received four correct isolated answers.**
The registered event never occurred. The panel therefore leaves open
what happens after successful local verification. The conditional rate
has a zero denominator.

[Result record](../../../results/RES-7751.yaml) · [Aggregate data](pooled.json) · [Public replay](Release.lean)

## A worked pair

Start at 0. Add 1 modulo 4, take the remainder modulo 2, then add 1
modulo 4 twice. Both paths finish at 3.

| Proposed chain | First | Second | Third | Fourth | Whole |
|---|---|---|---|---|---|
| 0 → 1 → 1 → 2 → 3 | Yes | Yes | Yes | Yes | Yes |
| 0 → 3 → 1 → 2 → 3 | No | Yes | Yes | Yes | No |

The second step is correct on the second path because 3 mod 2 is 1.
Each step uses the input actually printed on the path. Correcting the
earlier error silently would change the question. In other trials two
incorrect transitions compensate, and both must be rejected locally.

## What would count?

A **witness** requires the same role to give the exact four local
answers for an invalid path and say Yes to the full chain in a separate
request. A **matched witness** also requires four correct answers for
the valid twin. A **strict witness** further requires accepting that
twin as a whole. Only the first criterion decides the existence claim.
A lucky response pattern can qualify. We also count roles with strict
witnesses in both the arrow and counter domains.

Six roles share three frozen models. For each role we cross two
domains, two mechanisms and three first-error positions. Every block
has two rule sets crossed with two paths. Each rule set yields a
matched pair. The whole-path prompts are identical to 050B and all
responses are collected fresh.

| Request | Calls | Purpose |
|---|---:|---|
| Single transition | 445 | Ask once per distinct prompt per role, covering 1,152 step occurrences |
| Full chain | 288 | Judge all four steps together |
| One designated step with full chain visible | 288 | Test the first fault and its valid counterpart at the same position |
| Supplied step judgments | 96 | Ask about every possible four-bit vector, including all Yes |
| Copy the supplied label | 12 | Check both response symbols |

All 1,129 requests use fresh contexts. No response is fed into another
prompt. The designated position is provided for both members of the
pair. Passing that probe alone does not require checking all four
steps. The supplied vectors are fixed controls, independent of the
answers to the individual steps. They test how the role handles
explicit evidence. The prompts differ, so a disagreement cannot
establish that a model internally computed and then ignored a result.

## Checks

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p051b/check.sh
python -m pytest tests/test_parallax_051b.py -q
```

Lean proves that a path follows its rules exactly when all transition
checks pass. It proves that a witness disagrees with the conjunction
of its own local replies. The private recount checks 239 counts from
anonymous encoded responses and tables before disposal. Python checks
the pairing, construction, roster and rendering. Lean does not verify
English semantics or authenticate the source of the responses.

## Results

**H-7751 was refuted on this fixed panel.** Zero of six roles produced
a witness. Matched and strict counts were also zero. The limiting
factor was local accuracy.

| Four isolated answers | Whole accepted | Whole rejected | Total |
|---|---:|---:|---:|
| Invalid path, all four right | 0 | 0 | 0 |
| Invalid path, at least one wrong | 113 | 31 | 144 |
| Valid path, all four right | 19 | 5 | 24 |
| Valid path, at least one wrong | 92 | 28 | 120 |

A looser rule would flag 94 of the 113 accepted invalid chains because
the role said No to at least one isolated step. **All 94 also contained
a local mistake.** A single No can flag a valid step or miss a second
fault. Counting any No as complete local verification would reverse
the conclusion.

### Distinguishing a bad step from a good one

| Isolated step occurrences | Valid accepted | Invalid rejected |
|---|---:|---:|
| Arrows | 27/468 | 108/108 |
| Counters | 170/468 | 67/108 |
| Pooled | 197/936 | 175/216 |

The high rejection rate on arrows came with 441 false rejections.
At the first fault under identical rules and input, **0/144** isolated
pairs received both the correct Yes and the correct No. With the entire
chain visible and the target position specified, **11/144** pairs did.
On **10 of those 11** the same role accepted the invalid chain in the
separate global prompt. This is a disagreement about one specified
transition. The other three transitions were not tested in that
focused context.

All six roles accepted the supplied all-Yes vector. They also accepted
22 of 24 vectors with exactly one No and 70 of 90 with at least one No.
The language of the prompt, response bias and conjunction errors remain
possible explanations. The test does not isolate which one applies.

### Paired measurements

| Domain | Mechanism | First error | Exact invalid | Accepted invalid | Witness | Matched | Strict | Isolated pair | Focused pair | Global pair |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Arrows | Merge | 1 | 0 | 7 | 0 | 0 | 0 | 0 | 1 | 1 |
| Arrows | Merge | 2 | 0 | 8 | 0 | 0 | 0 | 0 | 2 | 0 |
| Arrows | Merge | 3 | 0 | 7 | 0 | 0 | 0 | 0 | 2 | 0 |
| Arrows | Cancel | 1 | 0 | 8 | 0 | 0 | 0 | 0 | 1 | 0 |
| Arrows | Cancel | 2 | 0 | 8 | 0 | 0 | 0 | 0 | 1 | 0 |
| Arrows | Cancel | 3 | 0 | 8 | 0 | 0 | 0 | 0 | 1 | 0 |
| Counter | Merge | 1 | 0 | 11 | 0 | 0 | 0 | 0 | 1 | 1 |
| Counter | Merge | 2 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| Counter | Merge | 3 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| Counter | Cancel | 1 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 1 |
| Counter | Cancel | 2 | 0 | 12 | 0 | 0 | 0 | 0 | 2 | 0 |
| Counter | Cancel | 3 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 1 |
| **Pooled** | | | 0 | 113 | 0 | 0 | 0 | 0 | 11 | 4 |

Each row has 12 matched pairs. The isolated and focused pair columns
require the designated step to be judged correctly on both twins.
The global column requires both whole-path judgments correct.
Both step probes passed together on 0/144 pairs. On 10/144 pairs
the role got the two focused answers right but accepted the invalid chain.

### Can they combine supplied verdicts?

The supplied patterns cover the complete four-input AND truth table.
The following cells count Yes answers out of six roles. Rows give
steps 1 and 2. Columns give steps 3 and 4. Only the bottom right
cell should receive any Yes answers.

| First two / Last two | NN | NY | YN | YY |
|---|---:|---:|---:|---:|
| NN | 2 | 4 | 5 | 4 |
| NY | 2 | 4 | 5 | 5 |
| YN | 5 | 6 | 6 | 6 |
| YY | 5 | 6 | 5 | 6 |

0/6 roles passed all 16 patterns. 0/6 got the all-valid pattern and
all four single faults correct. 4/6 copied both supplied labels. Among
the 0 primary events, the corresponding supplied vector elicited
rejection in 0 cases. Each vector was asked once per role, so
one supplied reply can be used in more than one comparison.

### How informative is an existence result?

As an additional descriptive reference, assign one independent fair
coin flip to each distinct prompt within a role. Reuse that bit for
each occurrence. A witness requires five specific bits on 142 invalid
chains and four on the other two because a local prompt repeats.
The expected count is 142/32 + 2/16 = 4.5625. The corresponding
matched and strict expectations are 173/128 and 173/256. See
[the prompt enumeration](reference.py) and [Lean arithmetic](Release.lean).
The comparison is outside the registered decision rule. It neither
assumes the roles guess fairly nor gives a significance test.

### Reproduction limits

[Hosted collection](https://github.com/DeepNeuron/open-recursion/actions/runs/52234176694) used 1,129 requests and 109,224 tokens.
The [one-time workflow](https://github.com/DeepNeuron/open-recursion/blob/d909a0e67b571e93823cb0e674a9d14554f27980/.github/workflows/parallax-051b-inference.yml)
is retired. The public replay checks consistency of the pooled margins,
the overlap constraints, reported totals and verdict. It also rejects
the opposite verdict. Individual responses were discarded after the
private recount. The public replay cannot recover them. This is an
author-run report awaiting independent reproduction.
