# PARALLAX-049 · Causal Grounding Before Translation

[Hypothesis](../../../hypotheses/H-6749.yaml) · [Repeat plan](../../../prereg/PRE-6749.yaml) · [Result](../../../results/RES-6749.yaml) · [Panel](protocol.py) · [Scorer](score.py) · [Lean](Ground.lean)

[048B](../p048b/README.md) found that only one of 144 matched pairs
tracked the direct cause correctly for both wirings. How much could be
lost in translation if a role already struggled in the circuit itself?
Here the source is a binary circuit. “Native” means the original
representation of the problem. We have no access to internal concepts.

## Findings

[Released counts](pooled.json) · [Successful run](https://github.com/DeepNeuron/open-recursion/actions/runs/52207918172) · [Frozen collection workflow](https://github.com/DeepNeuron/open-recursion/blob/39fef5716ed262c559650fdf1ca62063b017d39d/.github/workflows/parallax-049-inference.yml)

**Conditional retention is undefined.** None of the 48 informative
pairs passed even the first circuit wording. None passed the rewording,
water or archive independently either. The pool included 12 identification,
12 prediction and 24 refutation pairs per setting. All 48 fell into
pattern `0000`. The preregistered two-per-task minimum was missed in
each task, so the majority hypothesis is **inconclusive**.

### Why the apparent single-answer transfer is misleading

| Task | Items | First correct | Also reworded | Also water | Also archive |
|---|---:|---:|---:|---:|---:|
| Identification | 24 | 12 | 12 | 12 | 8 |
| Prediction | 24 | 12 | 8 | 12 | 3 |
| Refutation | 48 | 24 | 16 | 24 | 24 |
| All | 96 | 48 | 36 | 48 | 35 |

Each “also” column intersects with the first correct set separately.
A fixed binary answer earns one hit in every informative pair and
solves no complete pairs. Do not use single hits as the primary rate.

Every setting scored 48 of 96 informative questions, with 12 of
24 in identification, 12 of 24 in prediction and 24 of 48 in refutation.
All 48 native hits also succeeded in water. That apparent 48/48 overlap
coexists with zero solved wiring pairs.

**Post hoc diagnostic.** In each pair the correct answers are opposite.
The same response to both variants earns one hit. Changing the response
earns either two hits or zero. If H counts hits, C counts changes, W
counts pairs right twice and N counts all pairs, then H + C = N + 2W.
Here H = N and W = 0 in every setting. Thus **none of the 192 informative
pairs changed answer within the pair**. This does not imply one constant
response across unrelated questions. Lean proves the identity and checks
the observed margins in each task and setting.

### Controls and limitations

| Non-diagnostic control pairs right twice | First | Reworded | Water | Archive |
|---|---:|---:|---:|---:|
| Prediction /12 | 6 | 6 | 6 | 5 |
| Refutation /24 | 12 | 10 | 12 | 12 |
| Total /36 | 18 | 16 | 18 | 17 |

No informative passes survived the stronger control or two-direction
requirements because there were no passes to filter. These data cannot
isolate a cost of translating. A formatting bias, misreading the binary
labels and insensitivity to the changed evidence remain possible. A
follow-up could first calibrate whether a model can switch the response
bit on an explicit copy task with the same decoder.

The first [registration](../../../prereg/PRE-5749.yaml) ended in a
[failed execution](../../../results/RES-5749.yaml) at the first format
check with zero completed calls. The technical repeat validates one
binary digit directly. Its panel digest, model settings, metrics and
thresholds are unchanged. No earlier answers entered this run. The
fresh run used 672 calls and 58,096 tokens.

## A pair that can expose a mistake

A relay normally copies a switch. The lamp copies either the switch
directly or the relay. Fix the switch at 1 and force the relay to 0.

| Task | Direct wiring | Mediated wiring |
|---|---|---|
| Identify the parent from the observed lamp | Lamp 1 implies switch | Lamp 0 implies relay |
| Predict the lamp given the wiring | 1 | 0 |
| Does an observation of 1 contradict that wiring? | No | Yes |

We also ask about an observation of 0 and reverse the starting state.
For separate control trials the forced relay equals the switch. Both
wirings then predict the same output. An identification question would
be ambiguous, so only prediction and contradiction get these controls.

## Score the source before admitting a translation

Each of six roles first gets all its native questions and then a second
wording of those questions. The two translations follow in interleaved
order. We administer every question in its own fresh request even if
the role failed the source. No answer or feedback is carried forward.

- **Native pair.** Answer both wiring variants correctly on one task.
- **Qualified pair.** Pass the same pair under both native wordings.
- **Retained pair.** Also pass that pair under both mappings. Water uses
  parallel valves with OR. An archive requires both approvals with AND
  and reverses the outcome bit to represent blocking.

This design has 48 informative pairs per setting. Identification and
prediction each contribute 12. Refutation contributes 24, one for each
possible reported value in each case. The primary denominator includes
only qualified pairs. A rate with no qualifying cases is undefined.
The plan requires at least two qualified pairs per task before testing
whether more than half survive both translations.

We also report how often correct single answers survive, how many
qualified pairs pass the controls and how often the same role succeeds
in both input directions. Solving one orientation with a shortcut can
look like native competence. All of these measures are behavioral.

## Verification

Lean proves why the informative intervention identifies the parent,
why the control cannot, how recoding preserves contradictions and why
a target-only success cannot count as retention. The hosted collector
checks all 93 score counts against Lean before releasing any aggregates.
Temporary predictions are discarded. The results apply to three frozen
models with two roles each. No claims about learning over time follow.

```sh
bash calibration/hermes_desk/p049/check.sh
python -m pytest tests/test_parallax_049.py -q
```

[Public replay](Published.lean) checks necessary bounds, the four-way
partition of qualified pairs, the denominator and decision. Each four-bit
pattern in the aggregate gives pass flags in native, reworded, water,
archive order (1 for both wiring variants right). The hosted audit uses
native evaluation before discarding private rows. Public replay cannot
reconstruct predictions or verify their origin.
