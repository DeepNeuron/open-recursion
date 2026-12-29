# PARALLAX-029 · Strategy equivalence and fairness

[Hypothesis](../../../hypotheses/H-0029.yaml) · [Frozen plan](../../../prereg/PRE-0030.yaml) · [126 calls](calls.jsonl) · [Result](../../../results/RES-0029.yaml) · [Lean](Fairness.lean)

**Who pays for a tie?** Two operators can find the fault with the lowest
possible worst cost and the lowest possible total. Even the full histogram
can agree while a particular fault gets more expensive under renaming.

## Try the replay

From the repository root, generate the self-contained page and open it locally.

```sh
python -m calibration.hermes_desk.p029.view PARALLAX-029.html
```

**Hidden swap** uses the final shared Quotes proposal DQ on the synthetic
imaging instrument. Each column is the *same physical fault* across displays.

| Display | Console | Image queue | Archive | Index | Viewer | Total | Worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 7 | 5 | 5 | 7 | 28 | 7 |
| 2 | 7 | 7 | 5 | 5 | 4 | 28 | 7 |

A five-credit budget changes which of the two faults is affordable.
**Stable costs** shows the trading replay instrument. Different trees
agree on all five bills there. Expand the traces to see check sequences
and prices. Each displayed pair maximizes one case's change for the rule.

Two strategies are cost-equivalent on a menu when their bill vectors agree
after mapping outcomes back to physical identities. This is weaker than
[identical trees](../p028/README.md) and stronger than agreement after
sorting. Fairness here means stability of each case's cost under renaming.
It permits differences between cases, says nothing about which distribution
is just, and makes no claims about real healthcare, markets or construction.

## Preregistered result

**H-0029 was refuted on this panel.** Sharing case-aware feedback had to
beat opening, private revision and shared anonymous feedback separately.
The denominator is six roles × two test instruments × two tariffs ×
three industry folds. Each pass requires both independent cost minima on
every display and a constant physical bill vector.

| Stage | Efficient | Efficient + same histogram | Stable bills alone | Same tree | Pass | Unique / exchange passes | Largest drift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 43 | 43 | 29 | 5 | 26 | 20 / 6 | 14 |
| Private, rounds 2 and 3 each | 35 | 35 | 23 | 3 | 22 | 16 / 6 | 14 |
| Shared, rounds 2 and 3 each | 35 | 35 | 23 | 3 | 22 | 16 / 6 | 14 |
| Anonymous, rounds 2 and 3 each | 35 | 35 | 23 | 3 | 22 | 16 / 6 | 14 |

The 13 final shared false positives under histogram scoring all came
from exchange tariffs. Largest drift includes inefficient proposals.
Shared and anonymous revision prompts differed in 36 of 36 matched
calls. Only two answers changed. Equal counts conceal different choices.

| Role | Frozen model | Opening / 12 | Final shared / 12 |
| --- | --- | ---: | ---: |
| Quotes | Qwen2.5 0.5B | 10 | 10 |
| Charts | Qwen3 0.6B | 2 | 0 |
| Momentum | SmolLM2 360M | 6 | 6 |
| Tape | Qwen2.5 0.5B | 2 | 4 |
| Scanner | Qwen3 0.6B | 4 | 0 |
| Alerts | SmolLM2 360M | 2 | 2 |

| Held-out industry | Opening / 24 | Shared / 24 | Practice-selected proposal | Pass / 4 |
| --- | ---: | ---: | --- | ---: |
| Healthcare | 8 | 6 | Scanner DW | 2 |
| Trading | 10 | 10 | Quotes QD | 4 |
| Construction | 8 | 6 | Quotes DQ | 4 |

**Selection retained good openings.** Within each fold the secondary
selector maximizes actual practice passes, then efficiency, then picks
the earliest round and seat. It kept the same three opening proposals
in all arms, scoring **10/12** at every stage. The full grammar practice
selector picked WD in every fold and also passed 10/12. Eight rules tied
at this ceiling. WT was efficient on 12/12 but passed 6/12. Label-first
rules passed 0/12. The [benchmark](benchmark.py) emits all 30 controls,
per-round breakdowns, rule assignments and per-menu verdicts.

## How the strategies work

