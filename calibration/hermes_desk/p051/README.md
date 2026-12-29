# PARALLAX-051 · The Anatomy of Conditional Competence

[050](../p050/README.md) found a drop from copying a digit to acting on a conditional rule. Here every task has the same number of questions. Does a role follow the requested input when another digit competes for its attention?

[Hypothesis](../../../hypotheses/H-5751.yaml) · [Registration](../../../prereg/PRE-5751.yaml) · [Prompts](protocol.py) · [Scorer](score.py) · [Lean](Conditional.lean)

## The copy instruction changed the result

[Aggregate counts](pooled.json) · [Result](../../../results/RES-5751.yaml) · [Collection](https://github.com/DeepNeuron/open-recursion/actions/runs/52219974184) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/bcb9a33f8cd872f4e101472431fbe5e986ebed18/.github/workflows/parallax-051-inference.yml)

Four of six roles copied both digits correctly under both wordings.
When we appended **“Reply 0 or 1.”** to the same prompts, only one role
did. The decoder already restricted the response to a binary digit.

| Direct copy | Hits | Both digits correct, by role and wording | Roles correct on both wordings |
|---|---:|---:|---:|
| Bare request | 20/24 | 8/12 | 4/6 |
| With suffix | 16/24 | 5/12 | 1/6 |

Among the 12 role and wording combinations, five passed under both
conditions, three passed only without the suffix, none passed only
with it and four passed neither. These counts show sensitivity to
the prompt. They cannot distinguish extra text, digit order, recency,
or other properties of this particular suffix.

### Primary comparison

**The panel refutes the registered bracket advantage by one table.**
Of 24 matched tables, zero passed only with brackets, one passed only
with the conditional flag, zero passed both and 23 passed neither.
This describes the registered count comparison. A single discordant
table offers little evidence for a general advantage in either direction.

| Task | Individual hits | Four answers correct | Constant tables | Roles perfect on all 16 |
|---|---:|---:|---:|---:|
| Attention | 49/96 | 0/24 | 23/24 | 0/6 |
| Binding | 48/96 | 0/24 | 22/24 | 0/6 |
| Selection | 50/96 | 1/24 | 22/24 | 0/6 |
| Inversion | 47/96 | 0/24 | 21/24 | 0/6 |
| Composition | 49/96 | 0/24 | 23/24 | 0/6 |

Across these five tasks, 111 of 120 tables were constant. **Post hoc
diagnostic:** after reversing the scoring transformation, 447 of the
480 responses were zero. The five tasks respectively produced 1, 6,
12, 5 and 9 raw ones. The answer key has 240 of each digit. This is
an output bias on these prompts. Its cause remains open.

The sole exact table was selection, form B, left target. All other
form and position totals were zero. The matched five-task profiles
were `00100` once and `00000` 23 times. No table passed both selection
and inversion, so composition conditional on these two passes is
**undefined**.

### Which change did the answer follow?

| Task | Target switches | Target pairs solved | Distractor switches | Cue switches | Cue pairs both right |
|---|---:|---:|---:|---:|---:|
| Attention | 1/48 | 1/48 | 1/48 | 0/24 | 0/24 |
| Binding | 2/48 | 1/48 | 2/48 | 4/24 | 2/24 |
| Selection | 2/48 | 2/48 | 2/48 | 0/24 | 0/24 |
| Inversion | 1/48 | 0/48 | 5/48 | 2/24 | 1/24 |
| Composition | 1/48 | 1/48 | 1/48 | 1/24 | 1/24 |

The same responses enter several comparisons. The columns are
dependent. Target and cue changes should flip the answer. Distractor
changes should leave it alone. A switch can go in the wrong direction.

<details>
<summary>How can a perfect selection table fail to follow the flag?</summary>

Consider a policy that always returns the left bit.

| Inputs | Left requested | Right requested | Policy returns |
|---|---:|---:|---:|
| 00 | 0 | 0 | 0 |
| 01 | 0 | 1 | 0 |
| 10 | 1 | 0 | 1 |
| 11 | 1 | 1 | 1 |

It gets every left-target row right. In this run the flag produced
zero switches on unequal inputs across all 24 comparisons. For the
role and wording with the exact left table, the two unequal rows
must therefore both be wrong when the flag asks for the right bit.
[Lean](Release.lean) proves this implication. The example establishes
an observable failure of cue following, without identifying the
internal algorithm used by a role.

</details>

## What would count as following a rule?

Take two slots, left and right. In each example below the target is on the right.

| Probe | Example | Answer |
|---|---|---:|
| Attention | Copy the bracketed bit in `0 [1]` | 1 |
| Binding | Given red = 0 and blue = 1, return blue | 1 |
| Selection | In `0 1`, flag 1 chooses the right slot | 1 |
| Inversion | Complement the bracketed bit in `0 [1]` | 0 |
| Composition | Use flag 1 to select the right bit in `0 1`, then complement it | 0 |

With one input alone, repeating 1 passes the first three examples. So for a fixed role, wording, target position and task we test all four settings. We vary the target holding the other bit fixed, and separately vary that distractor holding the target fixed. The same four answers enter both comparisons.

After undoing the requested complement, put the answers in order by (target, distractor) = 00, 01, 10, 11. The exact pattern is `0011`. A table like `1100` also responds to the target and ignores the distractor, but gets the polarity wrong. Lean proves these are the only two patterns with both properties. Changing the cue alone on unequal inputs tests whether a role can follow the other slot.

Each of six roles answers 88 questions in a fixed shuffled order, each in a fresh request. There are two wordings, two positions and four inputs per skill, plus eight direct copies. The primary test compares bracket-only and flag-only exact tables in the same 24 contexts. A tie is inconclusive. All other scores are descriptive.

## Replay and limits

The six desk roles share three small frozen models, two roles per
model. These are behavioral probes. A correct table does not reveal
how a role computed it, and a bracket task does not measure an
internal attention mechanism. The bracket and flag instructions
differ in text and length. The copy control shows why this matters.

The [collector](collect.py) used 528 requests and 29,960 tokens.
Before releasing the aggregate it required a second calculation of
all 155 counts in Lean from temporary responses. The [public replay](replay.py)
checks necessary consistency conditions, the recorded decision,
the truth-table margins and the empty denominator. It cannot verify
the origin of the discarded answers. The tests include all sixteen
two-bit functions, a position shortcut, a skipped complement,
a deliberately false verdict and a separate parser of the prompt texts.

```sh
bash calibration/hermes_desk/p051/check.sh
python -m pytest tests/test_parallax_051.py -q
```
