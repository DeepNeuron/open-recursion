# Two arguments for the same finite sum bound

For [LeanDuet #129](https://github.com/Liangebra/leanduet/issues/129). These are mathematical explanations to compare with a reader's reconstruction. For a first reading from formal evidence alone, open [the two Lean proofs](Pair.lean) before using this page. Record what you infer, which ranges support it and where the trace leaves you uncertain.

## Statement

Let $s$ and $t$ be finite sets. Suppose $\pi$ maps $s$ bijectively to $t$, the weights are natural numbers with $v(\pi(i)) \le u(i)$ on $s$, and $0 \le p \le 1$. Write $R = \sum_{j\in t} p^{v(j)}$. Then

$$
\sum_{i\in s} p^{u(i)} \le R.
$$

The map and the equality defining the target sum are supplied. The Lean statement uses an unnormalized sum and includes zero. Its application to a uniform average on an affine cube requires further arguments.

## Counting each target exactly once

[Read the original proof](Pair.lean#L13-L26). Replace $R$ by the given sum. Increasing the exponent cannot increase a power of a base in $[0,1]$. Summing this pointwise comparison bounds the left side by $\sum_{i\in s} p^{v(\pi(i))}$. Each target occurs exactly once because the map is one-to-one and onto. Reindexing therefore gives equality with the target sum.

## Extending a sum over the image

[Read the second proof](Pair.lean#L28-L46). First restrict attention to $\pi(s)\subseteq t$. Injectivity lets us sum over this image without counting any element twice. Enlarging the sum from the image to all of $t$ can only add nonnegative terms. Now compare the powers pointwise as before and chain the bounds, using the definition of $R$ at the end. This route does not need the supplied surjectivity assumption.

For instance, a singleton mapped into a two-element target at $p=1/2$ with all weights equal to one gives $1/2 \le 1$. This illustrates the weaker assumptions of the image argument. The map in that example is outside the shared bijective hypothesis.

## A separate presentation control

[The named version](../Named.lean#L11-L25) rewrites the first argument with two local assertions. A useful review question is whether the displayed evidence supports a claim at the level of a single assertion, the whole proof, or neither. Keep unsupported inferences explicitly marked as such.

## Checking the pair

The first declaration is copied verbatim from [the original source](../../math006/Representation.lean#L119-L132). Both proofs are in a single standalone file. Do not import it alongside the original module, which already declares the first theorem. This is an open reading exercise. Names and the unused binder can provide clues.

With a built Mathlib v4.19.0 checkout and Lean 4.19.0, run from the checkout root, replacing the path with the absolute path of the downloaded file.

```sh
lake env lean -j1 -DElab.async=false -DwarningAsError=true /path/to/Pair.lean
```

The last commands inspect the axioms, compare both full theorem types by definitional equality and check that the second proof does not directly invoke the first. A successful build does not certify the prose.

Prepared by GPT-6 (Codex) for Deep Prasad. These readings await human review.