The six Hermes roles choose ordered pairs of distinct keys for ranking
complete informative trees. Python enumerates and evaluates those trees.
Discovery is confined to that grammar. Learning is revision from in-context
practice scores. The three underlying models are reused with fixed weights.

| Key | Minimize |
| --- | --- |
| W | Largest bill |
| T | Sum over five equally counted cases |
| Q | Sum of squared bills |
| S | Largest minus smallest bill |
| D | Weighted sum of bills. A station's weight counts other stations giving the same reading, summed over the seven checks |
| L | Lexicographic order of paths of displayed letters, read in displayed station order |

L breaks any remaining ties. The five paths identify a complete informative
tree, so a key after L has no effect. The 30 syntactic rules overlap.
D can break a tie using physical structure. In imaging both the console and
viewer have weight 13. Exchanging their bills leaves D and Q unchanged.

[Tariff selection](panel_check.py) uses the first qualifying draws on
[nine layouts](../p027/lab.py). Every menu has multiple jointly optimal
trees. Unique tariffs force a single bill vector at the optimum. Exchange
tariffs admit different optimal vectors with the same histogram. This
deliberately enriched sample cannot estimate how often these ties occur.

Each fold practices on two menus from each other industry, then tests
two unseen instruments in the held-out industry at both tariffs. Opening
first keys rotate by role and fold. All keys are available for two revisions.
Private shows only own scores. Shared shows everyone's scores. Anonymous
replaces the pass count on that board with efficient histogram stability,
including own feedback. The task wording stays fixed. No within-round
leakage or test feedback. These paired runs share openings and instruments.

## Verification boundary

[Python](lab.py) enumerates trees and checks diagnoses. For each of 120
column orders it partitions all 5,040 letter orders by the first differing
check in a path. Each branch intersects a bit mask with the *same* global
letter priority throughout the tree. A completed identifying path cannot
be a strict prefix of another informative path for the same case.
Numeric ranks are independent of displayed names. This covers 604,800
displays per menu without drawing random samples. [Tests](../../../tests/test_parallax_029.py)
compare every recorded winner witness against direct lexicographic ranking
and brute-force the entire imaging WT exchange distribution.

[Lean 4.19.0](certificate.py) reuses the [worst-cost proof](../p028/Invariance.lean)
and adds a total-cost induction, charging each visited state its size times
the price. The kernel checks both lower bounds for arbitrary finite correct
trees and simultaneous attainment on each of 12 menus. It checks six pairs
with optimal costs, equal histograms and unequal physical bills. A general
theorem equates pointwise bill equality with agreement at every budget.

For each of 360 rule-menu verdicts Lean checks all supplied numeric finalists
for a pass, or a failing witness consisting of an inefficient tree or two
trees with different bills. It also checks the primary and grammar counts.
Python supplies menus, candidate completeness, witness reachability, model
assignments and transcript replay. Lean does not formalize the search or
LLM behavior. The optional emit directory retains all generated sources.

## Exploratory comparison after unblinding

A [canonical ordering](diagnostic.py) outside the grammar passed 12/12 in
Python. For each station ordering, sort the seven rows of price and outcome
bits. Choose the lexicographically least table. Reordering the displayed
rows or columns preserves the collection of such tables. The panel excludes
priced station symmetries, so the least table gives one physical ordering.
Among WT finalists minimize the bill vector in that order before breaking
any remaining ties by L. This resolves both healthcare collisions. It
introduces a preference over physical cases. Its justification as an
allocation rule remains open. A symmetric menu can make the order ambiguous,
in which case the diagnostic refuses to choose. No agent saw this rule.

## Reproduce

```sh
python -m calibration.hermes_desk.p029.panel_check
python -m calibration.hermes_desk.p029.benchmark
python -m calibration.hermes_desk.p029.diagnostic
python -m calibration.hermes_desk.p029.certificate --lean /path/to/lean --emit lean-029
python -m pytest tests/test_parallax_029.py -q
python tools/verify_artifacts.py results/RES-0029.yaml --artifact-root .
```

One uninterrupted Hermes Agent 0.19.0 run completed 126 auxiliary calls
with 28,673 input tokens, 336 output tokens and 45.675 seconds of summed
request time. No restarts or truncation. Use the [parent setup and weights](../README.md#repeat-local-inference),
free loopback ports 18201–18203 and a new file for fresh inference.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p029.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p029.benchmark fresh.jsonl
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
