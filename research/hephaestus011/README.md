# HEPHAESTUS-011 · The Geometry of Causal Memory

**Can selection favor passing on a question when the answer changes every generation?** Yes, in this finite model. The two winning rules tell the next generation which sensor to read. Neither can predict today's fresh answer from the inherited bit alone. If answers persist strongly enough, the winners instead pass on yesterday's answer and skip the measurement.

[Registration](../../prereg/PRE-9411.yaml) · [Result](../../results/RES-9411.yaml) · [Search](selection.py) · [Exact scores](report.json) · [Lean proof](Selection.lean) · [Replay](check.sh)

## A family of eight decisions

Two channels are labeled 0 and 1. The live channel J returns today's answer B. The other channel returns zero. Initially J and B are independent fair bits. Between generations the location stays put with probability p and the answer repeats with probability q. The two transitions are independent.

Each descendant receives one bit, initially zero. It can guess either answer for free or pay c to query one channel and apply any Boolean function to the reading. After commitment it learns the correct answer, even if it guessed. It receives no location label. It sends a bit to the next descendant. The mechanism for writing and reading the bit is inherited as a fixed rule.

A decision earns 8 units plus 8 for correctness minus any probe cost. Fitness is **expected total family payoff over eight generations**. Type shares are updated once per family episode, in proportion to fitness. Each episode restarts the environment and message. Types begin equally represented. This is selection on standing variation with an assumed communication channel. It models neither mutation nor the origin of communication. It does not describe the transmission of acquired memories in humans.

## What emerged

In the primary setting p = 0.9, q = 0.5, c = 1. The only maximizers among 5,184 rules differ in which port they try first. In one orientation the bit is the next query's address.

1. Read the indicated channel and report its output.
2. If the truth is zero, both channels would have returned zero. Keep the old address.
3. If the truth is one, a hit identifies the live channel and a miss identifies the other one. Pass on that address.

For example, a parent probes channel 0 and reads zero. Learning that the correct answer was one lets it send “try channel 1.” The child may discover that today's answer is zero. In this case the parent's mistake provided useful guidance even as its answer expired.

The incoming bit is computed before today's independent fair answer exists. It can help locate evidence while giving zero predictive advantage for guessing that answer without observing. It can still carry information about past answers. “Question” means an instruction choosing a measurement, with no language or conscious intent assumed.

| Eight-generation environment | Best expected payoff | Best without a message | Copy the last answer | Maximizers |
|---|---:|---:|---:|---|
| Location stays 90%, fresh answer, c = 1 | 112.4459 | 104 | 96 | 2 track the last identified location |
| Location stays 50%, fresh answer, c = 1 | 104 | 104 | 96 | 368 tied, no transmission gain |
| Location stays 10%, fresh answer, c = 1 | 112.4459 | 104 | 96 | 2 anticipate the switch |
| Location stays 90%, answer repeats 95%, c = 1 | 121.2 | 104 | 121.2 | 2 encode the last answer |
| Location stays 90%, fresh answer, c = 5 | 96 | 96 | 96 | 192 tied, guessing suffices |

The primary winner probes every generation and averages 88.19672% accuracy. An incorrect address can hide a positive answer. These are expected-payoff results, with no guarantee of perfect rediscovery. Different programs can be equivalent on reachable histories, so tie counts count rule tables.

**Remove the delayed truth signal.** Constrain the message to ignore the true answer whenever the readout is the same. Among the 1,296 such rules the primary best falls to 108.1635328, still above 104. One winner stays on a positive reading and switches on zero. This is a restriction on the update rule. Correctness continues to affect fitness.

## Why selection changes the population

Let Wᵢ be expected family payoff. For share fᵢ, the update is fᵢ′ = fᵢ Wᵢ / Σⱼ fⱼ Wⱼ. Relative odds multiply by the payoff ratio. With equal initial shares, after t episodes the two primary winners together occupy

    2 W_best^t / Σᵢ Wᵢ^t.

