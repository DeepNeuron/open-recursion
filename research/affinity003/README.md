# Affinity III — The Geometry of Irreplaceable Experience

**Can a learner need to act personally even after an ideal lesson?** Yes, when the available lessons leave a decision-relevant ambiguity that only an action through this learner's interface can resolve. An omniscient teacher allowed to communicate the missing fact can remove that necessity.

[Affinity II](https://github.com/DeepNeuron/open-recursion/pull/450) considered how choosing useful evidence changes subsequent reasoning. Here the teacher can provide the entire public response function. The question is whether the learner can use a different control interface afterwards. This is a synthetic decision problem. “Knowledge” means a guaranteed correct decision across compatible worlds. A lucky hit does not count. No claims about consciousness, human motor learning or the intrinsic value of personal experience follow.

## A teacher who can elicit every movement

Consider a device with a sensory stage and a motor stage. Each can preserve a direction or reverse it. A teacher can apply any stimulus, move the learner through both directions, show its responses and answer any question about the public map. The teacher cannot see the internal command or set it directly. The learner can set that command during voluntary practice.

| Device | Sensory stage | Motor stage | External left stimulus | External right stimulus | Command needed to move right |
| --- | --- | --- | --- | --- | --- |
| A | Preserves | Preserves | Left | Right | 1 |
| B | Reverses | Reverses | Left | Right | 0 |

Write the two hidden reversals as bits s and m. The visible response to x is x XOR s XOR m. Swapping both bits leaves it unchanged. Any voluntary command c produces c XOR m, which changes under that swap. The indistinguishability arises from composing two maps. The goal is an ordinary future motion, with no requirement to certify who performed it.

One trial through the learner's command interface determines m from the chosen command and observed motion. This happens **before** the desired direction is known. The conclusion survives an arbitrarily long public lesson, since even the whole external response map is identical. It breaks in several informative ways.

- **Expose the intermediate signal.** With the internal command and its resulting motion, a spectator can infer m from a single reflex.
- **Allow a proxy.** A teacher able to drive the same internal command channel and report the result can perform the trial. An exact simulator also suffices.
- **Keep the original interface.** If the final question is which stimulus to apply, the public response map already answers it.
- **Allow drift.** If the motor orientation changes arbitrarily after practice, learning yesterday's mapping gives no guarantee today.

The required resource is access to a particular causal connection. It becomes personal only if the learner is the sole party with that access.

## The boundary for any lesson

For a world w let V(w) be every fact available without personal action and let S(w) be the set of successful decisions. A decision based on V exists precisely when, for every possible view v,

```math
\bigcap_{w:\,V(w)=v} S(w) \ne \varnothing.
```

The forward direction uses the decision already made on v. The reverse picks one common answer per possible view. For a later goal, a decision can be a complete table of answers indexed by that goal. This is a criterion for a public-information guarantee. To establish irreplaceability one must **also** give a successful active strategy and account for every permitted substitute.

Checking pairs can mislead. In three worlds each banning a different one of three buttons, every two worlds share a safe choice. No choice works in all three. Conversely, any teacher who knows the answers to every learner-specific query can simulate the entire adaptive experiment. These statements concern exact answers with unlimited computation. They do not bound approximate, costly or probabilistic teaching.

## How many experiences are necessary?

There are n commands and n outputs. The stable mapping is an unknown bijection. Public demonstrations identify every output but say nothing about its command label. A personal probe reveals the output of one chosen command. After practice any k-element acceptable set is announced, with 1 ≤ k ≤ n. The learner gets one final command. The exact worst-case number of practice trials is

```math
q^*(n,k) = n-k.
```

**Lower bound, including adaptive plans.** Run the plan against the identity mapping. After fewer than n−k trials, choose k unseen labels as the goal and one more unseen label outside it. If the plan's final command misses, identity witnesses failure. Otherwise exchange its output with the spare output. The entire history replays unchanged, including every adaptive choice. The final command now misses. Although constructed from the plan, this second wiring is fixed for the entire trial.

**Upper bound.** Probe any n−k distinct commands. If an observed output belongs to the goal, use its command. Otherwise the untried commands reach exactly the k acceptable outputs. Any one works. This yields a guarantee without identifying the complete wiring. With four controls, a learner can reach any two-port target after two checks and still be unable to say which of the two remaining commands leads to which port.

## Registered four-control census

[Registration](../../prereg/PRE-9472.yaml) · [Results](../../results/RES-9472.yaml) · [Exact counts](census.json)

A public chart marks which command/output pairs are possible. The 65,536 labeled charts yield 37,823 feasible charts and 7,443 distinct nonempty families of bijections. Counts weight labeled charts equally. These are counts of mechanisms without a real-world sampling model.

| Acceptable ports | 0 trials | 1 trial | 2 trials | 3 trials | Charts saving a trial by adapting |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 13,032 | 16,176 | 8,154 | 461 | 264 |
| 2 | 23,760 | 12,474 | 1,589 | 0 | 0 |
| 3 | 34,434 | 3,389 | 0 | 0 | 0 |
| 4 | 37,823 | 0 | 0 | 0 | 0 |

The first four numeric columns give minimum worst-case adaptive depth. [census.py](census.py) partitions the surviving permutations by each response and minimizes worst remaining depth. [alternate.py](alternate.py) instead forces edges, rebuilds the matrix of supported edges using a recursive assignment search and asks whether a budget suffices. Both also check fixed batches. No disagreement across 151,292 chart/goal-size comparisons.

**An adaptive exception.** A can reach ports 1, 3, 4. B can reach 1, 2, 4. C and D can reach 1, 2, 3. There are eight possible wirings. Probe C. If it reaches 3, probe B. Otherwise probe A. Those two answers identify the wiring. Every fixed pair leaves a collision. This exception concerns a restricted chart and therefore agrees with the full-uncertainty theorem.

## The price of replacing practice

Change the premise. A teacher can now inspect the true wiring and send one symbol **before** practice from a shared alphabet. The target still arrives last. Count distinct messages, with one meaning no wiring-specific information.

| Acceptable ports | 0 trials | 1 trial | 2 trials | 3 trials |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 24 | 6 | 2 | 1 |
| 2 | 12 | 3 | 1 | 1 |
| 3 | 3 | 1 | 1 | 1 |
| 4 | 1 | 1 | 1 | 1 |

**Registered singleton row.** An exact answer sheet identifies the inverse wiring. For a fixed message, q distinct probes yield at most n!/(n−q)! possible paths, even adaptively. Repetitions reveal nothing new. Covering n! wirings therefore requires at least (n−q)! symbols. For sufficiency, fix the first q commands. The teacher sends the rank of the remaining output sequence relative to its own sorted order. The learner's q probes identify the remaining output set, allowing reconstruction by rank. After two of four probes, a single bit selects the order of the remaining two outputs. The teacher can predict the fixed prefix without observing the future.

**Supplementary wider targets.** [lessons.py](lessons.py) enumerates every answer sheet for the r = 4−q remaining commands and every target avoiding the observed outputs. Let M be the maximum number of remaining permutations handled by any one sheet. There are at most 4!/r! paths per message, each covering at most M wirings, so at least ceil(r!/M) symbols are necessary. A fixed prefix and the explicit [sheet covers](lessons.json) meet that bound in all 16 cells. If k exceeds r the list of residual targets is empty and a single sheet suffices. All 1,440 wiring, budget and target checks passed.

## Verification and limits

Run from the repository root using Lean 4.19.0 Std, Python 3.12, Bash and cmp.

```sh
bash research/affinity003/check.sh
python -m pytest tests/test_affinity003.py -q
```

[Experience.lean](Experience.lean) proves the common-choice criterion, transcript invariance and substitution, pairwise counterexample, two-stage device results, general n−k lower and upper bounds, and a decision-tree capacity bound. The Lean price result assumes the explicit branching schedule and coverage of 24 leaves. The decision-tree normalization and general factorial construction are arguments above. Python supplies the chart counts and finite codes, with [tests](../../tests/test_affinity003.py) for each construction and failure case. Both computational routes and the proofs are same-author checks. Independent reproduction is welcome.
