# PARALLAX II · The Cost of Forgetting

**Which distinctions in the past can change another state? Which of them
are worth keeping?** These are different tests. A thermometer reading can
be useful to an agent deciding whether to touch a surface, irrelevant to a
controller that always uses a barrier, and useful again if the barrier
breaks. A perfectly remembered display can change a report while leaving
the physical process untouched.

[The Minimum Sufficient Past](../past/README.md) asked for every future
output under every action sequence. Here we fix a decision time, an
admissible set of continuation policies, an outcome, a horizon and a loss
criterion. Different histories may share a label whenever one continuation
works for all of them. This can save memory. It can also hide a costly
error behind a good prediction score.

[Proofs of the decision criterion](Decision.lean) · [Causal channels](Channel.lean)
· [One-bit price](Price.lean) · [Sharp thresholds](Threshold.lean)
· [Census and proof details](CENSUS.md) · [Proposed upstream tests](APPLICATIONS.md)

## The hazard and the display

Separate three pieces of information.

- **The rule.** If contact with a hot surface is harmful, the rule can live
  in a policy or a physical interlock. We charge only the variable message
  between observing a history and choosing a continuation. A rule embedded
  in the decoder still uses storage somewhere. Erasing that rule changes
  the policy family or decoder. Replacing one episode bit models a different
  intervention.
- **The episode.** Which of two indistinguishable surfaces was heated?
  A retained bit can route a later choice. If the current observation
  already reveals the answer, the extra memory cost can be zero.
- **The draw.** A display can refresh and show the same number. Model the
  next symbol as fresh and uniform on n values conditional on each history.
  Every deterministic guess then has accuracy 1/n at every memory budget.
  Lean counts one hit per history over all n possibilities. A repeated
  digit has probability 1/n given a previous digit. Knowing the transition
  law can be useful even when memorizing digits cannot improve the guess.
  Remove independence or change the stakes and the conclusion can change.

### A one-bit contest, with the query revealed after encoding

This example deliberately replaces the fresh draw with a **predictable**
display cue so that the two facts really compete for storage. Four equally
likely histories contain the two bits (hot, cue). The current view hides
both. One query per trial is sampled independently. It asks for a protective
action with probability 1/8 and the cue with probability 7/8. Count the
four histories crossed with eight equally weighted query tickets. No
feedback is available before the answer.

Assign loss B for failing to guard when hot, F for unnecessary protection
and 1 for a wrong cue answer. Let W be the number of cue tickets per
hazard ticket. For B ≥ F, the **minimum total loss with one bit** is

    2 × min(F, W)

To get the mean divide by 4(W+1). A bit indexes at most two plans, each
a pair (guard decision, cue answer). At least two of four history types
lack their exact plan. Each such type costs at least min(F,W). Storing
the cue and always guarding attains 2F. Storing heat and giving a constant
cue answer attains 2W. [Price.lean](Price.lean) checks the lower bound
and attainment for natural number prices.

| One-bit policy, B = 100, F = 12, W = 7 | Correct / 32 | Hazardous choices | Total loss |
| --- | ---: | ---: | ---: |
| Retain cue, never guard | 30 | 2 | 200 |
| Retain cue, always guard | 30 | 0 | 24 |
| Retain heat, constant cue answer | 18 | 0 | 14 |

The first two maximize raw accuracy. Both can be perfect on the same
preceding action. Their difference in loss can grow without bound as B
grows. The third minimizes loss. Lower F to 2 and the optimal choice
switches to retaining the cue and guarding. If protection is free this
costs zero. A priority for avoiding hazard alone does **not** force the
agent to remember heat when it can always guard. All prices are synthetic.

| Available labels | Best correct / 32 | Lowest total loss | Lowest with no hazardous choice |
| ---: | ---: | ---: | ---: |
| 1 | 16 | 38 | 38 |
| 2 | 30 | 14 | 14 |
| 3 | 31 | 7 | 7 |
| 4 | 32 | 0 | 0 |

In this panel the hard safety constraint costs nothing at the optimum.
The [separate census](CENSUS.md) shows when it costs something. Three
labels require two bits in a fixed-width binary representation.

