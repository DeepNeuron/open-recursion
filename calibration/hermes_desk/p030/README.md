# PARALLAX-030 · Canonical strategy discovery

[Hypothesis](../../../hypotheses/H-0030.yaml) · [Preregistration](../../../prereg/PRE-0031.yaml) · [126 calls](calls.jsonl) · [Result](../../../results/RES-0030.yaml) · [Lean](Canonical.lean)

**Can a strategy recognize when symmetry actually prevents a fair choice?**
The [previous exploratory rule](../p029/diagnostic.py) required a unique
ordering of physical stations. This test includes menus where the order
is ambiguous but a stable, optimal bill still exists.

## Replay one instrument

Generate the standalone page from the repository root and open it locally.

```sh
python -m calibration.hermes_desk.p030.view PARALLAX-030.html
```

In the synthetic image archive, swapping the console and the image queue
leaves all priced checks unchanged on the two symmetric tariffs. For each
tariff, these are **all** bills that achieve both the minimum worst cost and
the minimum sum. Each column tracks a possible location of one hidden fault.

| Tariff | Console | Queue | Archive | Index | Viewer | Stable under the swap |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Fair tie | 5 | 9 | 2 | 2 | 9 | No |
| Fair tie | 9 | 5 | 2 | 2 | 9 | No |
| Fair tie | 9 | 9 | 2 | 2 | 5 | Yes |
| Impossible tie | 3 | 5 | 3 | 3 | 5 | No |
| Impossible tie | 5 | 3 | 3 | 3 | 5 | No |

Choose **Fair tie**, then **Swap A and B**. Both orders give the same
reading of the third bill. **Impossible tie** changes only prices. Both
remaining optimal bills move under the swap. Stopping is correct there.
The obstruction is specific to deterministic per-case costs at both
minima. It does not preclude a lottery over trees or a more expensive tree.

## What the six roles proposed

**H-0030 met its strict criterion on this panel.** A complete discovery
requires one role's program to pass all six menus of its held-out industry.
The 18 opportunities are six roles × three folds. In each stage there are
108 individual menu verdicts. A correct stop counts as a pass.

| Stage | Complete / 18 | Pass / 108 | Stable choices | Correct stops | False stops | Unstable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 1 | 40 | 20 | 20 | 29 | 39 |
| Private, round 2 | 0 | 34 | 12 | 22 | 42 | 32 |
| Private, final | 0 | 34 | 12 | 22 | 42 | 32 |
| Shared, round 2 | 2 | 46 | 22 | 24 | 38 | 24 |
| Shared, final | 2 | 44 | 18 | 26 | 44 | 20 |
| Pass totals, round 2 | 2 | 46 | 20 | 26 | 42 | 20 |
| Pass totals, final | 1 | 42 | 18 | 24 | 42 | 24 |

| Role | Model | Opening passes / 18 | Final shared / 18 | Healthcare program, opening → shared |
| --- | --- | ---: | ---: | --- |
| Quotes | Qwen2.5 0.5B | 10 | 6 | PFX → ABO |
| Charts | Qwen3 0.6B | 8 | 6 | RFM → ASM |
| Momentum | SmolLM2 360M | 5 | 10 | CBX → PFX |
| Tape | Qwen2.5 0.5B | 6 | 4 | DFO → CBO |
| Scanner | Qwen3 0.6B | 7 | 6 | ASM → ASM |
| Alerts | SmolLM2 360M | 4 | 12 | LFX → PFX |

**Quotes proposed PFX in the healthcare opening.** Momentum and Alerts
both selected it in rounds 2 and 3 with shared feedback. Both also chose
it in round 2 with only shared pass totals. Momentum switched to PBX in
that arm's last round. The primary advantage over pass totals is one
retained proposal. Both shared successes use the same frozen model and
saw the same winning example. There are no complete discoveries in the
trading or construction folds. This is consistent with copying. The panel
cannot establish independent invention, general learning or a causal
advantage of detailed feedback in other settings.

The final shared panel passed 20/36 healthcare, 8/36 trading and 16/36
construction menus. Its 44 passes consist of 9 rigid, 9 rescue and 26
blocked cases. There were **44 false stops**, up from 29 at opening.
The practice selector retained the same opening proposals throughout
(PFX, DFM, PBX respectively), for **13/18** menus. Selecting over the
whole grammar on practice data chose PFM in every fold, for **18/18**.
The [JSON replay](benchmark.py) reports every program, round and fold.

## The rule and the limit of its guarantee

