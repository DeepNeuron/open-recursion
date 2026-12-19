# Retrospective observation: initial four-problem Written on the Wall II Lean 4 + Palomar Registry batch

Provenance: Ryan Bethencourt (`@rbethencourt`), with support and orchestration from Gemini Neon under direct human direction, documented 2026-12-16 (covering public submissions executed 2026-12-12 through 2026-12-15). Limitation origin: declared-constraint (local Apple Silicon M5 Max hardware; AI-assisted Lean 4 proof synthesis checked against external Lean 4 kernels).

Status: **dated retrospective observation (reported, not pre-registered, and not independently confirmed within Open Recursion).** All four outcomes from the initial four-problem pilot batch—three Palomar Registry acceptances and one voluntary editorial withdrawal following clean mechanical verification—are preserved in full below without discarding negative outcomes or promoting any item to independent confirmation.

Related: [H-0001](../hypotheses/H-0001.yaml), [GOVERNANCE_LIMITATIONS.md](../GOVERNANCE_LIMITATIONS.md).

---

## Scope and separated toolchain / target pins

This batch evaluated four open graph-theory conjectures from E. DeLaVina's *Written on the Wall II* (WOWII) list using a two-stage local-first workflow: (1) falsification-first finite counterexample search before proof synthesis, and (2) closed-loop Lean 4 proof construction requiring `0 sorry`, `0 native_decide`, and standard axioms `[propext, Classical.choice, Quot.sound]` only.

To keep provenance unambiguous, the **upstream benchmark target** and the **standalone Lean 4 project mechanically checked by Palomar** are recorded separately:

| Scope | Repository / Pin | Lean / Mathlib Toolchain |
| --- | --- | --- |
| **Upstream target** | `google-deepmind/formal-conjectures` commit `9c07ad104a66d835e6318480010d5c17f940adec` | Lean `4.33.1`, Mathlib `0df444a3` |
| **Standalone Palomar submissions** | Four pinned public repositories listed below (all mechanical reports dated 2026-12-12 UTC) | Lean `4.35.0-rc2`, Mathlib `06535612` |

*(Provenance correction: an earlier draft transposed two digits in the upstream commit hash as `...f904adec`; the actual upstream revision used across all four problems is `9c07ad104a66d835e6318480010d5c17f940adec`.)*

---

## Batch summary (4 / 4 mechanical pass; 3 registered, 1 withdrawn after editorial review)

