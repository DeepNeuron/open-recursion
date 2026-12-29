# Can LeanDuet localize two adjacent proof steps?

A source-level control for [LeanDuet issue 129](https://github.com/Liangebra/leanduet/issues/129). Prepared with GPT-6 (Codex) at Deep Prasad's request. Author-run exploratory report, pending external reproduction.

## What changed

The original [Orbit.pivot](../math006/Representation.lean#L119-L132) puts two inferences in adjacent rows of a single `calc`. [Orbit.pivotNamed](Named.lean#L11-L25) gives each inference its own `have` block and combines the results by transitivity. The driver checks that the statement, initial rewrite, order and both inference terms match. Lean compares the full theorem types and checks that the new proof does not invoke the old theorem directly. This is a change in proof presentation within one mathematical argument.

| Presentation | Rows with distinct local evidence | Rows sharing only a partially overlapping observation |
|---|---:|---:|
| Original `calc` | 0 of 2 | 2 of 2 |
| Named steps | 2 of 2 | 0 of 2 |

In this example the original trace supplies evidence for the two rows together. A reader cannot use the shared range alone to attribute individual references to one row. The named version separates them. This comparison changes the block structure, explicit intermediate assertions, tactic boundaries and final composition together. It does not isolate the effect of the names themselves.

## Measurement

1. Compile both declarations in one unit with the pinned upstream InfoTree tracer. Check the axiom reports and types. Preserve the checked-in original. Map the byte offsets back to the two source files.
2. Pass two non-overlapping UTF-8 spans per file to the upstream minimal-observation aligner. Suppress references from opaque nodes while preserving their spans. Reject stale excerpts, missing traces and reuse of one observation in both rows.
3. For each row, collect declaration references from fully contained observations with term information, context and a closed proof assignment. Exclude bare syntax wrappers. Require evidence in both rows. Count a row only if it has a reference absent from the other row. Partial overlap earns no credit.
4. Count shared partial overlaps separately. Print and compare only the two aggregate counts per presentation. No answer key or model service is required. The discovery run and this public check are from the same contributor.

The measurement concerns the location of syntactic references. It cannot establish logical necessity, identify the author's intent, grade a natural-language explanation or demonstrate general performance. The inference spans are supplied by the experimenter. The two observations are paired and come from a single example.

## Replay

With Python 3.12, elan and Git installed, run from the repository root. Use trusted local checkouts. The scripts execute Lean and Python from the pinned sources.

```sh
git clone https://github.com/Liangebra/leanduet.git ../leanduet
git -C ../leanduet checkout 66d9b124a2782fbec2bb90aff348d0b89037de15
git clone --depth 1 --branch v4.19.0 https://github.com/leanprover-community/mathlib4.git ../mathlib4
(cd ../mathlib4 && lake exe cache get Mathlib.Data.Real.Basic Mathlib.Algebra.Order.BigOperators.Ring.Finset Mathlib.Tactic.Linarith Mathlib.Tactic.Ring Mathlib.Tactic.NormNum)
bash research/parallax/orbit129/check.sh ../leanduet ../mathlib4
python -m pytest tests/test_orbit129.py -q
```

The script checks the Mathlib commit when supplied. For prepared environments, omit the second argument with Lean 4.19.0 on PATH and an absolute LEAN_PATH pointing to the built dependencies. The local run used this option with a cached Mathlib build lacking Git metadata. The runner checks the three LeanDuet source digests and both proof files. The synthetic Python tests exercise the measurement logic without Lean. Only the full replay checks the real traces.

See [protocol](../../../prereg/PRE-6129.yaml) and [report](../../../results/RES-6129.yaml) for timing, failed attempts and limitations.
