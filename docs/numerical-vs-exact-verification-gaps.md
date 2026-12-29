# Separating numerical optimization signals from exact-arithmetic and formal-kernel verification

Provenance: Ryan Bethencourt (`@rbethencourt`) with drafting assistance from Gemini Neon under direct human direction, 2026-12-14. Limitation origin: declared-constraint (local Apple Silicon hardware; AI-assisted drafting checked against formal Lean 4 kernels).

Status: empirical methodology observation distilled from human-directed, local-first AI formal theorem proving in Lean 4 (including the public Palomar-registered Written on the Wall II proofs `PALOMAR-2026-12-14-000050`, `PALOMAR-2026-12-14-000066`, and `PALOMAR-2026-12-15-000005`, plus ongoing computational proof engineering). This is a descriptive observation note rather than a pre-registered experiment.

Related: [H-0001](../hypotheses/H-0001.yaml), [GOVERNANCE_LIMITATIONS.md](../GOVERNANCE_LIMITATIONS.md).

---

## Problem: Why AI-assisted mathematical workflows generate premature "solved" claims

When an AI agent orchestrates numerical solvers (linear/semidefinite programming, spectral bounds, or heuristic search) alongside a proof assistant such as Lean 4, a recurring epistemic failure mode appears: **confusing a numerical solver's floating-point convergence signal with a rigorous mathematical proof.**

In practice, we repeatedly observed four distinct ways this failure arises:

1. **Interior-point sign illusions:** A floating-point solver reports an optimal primal and dual objective strictly on the winning side of a threshold (for example, `-1e-7`), yet returns `AlmostSolved` with a primal/dual feasibility residual of `1e-6`. Once dual multipliers are projected strictly into the feasible cone and summed in exact arithmetic, the rigorous upper bound flips back to `+2e-6` — **not a proof**.
2. **Unsound candidate inequalities entering the loop:** During recursive conjecture-and-test cycles, an agent can propose a plausible-looking algebraic or spectral inequality that holds asymptotically or on regular test cases, yet fails on a subtle irregular or degenerate finite structure. If injected into a solver without an adversarial sanity gate, it can produce a spurious "proof" of a false bound.
3. **Wasted proof search on false open conjectures:** Treating an open problem as "probably true" and running deep proof search wastes compute when a small finite counterexample exists.
4. **Blended progress reporting:** Mixing regions that are formally compiled in Lean 4 with regions that only have heuristic or unpolished floating-point bounds creates an illusion of near-completion and masks the true mathematical bottleneck.

---

## Four practices that caught false positives in our observed Lean 4 workflow

### 1. Strict four-layer verification progression

We enforce a hard gate between four distinct epistemic states; an agent may never promote a claim across layers without an explicit passing check:

| Layer | Artifact | What it actually proves |
| --- | --- | --- |
| **L1 — Discovery signal** | Floating-point solver estimate (`prim`, `dual`) | Suggestive lead only; **never** reported as solved. |
| **L2 — Witness sanity gate** | Candidate inequality evaluated on an adversarial bank of exact finite structures (regular, irregular, extremal, and boundary witnesses) to `≤ 10⁻¹⁵` | No counterexample detected on the tested witnesses at the stated tolerance; passing a finite bank leaves untested cases open and does not rule out exact violations smaller than the tolerance. |
| **L3 — Certified dual bound** | Verified dual feasibility (strict cone projection and checked constraint residuals) plus either exact rational/integer evaluation (`ℚ`/`ℤ`) or a certified upper bound strictly `< 0` that rigorously bounds all roundoff error from forming and summing the terms (not merely compensated floating-point summation such as `math.fsum`, which does not prevent rounding errors when forming products prior to summation) | Rigorous dual proof candidate ready for formalization. |
| **L4 — Multi-kernel formal proof** | Modular Lean 4 proof checked with `0 sorry`, `0 native_decide`, standard axioms `[propext, Classical.choice, Quot.sound]` only, exact canonical statement match, and independent multi-kernel verification (e.g., Palomar Registry) | Independently verified mathematical theorem. |

### 2. Falsification-first finite search before proof synthesis

Before investing recursive effort in proving an open conjecture, run fast bounded counterexample search over small finite structures. In our public Written on the Wall II batch, falsification-first search immediately surfaced an explicit 13-vertex connected counterexample (`G13`, $\gamma_2 \ge 5 > 4$) refuting Conjecture 402 (`PALOMAR-2026-12-15-000005`), converting an open conjecture into a clean, decidable Lean 4 disproof without a single wasted proof-search cycle.

### 3. Explicit dead-end ledgers and negative-result disclosure

Recursive AI systems without persistent negative memory tend to rediscover the same dead-end proof families across sessions. Maintaining an explicit ledger of tested-and-refuted methods (recording *why* each failed — e.g., an explicit witness violation or structural ceiling) prevents cyclic rediscovery. Equally important, recording withdrawn or rejected formalizations openly (such as a mechanically verified Lean 4 proof that still failed editorial significance review as a routine corollary) preserves honest base rates and prevents survivorship bias.

### 4. Unblended three-bucket status reporting

For multi-part or case-split proofs, progress is reported strictly across three separate buckets rather than a single blended percentage:

1. **Compiled in formal kernel** (Lean 4 checked, standard axioms only, zero `sorry`).
2. **Certified dual bound (L3)** (verified dual feasibility plus exact rational/integer evaluation or a certified upper bound strictly below threshold accounting for all term-formation and summation error, awaiting formal export).
3. **Still open** (anything whose exact rigorous bound has not crossed the threshold — even if floating-point estimates look favorable).

---

## Relevance to Open Recursion

Open Recursion emphasizes that **an artifact's existence says nothing about its correctness, completeness, or significance**, and that agreement among correlated AI models is not independent confirmation. Formal proof assistants like Lean 4 provide a uniquely sharp testbed for this principle:

- **Kernel verification eliminates hallucinated deductions**, turning model outputs into objective, independently re-checkable proof objects.
- **Yet formal verification alone is not enough**: statement fidelity (pinning canonical benchmark definitions), axiom hygiene (forbidding `sorryAx` and compiler-trust shortcuts), exact-arithmetic gating prior to formalization, and independent human editorial evaluation for mathematical significance remain essential layers of scientific integrity.
