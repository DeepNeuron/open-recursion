# Nano-Recursion v1 (`H-0046`, `PRE-0047..0050`, `RES-0046..0049`)

Companion standalone repository (with animated wavefront GIF, 3-panel milestone chart, and live interactive browser visualizer):
**https://github.com/rbethencourt/nano-recursion**

## Summary of All 8 / 8 Runs (Single Seed `seed=42`, Apple M5 Max MLX)
* **`PRE-0047` → `RES-0046` (Negative control):** Global attn, Coda every loop — `+17.4 pp` OOD-Med, `0.50×` slowdown, AUROC `0.587` (0/3 gates).
* **`PRE-0048` → `RES-0047` (Partial control):** Latent-state halting passed Gate 2 (`2.79×` speedup, `101.9%` retention), but unbounded additive anchoring drifted past `K=24`.
* **`PRE-0049` → `RES-0048` (2-hop 5×5 Bounded Recall-Injection):** `3.29M` vs `21.28M` (`6.47×` smaller) — **Gates 1 & 2 PASSED** (`70.2%` vs `25.0%` OOD-Med, `100.0%` ID `K=4..64`, `3.63×` speedup, `0.8322` OOD+Imp AUROC / `1.70×` err reduction).
* **`PRE-0050` → `RES-0049` (1-hop 3×3 Bounded Recall-Injection — v1 Headline):** **`2.50M` vs `21.28M` (`8.52×` smaller)** — **Gates 1 & 2 PASSED** (`60.0%` vs `6.0%` OOD-Med = **`10.0×` higher**, `100.0%` ID `K=16..64`, `2.30×` speedup) + **`0.9994` AUROC** zero-shot ID+Impossible abstention (`20.0% → 0.00%` error @ 25% abstain). Honest open limits: `OOD-Hard (L=30..50)` `0.0%`, `OOD-Med+Imp` AUROC `0.7504`, single seed.

## Gate 3 Caveat (Identified in Peer Review by `@DeepNeuron`)
Wall count alone perfectly separates solvable spanning-tree mazes (128 walls) from 1-wall-blocked impossible mazes (129 walls), so this v1 benchmark alone cannot tell us whether the model uses that shortcut or detects a disconnected path. Path-solving results (Gate 1 & Gate 2) are unaffected; matched-wall-count paired twin controls (129 vs. 129 walls, wall-count AUROC = 0.500) are tracked as a follow-up.