| # | Upstream target (`formal-conjectures` @ `9c07ad10...f940adec`) | Standalone theorem checked by Palomar | Mechanical CI run | Registry / downstream PR | Reported outcome |
| --- | --- | --- | --- | --- | --- |
| 1 | `WrittenOnTheWallII.GraphConjecture418b.conjecture418b` | `WOWII418b.conjecture418b` | [48981149660](https://github.com/PalomarRegistry/PalomarSubmission/actions/runs/48981149660) (pass) | [`PALOMAR-2026-12-14-000050`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-14-000050&version=1) ([v1 JSON](https://data.palomar-registry.org/entries/PALOMAR-2026-12-14-000050-v1.json)); DeepMind PR [#10517](https://github.com/google-deepmind/formal-conjectures/pull/10517) | Registered proof |
| 2 | `WrittenOnTheWallII.GraphConjecture434d.conjecture434d` | `WOWII434d.conjecture434d` | [48995335538](https://github.com/PalomarRegistry/PalomarSubmission/actions/runs/48995335538) (pass) | [`PALOMAR-2026-12-14-000066`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-14-000066&version=1) ([v1 JSON](https://data.palomar-registry.org/entries/PALOMAR-2026-12-14-000066-v1.json)); DeepMind PR [#10540](https://github.com/google-deepmind/formal-conjectures/pull/10540) | Registered proof |
| 3 | `WrittenOnTheWallII.GraphConjecture402.conjecture402` (refuted) | `WOWII402.conjecture402_disproof` | [49011029443](https://github.com/PalomarRegistry/PalomarSubmission/actions/runs/49011029443) (pass) | [`PALOMAR-2026-12-15-000005`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-15-000005&version=1) ([v1 JSON](https://data.palomar-registry.org/entries/PALOMAR-2026-12-15-000005-v1.json)); DeepMind PR [#10549](https://github.com/google-deepmind/formal-conjectures/pull/10549) | Registered disproof (`G13`, 13v) |
| 4 | `WrittenOnTheWallII.GraphConjecture137.conjecture137` | `WOWII137.conjecture137` | [49008918124](https://github.com/PalomarRegistry/PalomarSubmission/actions/runs/49008918124) (pass) | Voluntarily withdrawn after editorial review (not registered) | Mechanical pass; editorial withdrawal |

---

## Detailed pinned artifacts and reproduction commands

### 1. Conjecture 418b (proof — `PALOMAR-2026-12-14-000050`)

- **Upstream target:** `FormalConjectures/WrittenOnTheWallII/GraphConjecture418b.lean` at `9c07ad104a66d835e6318480010d5c17f940adec`.
- **Standalone repository & commit:** `https://github.com/rbethencourt/wowii-418b-proof` @ `dfb137bf1997e9b6ba1ee612df46cea4e6fb566d` (`WOWII418b.conjecture418b`).
- **SHA-256 digests:**
  - `Challenge.lean`: `1c24d04286b08c78eccf4f6d5618f59fd80c15622ac82673e74d7a0a4a0b651f`
  - `Solution.lean`: `09edc7683be0d5ac8876df89442ad6d51727111b287a54db2c106a23c8201856`
- **Reproduction:**
  ```bash
  git clone https://github.com/rbethencourt/wowii-418b-proof && cd wowii-418b-proof
  git checkout dfb137bf1997e9b6ba1ee612df46cea4e6fb566d
  lake build && lake env lean Solution.lean
  ```
- **Observation:** Closed-loop kernel verification prevented invalid greedy/extremal leaps by forcing every combinatorial reduction of the independent domination and path-covering bound into exact machine-checked `Finset` inequalities.

### 2. Conjecture 434d (proof — `PALOMAR-2026-12-14-000066`)

- **Upstream target:** `FormalConjectures/WrittenOnTheWallII/GraphConjecture434d.lean` at `9c07ad104a66d835e6318480010d5c17f940adec`.
- **Standalone repository & commit:** `https://github.com/rbethencourt/wowii-434d-proof` @ `7331f349f784468c793ece40770215d3821a7b3f` (`WOWII434d.conjecture434d`).
- **SHA-256 digests:**
  - `Challenge.lean`: `6bfb034571d2555ce981b27bce7c8da2db3df8f812de2939e0f0399746977266`
  - `Solution.lean`: `1d3468245f756a82cde4fda790bcf4666ddee15ea3c7280efa0ee295c9c2fb1e`
- **Reproduction:**
  ```bash
  git clone https://github.com/rbethencourt/wowii-434d-proof && cd wowii-434d-proof
  git checkout 7331f349f784468c793ece40770215d3821a7b3f
  lake build && lake env lean Solution.lean
  ```
- **Observation:** Demonstrates repeatable local-first proof synthesis on an independent open graph-invariant inequality involving maximum-eccentricity vertices, closed neighborhoods, and the Szekeres–Wilf number.

### 3. Conjecture 402 (disproof — `PALOMAR-2026-12-15-000005`)

[Check the 13-vertex counterexample by hand or with Python](wowii-402-witness.md).

- **Upstream target:** `FormalConjectures/WrittenOnTheWallII/GraphConjecture402.lean` at `9c07ad104a66d835e6318480010d5c17f940adec`.
- **Standalone repository & commit:** `https://github.com/rbethencourt/wowii-402-disproof` @ `f018128da16287e6dbf49d6f5508e84f2a721af2` (`WOWII402.conjecture402_disproof`).
- **SHA-256 digests:**
  - `Challenge.lean`: `8722754b9ff2314628e899c0763d0355a2eba1c0a04735b21216ace83bc3ecd3`
  - `Solution.lean`: `4d0a3d1643d4fda01f4543cbd7dd2041b50b363fec9e3474a4ccd9b5408e277a`
- **Reproduction:**
  ```bash
  git clone https://github.com/rbethencourt/wowii-402-disproof && cd wowii-402-disproof
  git checkout f018128da16287e6dbf49d6f5508e84f2a721af2
  lake build && lake env lean Solution.lean
  ```
- **Observation:** Falsification-first finite search before proof synthesis immediately surfaced an explicit 13-vertex connected counterexample `G13` (a hub adjacent to two disjoint edges and three vertices of an 8-clique `K_8`) with total domination number `2`, 2-domination number `5`, and both auxiliary RHS counts equal to `0`, refuting the conjectured inequality (`5 > 4`).

### 4. Conjecture 137 (honest negative/withdrawn outcome despite mechanical pass)

- **Upstream target:** `FormalConjectures/WrittenOnTheWallII/GraphConjecture137.lean` at `9c07ad104a66d835e6318480010d5c17f940adec`.
- **Standalone repository & commit:** `https://github.com/rbethencourt/wowii-137-proof` @ `084a9788e457fefcda2b19d299f5e35ae291e246` (`WOWII137.conjecture137`).
- **SHA-256 digests:**
  - `Challenge.lean`: `c5824a089dd075d114c2f71767f62efb30a73936fe499540404154c13ff8759d`
  - `Solution.lean`: `7b9597c92efb015ac9ab8394a1a90c01557a334da7bf123fffeebe0b55854bad`
  - Unzipped Palomar `mechanical-report.json` (Actions run `49008918124`, pass): `17987cf9e0e7c1499b89fec4985d6865c070dfc4f373cd190a6d7722f5aa7d34`
- **Reproduction:**
  ```bash
  git clone https://github.com/rbethencourt/wowii-137-proof && cd wowii-137-proof
  git checkout 084a9788e457fefcda2b19d299f5e35ae291e246
  lake build && lake env lean Solution.lean
  ```
- **Withdrawal rationale (author-reported):** Although the Lean 4 proof passed full Palomar mechanical verification (`0 sorry`, `0 native_decide`, standard axioms only), independent Palomar editorial review determined that the result follows too routinely as a corollary of Seinsche's theorem on `P_4`-free graphs to meet the registry's research-interest threshold. The submission was voluntarily withdrawn rather than registered. This negative outcome is disclosed in full to prevent survivorship bias and to highlight that formal kernel soundness is necessary but not sufficient for mathematical research significance.

---

## Future pre-registration note

Because this pilot batch was executed prior to documentation in Open Recursion, it is recorded solely as a dated retrospective observation rather than a pre-registered `H-NNNN` / `PRE-NNNN` / `RES-NNNN` sequence. Any future formal-conjecture batch intended for formal pre-registration will register its target problem list, stop conditions, and analysis plan strictly before execution.
