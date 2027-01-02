# The Geometry of Recursive Coevolution

**Can each learner acquire something it can keep, use it to help the other
learn again, and still walk away?** Yes, in this symbolic model. Seeing
both improve together is insufficient evidence for that conclusion.

Imagine two workshops. Each learns to make a new instrument from a
demonstration by the other. The next exchange needs the new instruments.
If either declines, both keep the instruments and know-how they already
have. A subscription that revokes the instruments on exit fails this test
even if its performance during cooperation looks identical.

[SYMBIOSIS](../../calibration/symbiosis/README.md) studies attainable
joint futures. [PARALLAX-046](../../calibration/hermes_desk/p046/README.md)
asks what remains after assistance ends. Here the retained gain must
itself enable the partner's next gain. This is a mathematical proposal
and synthetic audit, with no observations of human or AI learners.

## What changes hands?

A level n learner independently holds and can demonstrate skills 0 through n.
A working exchange lets each side use the other's **pre-round** lessons.
A learner advances by one if the partner can demonstrate the learner's
current highest skill. Otherwise it stays put. At unequal levels only the
lower side advances. At equal levels both gain a new skill without losing
any old one. This specific rule assumes complementary demonstrations.
The model supplies an unbounded ladder of skills.

| Intervention starting from equal level n | A after exchange | B after exchange |
| --- | --- | --- |
| Both demonstrate | n+1 | n+1 |
| On the next exchange, A withholds just its new lesson | n+2 | n+1 |
| Instead B withholds just its new lesson | n+1 | n+2 |
| Instead either vetoes the next exchange in a safe mode | n+1 | n+1 |

Withholding is a diagnostic intervention on the teaching rule. A veto
ends the interaction before exchange. They are different operations.
An alternative law where everyone advances alone reproduces every
synchronized gain. It fails the withholding comparison. See
`feedback`, `reciprocal_iff`, and `attribution` in [the proof](Coevolution.lean).
The rival law is an exploratory control. The trace alone cannot tell
us which law generated it.

## When can the exchange continue?

A public mode determines which of two offers work. Choose an offer in
the observed mode. If both accept, a working offer applies the lesson
rule and a broken offer stalls both. A binary disturbance after the
choice determines the successor mode. A single policy maps the current
mode to an offer. The disturbance can vary arbitrarily at every step.

A mode belongs to S if every offer, disturbance, pair of stocks and
vote profile with at least one refusal returns the exact pair of stocks
on exit. This strong requirement covers off-policy offers and simultaneous
refusal. In `simultaneous`, a shared backup passes either lone refusal
but destroys B's gains when both decline. Keeping a stock means keeping
all its modeled uses after exit. We assume no later revocation.

Start with K₀ = S. To form Kᵣ₊₁ keep each safe mode with some working
offer whose **two** successors both belong to Kᵣ. The offer must be
chosen before learning which successor occurs.

**Exact test.** Given a complete list of N public modes and equal initial
level n, membership in $K_N$
is equivalent to the existence of one policy with both properties below.

1. After *every* finite disturbance sequence of length t on accepted
   exchanges, each stock equals n+t.
2. Every such prefix, including the start, admits safe exit.

This is a full transition-table test. Watching N successful exchanges
does not certify it. Neither party is required to continue. In particular,
a right to refuse is incompatible with guaranteeing compulsory growth.

### Why the bound is sharp

A loss at elimination round r+1 requires a successor lost at round r.
Those losses are distinct because the sets shrink. With N modes a
further loss after N rounds is impossible. Pick a surviving offer at
each remaining mode. Every successor stays in the set, giving one
policy for all histories. Conversely, such a policy passes every finite
test. A broken offer would show up as a missed gain on an extended
prefix. The proof is the finite safety-game elimination argument applied
to this lesson and refusal model.

A countdown with N+1 modes permits N exchanges, then stalls forever.
This works for every N. Hidden memory or resource depletion can invalidate
a claimed mode bound. The two-mode theorem and controls were registered.
The arbitrary finite bound, tight family and explanation of the terminal
ablation extend that analysis.

| Lean declarations | What they check |
| --- | --- |
| `loss_bound`, `stable`, `extractPolicy` | Elimination bound and stationary policy extraction |
| `growth`, `realized`, `exact_test` | Equivalence to retained stocks and exits for every prefix |
| `possible`, `one_round_trap`, `sharp` | Constructive school, short test failure, arbitrary countdown |
| `terminal_recovered` | At depth N, checking exits before each exchange already suffices |

## Exhaustive two-mode audit

[The audit](audit.py) encodes the truth of the exit condition as one bit
per mode, productivity as one bit per mode and offer, and next mode as one
bit per mode, offer and disturbance. It enumerates 4 × 16 × 256 tables
and both starts. Different encodings can agree on all reachable behavior.
Counts describe this grid only.

| Test | Starts |
| --- | ---: |
| Safe exit now | 16,384 |
| One productive round and safe exit | 8,064 |
| Two robust rounds and safe exit | 7,008 |
| Indefinite by direct search of all four policies | 7,008 |
| False admissions from stopping at one round | 1,056 |
| False admissions from seeing the disturbance before choosing | 320 |
| Extra admissions from omitting terminal exit at depth two | 0 |

Forward search explores reachable modes under each policy directly from
integer codes. It agreed start by start with backward elimination.
The terminal null follows because the weaker test stabilizes by N too,
and one extra weak round implies the full terminal check. At smaller
depths the omission can matter. A separate set-based replay checks all
64 starting pairs from 0 through 7. Eight grow together and 56 show
one-sided catch-up. All 128 directional comparisons agree with the rule.

## Limits and replay

Sovereignty here means retained skill use and a unilateral veto. Consent
quality, resource competition outside the specified exits, identity,
welfare, bargaining power and third-party harms remain outside this
model. The skill ordering, causal teaching rule and mode coverage are
assumptions. No claims about moral standing, deployment or autonomous
improvement follow.

Run from the repository root with Lean 4.19.0 (Init), Python 3.12
and the repository test requirements.

```sh
bash research/recursive_coevolution/check.sh
```

This checks the Lean file and axiom reports, regenerates [the counts](report.json)
byte for byte and runs [the regressions](../../tests/test_recursive_coevolution.py).
Lean proves the abstract claims. Python supplies the enumeration counts.
Both checks have the same author. See [H-9681](../../hypotheses/H-9681.yaml),
[PRE-9681](../../prereg/PRE-9681.yaml) and [RES-9681](../../results/RES-9681.yaml).