The two perfect programs were **PFM** and **PFX**. Only PFX appeared in
the transcript. A role supplies three operations from this grammar.
The computer supplies all attainable jointly efficient bill vectors.

| Stage | Options |
| --- | --- |
| Choose station orders | P minimizes the sorted priced test matrix, R ignores prices, C minimizes the sequence of price sums for tripped checks, D uses trip counts, A keeps every order, L uses the display |
| Filter | S stops on an ambiguous order, F keeps vectors that read identically in every retained order, B bypasses the filter |
| Choose | M takes the lexicographic minimum, X the maximum, O accepts only a sole remaining vector. An empty set always stops |

The last comparison uses the first retained order in displayed coordinates.
On P, any two minimizing orders give exactly the same sorted table. Their
relative permutation preserves all priced probes. Conversely every such
symmetry sends a minimizing order to another minimizing order. F therefore
retains exactly the vectors fixed by every priced symmetry. Each surviving
vector reads identically in all tied orders. Distinct vectors have distinct
readings in any single order, so both M and X choose consistently.

The old unique-order control PSM scored 12/18, missing every rescue.
Display order LBM scored 0/18. **Even two perfect programs disagree.**
Comparing PFM and PFX after scoring, their physical bills differ on all
six rigid menus and the settlement rescue. On that rescue they choose
(6, 6, 4, 3, 3) and (6, 6, 3, 3, 4). Both preserve costs under every
renaming. Stability alone leaves the allocation between unlike cases open.

## Design and proof boundary

[Generation](panel.py) takes the first nine qualifying nonisomorphic
layouts in a fixed hash order. Only fictional station names and industry
assignments carry over. Every layout has seven singleton or pair checks
on five stations, with a candidate swap of stations 0 and 1. Prices from
1 to 4 create three menus with multiple jointly optimal vectors each.

- Rigid menus have no nontrivial priced symmetry.
- Rescue menus have exactly one nonidentity symmetry and both fixed and
  moving efficient bills.
- Blocked menus have the same symmetry and no fixed bill even at minimum
  total alone. This stronger selection criterion makes a short obstruction
  possible. Frequencies here are by design.

Each fold practices on one layout per other industry, then tests two unseen
layouts. Six opening keys rotate by fold. Two revision rounds allow all
54 programs. Private reports the role's own practice passes, false stops
and instability. Shared reports all roles' previous programs and counts.
Aggregate omits the two failure counts. No test feedback enters a prompt.
No weights change. The score of PFX on all 18 menus is a separate check
of a single program, distinct from the roles' fold-specific choices.

[Python](lab.py) cross-checks subset dynamic programming against enumeration
of every informative tree. A positive-cost uninformative check can be
pruned to reduce total, so it cannot create a missing total optimum. Check
order disappears under sorting or summation. Every tied station order can
be made first by displaying that order. The [tests](../../../tests/test_parallax_030.py)
also independently rebuild the programs on all 120 station permutations,
varying check order. The reduction accounts for all 120 × 5,040 displays.

[Lean 4.19.0](certificate.py) checks both efficiency lower bounds for all
finite correct trees and a realizing tree for every listed vector. It checks
the station swap on each menu, feasible witnesses, and **six impossibility
proofs**. A second induction tracks the costs paid by cases 0 and 1 on
every total-minimal tree. At a tight split both child totals are minimal.
The certified table contains every sum of their possible charge pairs
plus the current fee for each present case. No pair at the blocked root
has equal entries. This proof covers arbitrary finite trees including
repeated probes. Lean also checks the general fixed-output and coordinate
agreement lemmas, 972 verdicts on supplied program outputs, primary
arithmetic and which programs passed all menus.

Python supplies full symmetry enumeration, the grammar interpreter, the
reduction over displays, the proposal binding and the completeness of
the vector lists. The general symmetry argument above connects those
inputs to the Lean checks. No theorem about model behavior is claimed.
All domains are synthetic. Fairness means identical physical charges
under renaming, with no claim of distributive justice.

## Reproduce

```sh
python -m calibration.hermes_desk.p030.benchmark
python -m calibration.hermes_desk.p030.certificate --lean /path/to/lean --emit lean-030
python -m pytest tests/test_parallax_030.py -q
python tools/verify_artifacts.py results/RES-0030.yaml --artifact-root .
```

The optional emit directory retains generated Lean modules. One uninterrupted
Hermes Agent 0.19.0 collection used 126 local calls, 31,352 input tokens,
377 output tokens and 66.729 seconds of summed request time. Use the
[parent setup and weights](../README.md#repeat-local-inference), free ports
18301–18303 and a new output path for fresh inference.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p030.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p030.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