Their combined share rises from 0.03858% to 57.39076% after 100 episodes and 99.85091% after 500. Only the two maximizers survive in the infinite-round limit under these initial conditions. The speed depends on the chosen baseline payoff, episode length and starting distribution. A rule absent initially cannot appear through this update.

## Exhaustive search and proof scope

One incoming bit value admits 8 no-probe rows (2 guesses × 4 updates on truth) and 64 probe rows (2 ports × 4 decoders × 8 updates on the three possible readout/truth pairs). A positive read with false truth cannot occur. Squaring 72 covers all 5,184 deterministic time-homogeneous rules, including mixtures of probing and guessing across bit states. Requiring equal rows implements the no-message baseline. Exact integer backward values are checked against independent forward probability propagation for every rule and environment. The displayed shares use rounded rational values.

**Beyond eight generations.** [Selection.lean](Selection.lean) proves a stronger weak optimality statement for fresh fair answers. Let the location stay and switch weights be natural numbers a ≥ b with positive sum. The current best address is a most likely location. Probe cost is an integer in 0, 1, 2. For every finite horizon the tracking rule attains the value of an observer with the entire feedback history, even one granted the live location after every positive truth regardless of whether it paid to observe.

- With location masses x and y, a guess earns 12 in expectation. Reporting the output of the likelier port earns 12 − c + 4 max(x,y)/(x+y). This is at least 12. The stage lemma checks all decoders, including inverted and constant outputs.
- On a zero truth, the posterior location masses advance to (ax+by, bx+ay), preserving which is larger. On a one truth, the oracle learns the location and advances from that known location. The tracking rule obtains that same knowledge from the readout and the delayed truth.
- The oracle's information branches are independent of its chosen action. Induction bounds all its policies by the tracking rule. An actual deterministic history-based experiment can reconstruct all its past readings from those events and its own actions. This last interpretation is a written reduction.

The kernel checks the exact primary value 8784836/78125, the one-bit implementation and the pairwise odds inequality. The five finite searches, uniqueness claims, percentages and forward cross-checks use Python. Optimality does not imply uniqueness for every persistence, cost or horizon.

## Earlier exploratory result · why a loop can matter

[Hephaestus011.lean](Hephaestus011.lean) predates the selection registration. It continues the [hidden-register limit in 010](../hephaestus010/README.md). In a separate worst-case model, one of n locations carries an arbitrary new Boolean answer. A reliable location-dependent message with m possible values and k fresh adaptive probes can guarantee discovery exactly when **n ≤ mk**, for m positive and a freely chosen encoding.

On the all-zero transcript each message's decision tree must query every location compatible with that message. Otherwise a hidden one there gives the same transcript. Conversely the location modulo m partitions the possibilities into buckets of size at most k. Probe the indicated bucket. If every location remains possible under one label, that label alone requires n probes.

In the loop example A toggles a gate. B toggles a load and incorporates a cue by XOR only when the gate is open. ABAB and AABB end at the same visible controls, but the first records the cue and the second does not. A second loop undoes the first. A subsequent query can reveal this difference. This is a discrete example of path dependence in the spirit of [epistemic holonomy](../parallax/math005/HOLONOMY.md). The coupling is specified. Once an acquired state and an initialized state coincide, future state-only observations cannot distinguish their origins. Without a bound on delay, no finite quiet period rules out a later effect.

The capacity theorem counts future probes only. In contrast, the selection experiment pays for each generation's probe, has location drift, and receives feedback after committing. It asks how a useful clue can be maintained without handing the parent a location label.

## Reproduce

Run `bash research/hephaestus011/check.sh` at the repository root with Lean 4.19.0 Std, Python 3.12 and the repository test dependencies. The script checks both Lean files and axiom reports, regenerates the JSON byte for byte and runs all HEPHAESTUS tests. [Tests](../../tests/test_hephaestus011.py) are same-author checks. No organisms, trained models or physical hardware were used.
