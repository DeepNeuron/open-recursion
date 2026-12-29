# PARALLAX-028 · Invariant strategy discovery

[Hypothesis](../../../hypotheses/H-0028.yaml) · [Frozen plan](../../../prereg/PRE-0029.yaml) · [126 responses](calls.jsonl) · [Result](../../../results/RES-0028.yaml) · [Lean](Invariance.lean)

**Which changes should alter an experiment?** A new name on a button
should preserve the physical check. A different price or connection can
make another check uniquely optimal. This study tests both requirements
on the same rule, down to the last branch of its decision tree.

## Try the seven-credit difference

From the repository root, generate and open the offline replay.

```sh
python -m calibration.hermes_desk.p028.view PARALLAX-028.html
```

Start with the default **Ward tracker**, one wire changed, **Gateway**
fault and the shared **Charts** rule. The first check costs 5 credits.
Its negative answer leaves the badge reader, gateway and location cache.

| Labeling | Next physical check | Last check | Bill for this fault | Worst bill |
| --- | --- | --- | ---: | ---: |
| Original | Gateway, 2 | None | 7 | 14 |
| Swap F and G | Location cache, 7 | Gateway, 2 | 14 | 14 |

The two follow-up choices tie on the rule's first criterion. The second
criterion uses displayed letters. Switch the rule to **FC** to prefer
the cheaper tied check. Both paths now cost 7. Change the scenario
between Original, Price and Wire. The unique optimal opening changes
from C to D to E in the original lettering.

## Result

**H-0028 was refuted.** For one role to pass one instrument, the same
rule must meet both conditions on the original menu, a separate price
edit and a separate wiring edit.

1. Every permutation of the seven check letters and five station columns
   must preserve the entire physical tree after mapping names back.
2. Its maximum path cost must attain the exact adaptive minimum on
   each menu. The three menus have different unique optimal openings.

The primary denominator is six roles times six held-out instruments.
The switch columns require the correct first check on both the original
and the indicated edit under the original labeling. A switch alone need
not preserve the entire tree. Excess sums the credits above the exact
minimum over all 108 menus per condition.

| Condition | Full pass / 36 | Stable / 36 | Price switch / 36 | Wiring switch / 36 | Optimal / 108 | Excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 5 | 26 | 7 | 7 | 32 | 331 |
| Private | 2 | 24 | 14 | 14 | 53 | 153 |
| Shared | 0 | 24 | 12 | 12 | 48 | 168 |
| Scrambled | 0 | 24 | 12 | 12 | 48 | 168 |

| Revision arm | Passes by round | Healthcare / 12 | Trading / 12 | Construction / 12 |
| --- | --- | ---: | ---: | ---: |
| Private | 5 → 4 → 2 | 0 | 0 | 2 |
| Shared | 5 → 0 → 0 | 0 | 0 | 0 |
| Scrambled | 5 → 0 → 0 | 0 | 0 | 0 |

The opening passes came from quotes (2), charts (1) and momentum (2).
Quotes retained both private passes. Rotating the peer scores changed
all 36 paired prompts and none of their answers. The final shared roles
used only two strategies in all three folds.

- **CG** (quotes, momentum, tape and alerts) chose by price. Distinct
  fees made it label-stable. It missed every required paired switch.
- **FL** (charts and scanner) looked ahead, then broke ties by letter.
  It reached minimum worst cost on every menu. Each tree contained
  a tie where a relabeling changed the physical check.

**Exploratory follow-up.** [Enumerating](diagnostic.py) all 5,040 letter
orders for FL on each of 18 menus found two physical trees per menu.
Every order preserved the optimal worst bill. Moving the labels changed
the actual cost for two of the five faults on each menu, by as much
as seven credits. This audit does not change the primary result.

## What was discovered and retained?

The [grammar](lab.py) gives a model two distinct ordered keys. Minimize
the first, then the second, and finally break ties alphabetically.
The interpreter supplies the arithmetic and executes the policy without
further model calls.

| Key | Quantity minimized |
| --- | --- |
| C | Current price |
| B | Number of surviving candidates in the larger branch |
| G | Price per separated pair, scaled by 12 for exact integer comparison |
| N | Current price plus the higher of the cheapest next prices on the two branches |
| F | Current price plus the higher of the minimum fixed separating batch costs on the two branches |
| L | Displayed letter, which resolves all remaining ties immediately |

For F the interpreter enumerates fixed subsets for each child. It
purchases only the current check and ranks the survivors again after
the answer. This is a supplied lookahead operation. The agents select
keys. The minimax verifier separately optimizes adaptive trees.

