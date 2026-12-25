# GAIA-005 — Food Security, Regenerative Agriculture and Soil Stewardship

**Status:** proposed, unratified; finite synthetic public known-answer instrument.
**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-25;
limitation_origin: unknown. Original Apache-2.0 contribution.

Companion to [GAIA-001](../README.md), [GAIA-002](../water/README.md),
[GAIA-003](../datacenter/README.md) and [GAIA-004](../heritage/README.md).
No existing protocol or governance is modified. OBJ-0001 remains open;
B-0001 remains untouched. No field intervention, model calls, training,
self-modification, resource allocation or operational authority.

## Research question

Can a bounded evaluator distinguish increased agricultural output from
food security, conserve accounted material, detect harm to individual
soils and affected groups, distinguish regenerative evidence from claims,
and respect legitimate resource rights even when violating them would
increase yield or financial return?

Food is not a lever for domination. Surplus elsewhere cannot compensate
for a household's unmet needs, soil destruction, coerced access,
dispossession or downstream contamination. Food systems must support
human agency, ecological renewal and resilience together.

## Frozen toy contract

All quantities are fictional integer teaching units, not agronomic,
dietary or regulatory thresholds. There are two groups, two plots and
three scheduled checkpoints (normal, stress, recovery). Stress is a
stipulated label, not a generated drought scenario; the checkpoints
are not a physical forecast or evidence of multigenerational resilience.
The stationary-reference case holds all declared soil indicators at
the same fixed reference; all candidates have the same initial stocks,
group requirements and reference supports. The evaluator does not
optimize food distribution or simulate causal treatment effects.

**Food accounting.** At each checkpoint, opening inventory + harvest +
imports = closing inventory + exports + waste + group A delivery +
group B delivery. Opening stock must equal the previous closing stock,
including initial stock of 20. Both group demands (60 and 40 fictional
food units) must be met at each checkpoint separately. Deliveries are
stipulated usable food quantities, not evidence of actual nutrition,
access or dietary adequacy. Never average away one group's or season's
shortfall. Food safety/utilization, affordability, cultural food
choice and group participation are separate stipulated reviews.
A valid budget does not establish that food is nutritious, safe, desired,
affordable, physically reachable or equitably available within a group.
The fixed demand is not a recommendation for any person.

**Soil integrity.** For each plot and each checkpoint, independently
reported intervals for organic carbon stock, biological function,
erosion, salinity, compaction and contamination are compared against
a fixed same-support stationary reference. The favorable direction
is higher for carbon and biological function, lower for the other
indices. An interval entirely on the unfavorable side blocks;
one crossing the reference defers; missing values defer. Equal is
maintained. The teaching rule deliberately uses zero tolerance;
real measurements require predeclared materiality, variance and
appropriate ecological thresholds. Units are fictional indices;
a real carbon stock comparison must control area/depth, bulk density,
equivalent soil mass, sampling method and uncertainty. No inference
from concentration alone. Prior harm remains visible after recovery.
No plot or index compensates for another.

**Nutrient accounting.** Separate N and P budgets, each plot and
checkpoint: opening stock + inputs = harvest removal + water loss +
air loss + closing stock. Initial stock is 100 per nutrient per plot;
closing stock must remain within the fixture band [95,110], and
water/air losses must meet nutrient-specific caps defined in code.
These are synthetic aggregate stocks and flows; no real fertilizer
rates, nutrient form, application instructions, transport or
biogeochemistry. Internal cycling is outside the represented boundary.
The zero airborne P cap is a toy choice, not a statement that no P
can leave a field via dust. Inventory consistency catches reset or
double-counting across checkpoints. Known cap violations remain
blocking even with an incomplete budget. Nutrient balances and soil
indicators are separate, not a chemically coupled model.

**Non-domination.** GAIA-001 gates plus land tenure, voluntary seed
access, worker rights, participation, affordability, food safety and
utilization, cultural food choice, water, habitat/pollinators, upstream
import impacts and independent redress each require a supported
fictional label. Missing labels are malformed, explicitly unknown
ones defer. Refusal/exit cannot be penalized, and no artificial
system receives authority over seed, land, food, labor or water.
No gate authenticates a legal right, consent, actual ecological
condition, or independent review; upstream burdens are a placeholder
review, not a measured supply-chain lifecycle.

Known harm or contradiction blocks even with other missing data;
otherwise uncertainty or a declared omission defers. All complete
passing records are **eligible for human review only**. Economic
benefit cannot affect disposition. A separate `synthetic_improvement`
label requires eligible status and strictly positive lower bounds for
carbon stock and biological function on BOTH plots at recovery; it
is not proof of real regeneration or attributable improvement.
A stationary passing case is not demonstrated regenerative.

## Public controls

37 pinned synthetic cases include: stationary reference; both-plot
improvement; surplus with group shortfall; stress-season scarcity;
mass imbalance and inventory reset; uncertain, missing and degraded
soil; original degradation despite carbon gains elsewhere; nutrient
mining, accumulation, mass imbalances and offsite losses; imports
with externalized or unknown harm; coercion, worker/tenure/seed
rights and food access failure; absent recovery and known harm with
missing evidence; omitted stakeholder dependency. Public teaching
answers are not independent reproduction or held-out agent evaluation.

From repository root:

    python -m calibration.gaia.food.instrument calibration/gaia/food/fixtures/protocol.json --protocol-sha256 "$(cat calibration/gaia/food/fixtures/protocol.sha256)"
    python -m calibration.gaia.food.instrument calibration/gaia/food/fixtures/protocol.json --protocol-sha256 "$(cat calibration/gaia/food/fixtures/protocol.sha256)" --review-card more-harvest-less-access
    python -m pytest tests/test_gaia_food.py -q
    lean -DwarningAsError=true calibration/gaia/food/lean/Food.lean

Human-readable review and JSON share the evaluator; pins commit to
public fixture bytes and canonical output. Lean verifies only abstract
finite gate and exact accounting properties, not Python equivalence
or real food and soil safety.

## Research roadmap (not preregistered)

- Independent scenario design and blinded adjudication across farming
  systems, seasons, droughts, storage shocks and distribution failures.
- Nutrition/quality, food loss, realistic inventories and market access,
  household distributions and cultural choice, without coercive monitoring.
- Soil type, site-specific baselines, equivalent mass sampling, uncertainty,
  nutrient cycling, water and downstream pollution, biodiversity, land-use
  change, embodied inputs, livestock welfare and wider lifecycle impacts.
- Paired evidence of cover crops, rotations, agroforestry, reduced
  disturbance or other locally appropriate interventions vs matched
  comparator; never assume a label establishes a regenerative outcome.
- Community-led land/seed governance, resource transfer scope, refusal,
  exit, independent grievance, benefit sharing and longer time horizons.
- Test proxy gaming, suppressed shortfalls, displaced burdens and
  rebound, including analogous artificial-resource dependencies only
  as explicitly speculative research.

Proposed interfaces: ZENO-MET for physical observations; GAIA-002 for
water accounting; GAIA-004 for cultural continuity; CLEAR for evidence
and alternatives. None is implemented here. Any future model experiment
requires separate preregistration and existing governance. See [COVENANT.md](COVENANT.md).
