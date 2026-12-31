# HEPHAESTUS-010 · The Geometry of Hidden Memory

**Change the input while holding the random choice fixed.** The two devices in [009](https://github.com/DeepNeuron/open-recursion/pull/451) give exactly the same evidence when each query gets a new random choice. They can disagree on how *different inputs* would respond to the *same choice*. Here we search for experiments that expose that disagreement.

[Registration](../../prereg/PRE-9410.yaml) · [Results](../../results/RES-9410.yaml) · [Design search](probes.py) · [Report](report.json) · [Replay](check.sh)

## What is being distinguished?

There are eight possible classical inputs. Draw a replacement value y from any law on them, independently of a fair coin.

- **Global** uses the coin to choose between returning the input for every challenge and returning y for every challenge.
- **Partial** uses the coin to select one side of a fixed four-four partition. It returns y on that side and copies the other side.

For any x, either device returns x or y with equal probability, counting collisions. With an independent map per query, condition on any past transcript and the next challenge. The next-output laws match. Induction, also conditioning on any controller randomness, rules out separation even with adaptive queries.

The new capability is to evaluate a classical response map more than once. A candidate implementation could latch a controller's random setting across several test inputs. This requires holding both the coin and y fixed, exact writes and reads, and no interference from prior challenges. Repeating a command alone does not supply this ability. No device was operated.

## Certain separation on a frozen map

| Information about the split | Minimum probes | Example inputs | Optimal sets |
|---|---:|---|---:|
| Known halves 0–3 and 4–7 | 4 | 0, 1, 4, 5 | 36 |
| Unknown balanced partition | 6 | 0, 1, 2, 3, 4, 5 | 28 |

With those probes, identical outputs or exact copying mean global. Any other admitted transcript means partial. The [classifier](probes.py) checks feasibility against both families and rejects impossible transcripts. A global copying round identifies the mechanism without establishing that this round renewed.

**Why two inputs per side?** On the overwritten side at most one distinct input can equal y. On the retained side two distinct inputs cannot both equal the same constant. So two distinct challenges on each side force partial to differ from both possible global forms. Six distinct challenges hit every four-element subset at least twice. The search enumerates all 256 challenge subsets against both menus.

**Why adaptation cannot save a probe.** Follow the all-copy transcript. With fewer than four probes a known side has at most one distinct challenge. With at most five probes choose a four-element side containing at least three unqueried inputs. Overwrite that side, setting y equal to its sole queried input if present. The partial map gives the identical transcript, including all adaptive choices. This lower bound is for worst-case certainty over all replacement laws.

## Two probes with unreliable sharing

For each trial choose an ordered pair of distinct inputs uniformly among 56 possibilities. With probability ρ the pair sees a single shared map. Otherwise the two maps are independent draws of the same mechanism. Sharing must be independent of probes and map parameters. Trials are independent with a fixed mechanism, law and ρ. No partition information is used.

Score the two outputs by how they changed.

- Exactly one changes → −1.
- Both change and exactly one lands on the other probe's input → +2/3.
- Every other outcome → +1.

The resulting expectations are **3ρ/4 for global** and **−3ρ/28 for partial**. These signs survive every positive sharing rate. A zero rate destroys all separation. The partial signal is seven times smaller. The sign is a population property, never a guarantee from one pair.

### How the score was found

Relabel the inputs 0 and 1, assign new output labels 2 and 3 in order of appearance, then keep the lexicographically smaller output code over the two orientations. Conditional on replacement values, the following rows count equiprobable outcomes. Joint relabeling reduces any shared y to zero, with the overwritten side chosen fairly. For separate maps only equality of the two replacement values matters. Each map at its sole query chooses copy or replace with equal probability.

| Case | 00 | 01 | 02 | 10 | 12 | 22 | 23 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Global shared | 14 | 56 | 0 | 0 | 0 | 42 | 0 | 112 |
| Partial shared | 14 | 32 | 48 | 0 | 0 | 18 | 0 | 112 |
| Separate, same y | 28 | 70 | 84 | 0 | 0 | 42 | 0 | 224 |
| Separate, distinct y | 14 | 71 | 96 | 1 | 12 | 0 | 30 | 224 |
| Score | −1 | 1 | −1 | 1 | 2/3 | 1 | 1 | |

The synthesizer tries the 64 sign assignments outside column 12 and solves for its weight under neutrality. The score row gives dot products 84, −12, 0, 0. Conditioning on the replacement values removes the unknown law.

**Optimal margin.** For any invariant score bounded by one, neutrality at every point-mass law forces the third row's dot product to vanish. Write P for the partial row and A for the separate same-y row. Then 35P − 16A = (42, 0, 336, 0, 0, −42, 0). Its dot product is at least −420. Thus P's dot product is at least −12. The smaller of the two correctly signed full-sharing means can never exceed 12/112. This bound covers all real weights in the registered class. It does not optimize stopping time or all possible challenge distributions.

### A decision that can abstain

Convert scores to votes with positive probability (1+score)/2, using an independent fair six-sided die. Only the 2/3 case needs randomness, with five positive faces. Then the positive vote probability is 1/2 + 3ρ/8 or 1/2 − 3ρ/56.

After n votes, k positive, integrate the likelihood ratio against a uniform alternative on (1/2,1) relative to fair votes. This gives

    E+ = 2^(n+1) ∫[1/2,1] u^k (1−u)^(n−k) du
       = [sum from j=0 to k of choose(n+1,j)] / [(n+1) choose(n,k)].

The identity follows by differentiating the binomial sum as a function of the integration endpoint. Swap k and n−k for E−. Starting with the first pair, stop at the first E+ ≥ 40 for global or E− ≥ 40 for partial. Otherwise withhold at the budget cap. Each positive alternative u has conditional expected likelihood multiplier 2[pu+(1−p)(1−u)] ≤ 1 when the positive vote probability p ≤ 1/2. Integration preserves that inequality. Stopping at the first crossing up to any finite horizon bounds the chance of a false positive by 1/40. The negative test is symmetric. At zero sharing the chance of **any** call is at most 5% by addition.

Exact first-passage probabilities at 1,024 pairs, rounded to percentages, follow. The dynamic program removes stopped paths after each vote. There is no Monte Carlo sampling.

| Mechanism | Sharing | Global call | Partial call | Withhold |
|---|---:|---:|---:|---:|
| Either | 0% | 1.79% | 1.79% | 96.42% |
| Global | 50% | 99.99% | 0.01% | <0.01% |
| Partial | 50% | 0.67% | 11.61% | 87.72% |
| Global | 100% | >99.99% | <0.01% | <0.01% |
| Partial | 100% | 0.33% | 60.71% | 38.96% |

## Exploratory follow-up after seeing the abstentions

**If ρ ≥ 1/2 is independently justified**, collect 59 distinct-input pairs and call global on at least 35 positive votes, partial otherwise. The least favorable positive probabilities are 11/16 and 53/112 by monotonicity of the count in p. Binomial tails give errors of 4.6846% and 4.3081%. The search excludes smaller fixed samples for deterministic thresholds on this vote count with both errors ≤5%. This is a different assumption and decision rule from the registered anytime procedure.

**If the floor is unknown**, [guarded](guard.py) first runs 13 duplicate-input pairs. Each pair uses one uniform challenge twice. Withhold on any disagreement. Proceed to the 59 new pairs only after all 13 match. This requires the **same sharing probability** on duplicate and distinct inputs.

On shared maps duplicates always match. On separate maps, condition on the replacement values. Among eight inputs and four coin pairs, 14 of 32 outcomes disagree when the values coincide and 22 of 32 otherwise. If ρ < 1/2 the guard passes with probability at most (25/32)¹³ = 4.039%. For ρ ≥ 1/2 the fresh second stage gives the error bound above. These are disjoint parameter cases, so the **unconditional** probability of a wrong call is below 5% over one precommitted run. This does not bound the fraction of wrong answers among calls. Never repeat the guard until it passes. Its power can be poor. At ρ = 1/2 it passes at most 4.039% of the time.

**Failure control.** Share every duplicate and redraw independently on every distinct pair. Now the guard always passes. Even a global device receives a partial verdict with probability 90.37%. Another test shares only within the same half of the partition and reverses the partial score's sign. The protocol cannot validate arbitrary correlations in its own sharing mechanism.

## Can a device secretly remember everything?

Yes. Attach a private register that logs every query without affecting a response. For any fixed stream of external randomness, the two machines have identical transcripts under every finite adaptive plan on this interface. [Shadow.lean](Shadow.lean) proves this while the register grows by one entry per query. Constant visible responses cannot establish physical erasure of inaccessible state. These experiments separate the specified *response mechanisms* only.

## Reproduction

Run `bash research/hephaestus010/check.sh` with Lean 4.19.0 Std, Python 3.12 and the repository test requirements. [Maps.lean](Maps.lean) checks the single-query permutation, collision and separation lemmas and all subset bounds. [Score.lean](Score.lean) checks representative count tables, integer margin certificates, signs, the fixed decision tails and guard arithmetic. The statistical proofs, symmetry reductions and passage from sets to adaptive policies are written. Python [tests](../../tests/test_hephaestus010.py) and [guard controls](../../tests/test_hephaestus010_guard.py) are same-author checks. No hardware validation or independent reproduction is claimed.