| One policy per case | Full pass / 6 | Stable / 6 | Optimal / 18 | Excess |
| --- | ---: | ---: | ---: | ---: |
| Letter first (LC) | 0 | 0 | 0 | 150 |
| Cheapest first (CB) | 0 | 6 | 3 | 42 |
| Balanced, then cheapest (BC) | 1 | 6 | 8 | 20 |
| Team practice selector, every condition | 5 | 6 | 16 | 2 |
| Full grammar practice winner (FC) | 6 | 6 | 18 | 0 |
| FG | 6 | 6 | 18 | 0 |

Only FC and FG among the 30 possible rules passed every test. Both
break F ties using physical quantities. The full grammar selector chose
FC from practice results in each fold, with ties in grammar order.
The six-agent team retained charts' BC for healthcare, momentum's FG
for trading and quotes' FG for construction. All three were **opening**
proposals. Team selection ranks all proposals so far by practice passes,
then stability, correct switch count and lowest excess, with earlier
round and seat breaking ties. The 5/6 result measures retention of
useful initial proposals. The shared revisions earned 0/36.

## Matched changes and feedback

[PARALLAX-027](../p027/README.md) exposed one expensive alphabetical tie.
We reuse its nine five-station layouts. A check returns 1 precisely
when its route contains the single faulty station. Only informative
checks are available. The interpreter stops when one station remains.
These are fictional workflow puzzles with synthetic prices.

| Held-out industry | Practice instruments | Transfer instruments |
| --- | --- | --- |
| Healthcare | Ticker, survey | Ward tracker, imaging archive |
| Trading | Booking, survey | Market replay, settlement |
| Construction | Booking, ticker | Hoist telemetry, site access |

[Panel reconstruction](panel_check.py) repeats the seeded search using
bit masks, independently of any candidate rule. Each menu has distinct
prices. Change one price to an unused fee or toggle one station on one
route at the original prices. Keep the first triple with three distinct
unique minimax roots. The panel deliberately tests cases requiring
switches. It cannot estimate how often switches occur in the wild.

[The protocol](protocol.py) assigns a different first key to each
role at opening, rotating by fold. The role supplies the second key.
In the next two rounds it may choose any ordered pair. That change
in available options limits causal comparisons with opening. Private
roles see only their own previous results. Shared roles see all earlier
proposals and practice results. Scrambled roles see the peer results
rotated among the other five roles within their own arm. Own feedback
remains accurate. No same-round information or test feedback is exposed.
The six roles share three frozen models. No weights are updated.

## Why the all-label claim is checkable

Permuting station columns preserves group sizes, prices, separated
pairs, useful checks and separating subsets. Therefore it preserves
every numeric criterion. At a given decision, remove L and everything
after it. If the remaining numeric ranking has a unique winner, that
winner survives any letter order. Repeat on both children. Conversely,
take the first tied node in preorder. Every ancestor has a unique winner.
Swapping the first two tied letters changes the physical choice at this
node. [Replay](benchmark.py) executes that global swap for each failure.
This argument covers 7! × 5! = 604,800 presentations per menu without
running a model on each one.

An exactly symmetric menu with two identical informative checks is a
separate control. Swapping the two leaves the input unchanged. A
deterministic equivariant single choice would have to equal its own
opposite. Such a selector cannot exist. A set of equally good actions
could still be invariant.

## Reproduction and proof boundary

```sh
python -m calibration.hermes_desk.p028.panel_check
python -m calibration.hermes_desk.p028.benchmark
python -m calibration.hermes_desk.p028.diagnostic
python -m calibration.hermes_desk.p028.certificate --lean /path/to/lean --emit lean-028
python -m pytest tests/test_parallax_028.py -q
python tools/verify_artifacts.py results/RES-0028.yaml --artifact-root .
```

The [checker](certificate.py) generates small Lean modules from the
bound transcript and all 30 compiled policies on each transfer menu.
The optional new directory retains the exact proof sources. Lean 4.19.0
with Std checks the lower bound for all finite trees, an attaining
witness and the forced first action on each menu. It checks 540 compiled
trees against the supplied numeric rankings, including which checks are
useful, original-order winners, strictness at every node, diagnoses and
costs. The kernel checks both the four primary counts and all 30 grammar
counts. The general priority theorem and twin obstruction are in
[Invariance.lean](Invariance.lean), which reuses the PARALLAX-026 bound.

Python supplies the features, ranks, agent assignments and binding to
the recorded log. The semantic argument about station permutations
above and the post hoc spending audit sit outside Lean. [Tests](../../../tests/test_parallax_028.py)
exercise all 120 station permutations on one menu for every rule and
check reversal, tie witnesses and minimax openings across the panel.

One uninterrupted run completed 126 Hermes Agent 0.19.0 auxiliary calls
with 34,198 input tokens, 321 output tokens and 55.696 seconds of summed
request time. No restarts or truncation. Use the [parent setup and weights](../README.md#repeat-local-inference),
free loopback ports 18101–18103 and a new file for fresh inference.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p028.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p028.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