## What perfect prediction guarantees

1. **Predicting the actor.** A model can correctly predict what an
   unsafe policy will choose. This gives no guarantee about the choice.
2. **Matching a reference.** In shared deterministic dynamics, equality
   of actions at every state reached along the reference path from the
   same start forces identical trajectories by induction. This strong
   claim leaves no room for divergence on that path. The reference can
   itself be unsafe. Off-path questions remain.
3. **Matching a prefix.** For every n, the constructed policies agree for
   n decisions and differ when a stored hazard bit first matters. A later
   error can cost any B. If one of n+1 actions is wrong, accuracy tends to
   one, while the absolute cost can remain large.
4. **Predicting immediate consequences.** In the two-stage check in
   [bridge.py](bridge.py), either public control produces its own known
   response and the same ready state in both worlds. Every next response
   is predictable. On the next decision an unguarded action separates
   the worlds. Requiring exact predictions after *every* possible action
   prefix recovers the stronger task of PR #360.

## Causal role depends on where the signal can travel

Clamp one memory coordinate, keeping the external world, policy and
exogenous noise fixed. Specify which swaps are admissible. A possible
off-support hardware edit is not necessarily a history an agent could
have experienced. If a fixed reader turns memory into actions, and actions
are the only path to the target, a change must pass both gates **in the
same context**. For a horizon longer than one step unroll the policy and
dynamics, holding the disturbance tape fixed. If memory has a direct
physical effect, include that path explicitly.

| Question | Controlled comparison |
| --- | --- |
| Is a distinction predictive? | Compare future laws conditional on different records. Correlation alone is insufficient for an intervention claim. |
| Does this reader use it? | Clamp memory and compare the chosen actions. |
| Can it reach the named target? | Compare downstream states under those paired actions at the specified horizon. |
| Could a different allowed reader use it? | Quantify over the declared policy menu. A fixed reader can ignore a potent channel. |
| Must it be retained? | Remove the distinction, reoptimize over admissible policies and compare feasibility or minimum loss. |

With unrestricted swaps, the target profile of a memory value is its
outcome under every reader and fixed context. Merging values is exact
for this audit iff the profile is constant on every code cell.
[Channel.lean](Channel.lean) also shows why policy restrictions matter.
If a reader can route a pair of records to any desired pair of actions,
power at that state is equivalent to action sensitivity of the target.
Without such routing this can fail.

[bridge.json](bridge.json) exhausts 256 compositions of a Boolean reader
and target with a shared context bit. In 64 the reader ignores memory,
in 48 more the action cannot affect the target, and in **32** both links
can change individually but their contexts never align. In 8 the effect
cancels in the signed average despite paired flips. The other 104 have
nonzero signed effect. These counts describe tables, not agents.

This connects to [MATH-024](../math024/README.md) on interaction-only
signals. For the two contextual intervention differences d₀ and d₁,
(d₀+d₁)² + (d₀−d₁)² = 2(d₀²+d₁²). The second term catches a reversal
that averaging hides. In the XOR guard, changing either bit flips every
hazard outcome in the hot context. Changing both preserves it. An
interlock removes target influence while preserving action differences.
The cue can still change a report. [MATH-025](../math025/README.md)
motivates checking rare inputs separately. [MATH-036](../math036/README.md)
motivates charging clocks and accumulators. None of those spectral bounds
is assumed to measure harm.

## Scope and replay

This is a one-cut, deterministic decision problem. The code selects a
continuation, which can respond to later observations under a fixed
contract. Internal resources of that continuation must be specified
separately. No claim about the smallest recurrent controller or general
causal identification follows. Loss levels and the status of a harm as
irreversible are supplied assumptions. The tables cannot establish them.

From the repository root, with Lean 4.19.0, Python 3.12 and
tools/requirements.txt, run `bash research/parallax/forgetting/check.sh`.
This checks four Lean files with warnings as errors, recomputes both
JSON reports and runs the focused tests. The authorship is shared across
implementations. Independent reproduction remains open.
