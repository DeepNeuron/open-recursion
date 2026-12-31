---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# What is the cheapest way to settle an unclear delivery?

[The joint checker](https://github.com/DeepNeuron/open-recursion/pull/409)
leaves 381 of the 511 nonempty two-artifact families unclear. Each contains
both a possible complete delivery and a possible incomplete one. No further
computation on the same evidence can decide between them.

[plans.csv](plans.csv) gives the minimum guaranteed number of **new observations**
and one optimal first question for each of those 381 families. The planner
returns all follow-ups. These are plans for acquiring evidence. The actual
answers still have to come from a trusted source.

## What counts as one observation?

We count questions in the worst case, allowing later questions to depend on
earlier answers. Each question concerns a single ID in the same final snapshot.

- **Role lookup** asks for the exact role of A or B, one of checklist, sign-off
  or known unrelated. A lookup has three possible answers.
- **Binary test** asks whether one ID has one specified role, e.g. “Is B known
  unrelated?” A negative answer must rule that role out. Failure to recognize
  the artifact supplies no such evidence.

Compare costs within a column. A role lookup and a binary test may have
different real costs. If an authority could directly attest the goal itself,
a single yes/no answer would settle coverage in every mixed family.
That question is excluded from both menus.

| Goal and observation | 1 question | 2 questions | 3 questions |
| --- | ---: | ---: | ---: |
| Coverage, role lookup | 123 | 258 | 0 |
| Coverage, binary test | 123 | 252 | 6 |
| Bind on success, role lookup | 123 | 258 | 0 |
| Bind on success, binary test | 110 | 263 | 8 |

**Coverage** returns covered or missing. **Bind on success** returns missing
or the ID of the sign-off when both roles are present. This addresses
[Peter Ansinger's distinction](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8232593299).
It makes no claim about content validity. Binding costs an extra binary
question in 15 families. The 123 one-question families here are disjoint
from the 123 previously recovered without new observations in #409.

## Example with one question

Mask 14 allows three ordered pairs (A, B).

| A | B | Coverage |
| --- | --- | --- |
| checklist | sign-off | covered |
| checklist | other | missing |
| sign-off | checklist | covered |

Ask **“Is B unrelated?”** Yes proves missing. No proves coverage. If the
client must identify the sign-off, the two covered possibilities still
disagree, so a second binary test may be necessary.

The six hardest coverage masks are 239, 254, 255, 495, 510 and 511.
For 511, ask whether A is the checklist. If yes, test B for sign-off.
If no, test A for sign-off. Only if that succeeds must we ask whether B
is the checklist. No two-question binary policy suffices for this family.
Across all 381 families, 42 drop from three fixed questions to two adaptive
ones, and six drop from four to three. The other 333 have equal costs.

## Use the planner

From this directory, print a complete decision tree with Node.js 18+.

```sh
node panel.mjs 14 binary coverage
node panel.mjs 14 binary bind
node panel.mjs 511 role coverage
```

The mask numbering matches [the original panel](https://github.com/DeepNeuron/open-recursion/blob/5398d68e81b531d8a44da1e34127511d662eb26e/calibration/joint_coverage/panel.mjs).
Number checklist, signoff and other as 0, 1 and 2. Set bit `3*a+b` for each
allowed pair. Or construct a mask directly from the rows.

```js
import { maskOf, plan, advance } from "./planner.mjs";

const mask = maskOf([
  { a: "checklist", b: "signoff" },
  { a: "checklist", b: "other" },
  { a: "signoff", b: "checklist" },
]);
const tree = plan(mask, "binary", "coverage");
console.log(tree.ask, tree.depth);          // b=other 1
console.log(advance(tree, "no").verdict);  // covered, if "no" is established
```

Use only after validating a complete final inventory and its exhaustive
family of assignments, with one true assignment. Preserve field presence
before SDK decoding. Omitted or stale data, contradictory evidence, unknown
answers and measurement failure must remain unclear. `advance` rejects an
impossible branch with `unclear`. A false answer consistent with another
world cannot be detected here. Stop on any change of snapshot.
There is no implied agent usage measurement or A2A protocol change.

## Optimality and independent checks

For a family $S$, stop at cost zero if all worlds have the same target.
Otherwise choose a question $q$ that separates at least two worlds. For its
nonempty answer classes $S_{q,a}$ the optimal worst-case depth is

$$
D(S)=1+\min_q\max_a D(S_{q,a}).
$$

[Minimum.lean](Minimum.lean) proves that the budget test succeeds exactly
when some allowed decision tree is correct at that depth (`can_iff`).
`minimum_spec` gives a valid tree and rules out **every** smaller budget.
`Panel.counts` uses kernel reduction to verify all four costs together on
the mixed families, including a zero count for unexpected or unsolved rows.
The three-question search cap suffices by the explicit 511 policy above
and never turns a failed search into a cost.

The [Python attack](../../tests/test_coverage_evidence.py) instead checks for
opposite targets producing identical answer transcripts. It enumerates the
two exact lookups, six binary tests and all 216 depth-two binary policies.
Early stopping can be padded by repeating a question. Fixed question sets
are tested separately. [JavaScript tests](test.mjs) replay every possible
true assignment across all 511 families and four settings (9,216 paths),
check actual maximum depth and compare all 1,524 mixed-family depths to Lean.

Run with Lean 4.19.0, Node.js and Python with pytest. No npm packages needed.

```sh
node test.mjs
lean -DwarningAsError=true --run Minimum.lean | node test.mjs --lean
python -m pytest -q ../../tests/test_coverage_evidence.py
```

These are author-run checks using different methods. Lean verifies the
mathematical model. The JavaScript implementation, the truth of answers and
the completeness of evidence are outside its proof.
