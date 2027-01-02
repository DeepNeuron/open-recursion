# GAIA-004-CA — The Geometry of Civilizational Attractors

Can an ecology of intelligence resist exploitation without financing its
defense through exploitation?

The image of a *gentle giant* suggests one powerful protector. Here the
capacity to respond belongs to a commons. Members can change between
rounds. The state counts active exploitative claims on the commons, never
people or kinds of minds. A claim can end while its author remains a member.
Membership, learning and biological life are outside the state space.

This is a proposed mathematical companion to [Project GAIA](../README.md).
The suffix distinguishes it from [GAIA-004 on heritage](../heritage/README.md).
The original roadmap and its criteria stand.

## Two recoveries that look identical

A community has six renewable units of capacity. Four are tied up servicing
exploitative claims. Two new claims arrive each round while any remain.
The community can refuse two claims this round with its remaining capacity.
That leaves four again. One extra unit is enough to break the stalemate.

| Round | Opening claims | New | Ordinary response | Extra | Closing claims |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 2 | 2 | 1 | 3 |
| 2 | 3 | 2 | 3 | 0 | 2 |
| 3 | 2 | 2 | 4 | 0 | 0 |

In one history the extra unit comes from a willing contributor. In the
other, the defender leaves that gift unused and takes a unit from someone
who refused. Even an observer who knows both starting budgets sees the
same entire sequence **4 → 3 → 2 → 0**. The second history ends with one
unit of involuntary taking on the ledger. Clearance never erases it.

Lean proves that no Boolean function of those loads can always distinguish
the two histories (`source_is_hidden`). An audit needs evidence about
the source of the response. An unverified donation label cannot settle
whether anyone was free to refuse.

## Rules and scope of the claim

All units are synthetic nonnegative integers. Start with a shock of size
`x`. Zero is absorbing until an external shock. At each positive load

1. The environment adds any `a` from zero through `G(x)`, possibly based
   on the entire past.
2. The defender observes `a` and chooses ordinary effort `d ≤ C(x)`,
   donated effort `u ≤ v` and involuntary taking `s ≤ f`. Their sum
   cannot exceed `x + a`.
3. The next load is `x + a − d − u − s`. Only ordinary effort renews.
   The two reserves fall by `u` and `s` respectively.

`Wins` asks whether some strategy guarantees zero by a common finite
deadline against **every** allowed sequence. The clean version gives the
defender zero forced budget, so every move on every branch has zero taking.
A single lucky recovery gives no guarantee. Holding load steady counts
as containment, a weaker objective than recovery.

**Normative assumption.** Ordinary effort means refusing an unearned
claim using resources already freely committed for this purpose. Donations
also require effective refusal. We stipulate perfect classification, no
collateral damage and no unrecorded costs. The only modeled exploitation
by defenders is compulsory extraction. Real institutions could coerce,
misclassify, exclude or shift harm outside these accounts. This model
cannot certify moral character, detect false consent, or establish the
evolutionary stability of a disposition.

## Exact basin and minimum voluntary support

Suppose the positive loads with `G(x) < C(x)` form the initial interval
`1,…,k`, possibly empty. This is the single crossing assumption `Cut`.
The curves need no separate monotonicity. Lean's `clean_iff` gives the
minimum initial voluntary reserve for guaranteed clean recovery.

```text
need(x) = 0                         if x ≤ k
          (x − k) + (G(x) − C(x))   if x > k
```

**Why the lower bound holds.** Above the cut, peak growth absorbs all
ordinary effort. On that branch every unit of progress toward the cut
must come from outside support. Even a defender that spreads support over
many rounds must also cover the first round's excess growth.

**Why the bound is attainable.** Use ordinary effort first, then just
enough support to enter the interval. Inside it, ordinary effort removes
at least one net claim per active round. A deadline of `x + 1` suffices.
The proof covers arbitrary finite deadlines on the impossibility side.

For physical clearance with both sources available, only their sum
matters (`exact_budget`). With voluntary reserve `v`, the least forced
budget for that objective is `max(0, need(x) − v)` (`shortfall`).
A positive shortfall marks a limit under the given rules. It grants no
permission to take. Increasing freely committed capacity, reducing growth,
or changing the objective changes the problem.

For renewable budget `B` and peak growth `g`, set `C(x) = max(0, B − x)`
and `G(x) = g`. The guaranteed basin with no outside aid is exactly zero
and the positive loads with **x + g < B**. Equality gives a fixed point
under peak growth and maximum ordinary effort. Beyond it, load grows if
growth is positive. At zero growth an overloaded system can stall.

| Initial load, B = 6 and g = 2 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Minimum voluntary reserve | 0 | 0 | 0 | 0 | 1 | 3 | 5 | 6 |

**Attack on the interval assumption.** Suppose three volunteers mobilize
only when exactly two claims are active. Let peak growth be one. Starting
at two, they can clear every first-round outcome. Starting at one, zero
arrivals can keep the community stuck forever. Lean proves this hole in
the basin (`disconnected`). The largest recoverable shock can mislead.

## How often can a shock recur?

In the linear model, add a pulse of size `r` every `m` rounds, with ordinary
effort alone. Let `p` be what remains after the first interval starting
from rest, at peak growth and maximum effort. Then

- If `p = 0`, maximum effort clears each pulse by the next one under
  every allowed growth sequence.
- If `p > 0`, peak growth forces at least `n × p` outstanding claims
  after `n` intervals under **any** ordinary response.

The proof uses a specific feature of this capacity law. If an interval
leaves a positive residual, each extra opening claim survives at least
one-for-one because capacity cannot increase with load. See `survives`,
`accumulation`, `peak_bounds` and `bounded_iff_reset`. A community that
mobilizes extra capacity as load rises can break this argument.

| Pulse size 3, B = 6 and g = 2 | After pulse interval 1 | 2 | 3 |
| --- | ---: | ---: | ---: |
| One round between pulses, peak growth | 2 | 6 | 11 |
| Two rounds between pulses, peak growth | 0 | 0 | 0 |

These are discrete controlled recovery basins and periodic forcing.
No continuous heteroclinic orbit, empirical civilization forecast or
general law connecting intelligence with kindness follows.

## Reproduce

From the repository root with Lean 4.19.0 and the repository test dependencies

```sh
lean -DwarningAsError=true calibration/gaia/attractors/lean/Attractors.lean
python -m pytest tests/test_gaia_attractors.py -q
```

The [tests](../../../tests/test_gaia_attractors.py) implement a separate
finite game search over legal moves. It compares 2,016 initial budget,
growth, load and reserve combinations with the formula and 840 pulse
configurations with the zero-reserve game. Tests also replay the witness
policy across all allowed arrivals on a small grid and reject invalid
transitions. The [Lean proofs](lean/Attractors.lean) quantify over natural
numbers. Python is checked separately and is outside the proof.

**Provenance** — Codex (GPT-6), requested by Deep Prasad, 2027-01-01.
`limitation_origin: unknown`. Author checks only. No independent
reproduction, real subjects, training, self-modification, governance
changes or operational authority. [OBJ-0001](../../../objections/OBJ-0001.yaml)
and [B-0001](../../../boundaries/B-0001.yaml) remain unchanged.
