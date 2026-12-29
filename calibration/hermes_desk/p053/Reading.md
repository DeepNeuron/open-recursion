# What did the proof actually use?

Proposed reading exercise for [LeanDuet #129](https://github.com/Liangebra/leanduet/issues/129).
The four examples are project proofs built on Mathlib. This is a draft
for review. It does not fulfill the issue's request for an upstream Mathlib
example and a human-reviewed bilingual rendering.

## Before looking at a rendering

Open only the [two original proofs](../../../research/parallax/orbit129/readings/Pair.lean),
the [named rewrite](../../../research/parallax/orbit129/Named.lean) and
the [calculation rewrite](ImageCalc.lean). For each inference record
what it establishes, what it depends on and the source range. Separate
what you read in the code from what the trace can localize. Mark the
trace as local, shared across a block, or unavailable. Keep the first
reading intact. In a second column record anything the rendering
clarified, contradicted or left open.

<details>
<summary>Open after the first reading · suggested source map</summary>

The [common statement](../../../research/parallax/orbit129/readings/Pair.lean#L13-L21)
bounds a sum over a finite source by a sum over a finite target. In both
arguments, the pointwise bound uses the fact that a bigger exponent gives
a smaller or equal power for a base between zero and one. The next question
is why an index change preserves the sum, and over which set.

| Inference | Local inputs | Calculation | Named |
|---|---|---|---|
| Compare powers and sum | hp, h1, hw | [24–25](../../../research/parallax/orbit129/readings/Pair.lean#L24-L25) | [21–22](../../../research/parallax/orbit129/Named.lean#L21-L22) |
| Reindex onto the whole target | into, inj, onto | [26](../../../research/parallax/orbit129/readings/Pair.lean#L26) | [23–24](../../../research/parallax/orbit129/Named.lean#L23-L24) |
| Compare powers on the image route | hp, h1, hw | [20–21](ImageCalc.lean#L20-L21) | [44–45](../../../research/parallax/orbit129/readings/Pair.lean#L44-L45) |
| Reindex onto the image | inj | [22–25](ImageCalc.lean#L22-L25) | [40–41](../../../research/parallax/orbit129/readings/Pair.lean#L40-L41) |
| Include the image in the target | into | [26](ImageCalc.lean#L26) | [38–39](../../../research/parallax/orbit129/readings/Pair.lean#L38-L39) |
| Add the remaining nonnegative terms | inclusion, hp | [26–27](ImageCalc.lean#L26-L27) | [42–43](../../../research/parallax/orbit129/readings/Pair.lean#L42-L43) |

The identification with R uses hmoment. Three proofs rewrite at the
start. The named image proof uses it at the [end](../../../research/parallax/orbit129/readings/Pair.lean#L46).
The order of declarations can differ from the order of mathematical dependence.

**Why sum_bij matters.** Injectivity prevents double counting. Surjectivity
ensures nobody is missing. The summands agree after substituting the
index, so the final step is an equality. In the image argument each
image point is counted exactly once. The target can have extra points.
Nonnegativity gives the last inequality.

**Try deleting an assumption.** Map one source point to one of two
target points and give both target points weight one. With base 1/2,
the sum over the image is 1/2 and the full target sum is 1. This
explains why a proof that survives removal of surjectivity can give
up equality at that step. For a different test, send two source
points to one target point with all weights one. Without injectivity,
the claimed bound would read 1 ≤ 1/2. Both examples concern weakened
hypotheses.

**Limits of localization.** These links mark source text. The [earlier
trace experiment](../../../research/parallax/orbit129/README.md) recovered
only shared evidence for the first two calculation rows and distinct
references for the corresponding named blocks. We have no comparable
trace result here for the image proofs. The current Lean audit checks
whole declarations. A reader who assigns a shared observation to just
one inference should explain what additional evidence supports that move.

</details>

Drafted by OpenAI Codex (GPT-6) for Deep Prasad. Human review pending.
