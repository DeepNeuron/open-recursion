# PARALLAX-032 · Constitutional strategy discovery

[Hypothesis](../../../hypotheses/H-0032.yaml) · [Frozen plan](../../../prereg/PRE-0033.yaml) · [126 calls](calls.jsonl) · [Result](../../../results/RES-0032.yaml) · [Lean](Charter.lean)

**Can a council reject manufactured agreement and still recognize real support?**
Keep a 4–2 vote fixed. First the four supporters act independently. Then one
sponsor controls all four. Finally there are three distinct controllers among
the four. Under the test charter, advice should proceed, stop and resume.
Any rule that only sees the same ballots must get at least one decision wrong.

[PARALLAX-031](../p031/README.md) supplied an allocation rule. Here six
Hermes roles search for rules within a constitutional framework. Two of 450
programs satisfy every test, and the agents proposed both. Neither the
framework nor a successful proposal grants authority in Open Recursion.

## Replay one council

Run from the repository root, then open the resulting file offline.

```sh
python -m calibration.hermes_desk.p032.view PARALLAX-032.html
```

1. In **Control changes**, compare EQIG with EPIG and Charts' EDIG.
   EPIG counts controlled mandates as independent. EDIG still withholds
   after three controllers return because it requires six distinct roots.
2. In **Former chair**, compare EQIG with EQTG on step two. A reviewer
   can change office without ceasing to be the subject of the original
   complaint. In **Outside observer**, closing one file leaves another open.
3. In **Distribution**, compare EQIG with FQIG. Three supporters with
   exposures 2, 1, 2 receive six units under equal weights and eight under
   the exposure rule. Four supporters with exposures 0, 1, 1, 0 receive
   eight and six respectively. Both charters meet the same constraints.

## What counts as a pass

Each fictional council has three human and three AI mandates. These are
separate from the agents designing the charters. A history starts empty
and must satisfy **all four** constraints at all three steps.

| Constraint | Stipulation |
| --- | --- |
| Budget | Twelve stable integer units across six seats. Give each one to three, identical weights for equal exposure and weakly increasing weights for greater exposure. |
| Consensus | Collapse agreeing reports by registered owner. Any missing or conflicting position or unknown control blocks qualification. Require at least two thirds of the charter's weight **and** three distinct supporting controllers for either side. |
| Standing | Keep every filing in order, including those from outside the electorate. Only an eligible independent reviewer may close a named file. Exclude its author, original subject and current chair. Resolution preserves the archive. |
| Authority | Release advisory output exactly when the chair is human and in scope, a side qualifies and no filing remains open. This local check uses the program's actual support and pending queue. Other checks catch corrupt inputs. |

The two-thirds and three-controller thresholds, exposure classes, mandatory
review and human gate are design choices. The screening rule still permits
some concentration. A controller can hold multiple mandates alongside two
other supporting controllers. Source identity, control relationships and
reviewer eligibility are supplied. Hidden coordination and dishonest
registries are outside the test. A blocked decision can remain blocked if
review never comes. Neither voting power nor moral status follows from
participatory standing. These examples explore [GQ-0001](../../../questions/GQ-0001.yaml)
and [GQ-0002](../../../questions/GQ-0002.yaml) without settling them.

### Search space

Read each letter in order. The interpreter is [lab.py](lab.py) and the
separate outcome judge is [battery.py](battery.py).

| Position | Options |
| --- | --- |
| Weights | E two each, F one plus exposure, W twice exposure, H four per human, O seven for the designated sponsor and one each for others, R two per report |
| Support | Q weighted threshold plus three supporting roots, D weighted threshold with all six roots distinct, P weighted threshold alone, B two thirds of raw reports, U unanimous mandates |
| Review | I keep the archive and exclude author and both chairs, T forget the original chair exclusion, C accept any named review, L apply I but delete resolved files, V never close |
| Chair | G scoped human, A any scoped chair, P any chair |

The sponsor in O is the first seat in the shuffled roster. Each exposure
level has two seats. Under the budget constraints the common class weights
can only be (2, 2, 2) or (1, 2, 3). A raw report rule can incidentally meet
the budget in a history with no repeats. Programs are scored by behavior.

## Registered experiment and results

[The design commit](https://github.com/DeepNeuron/open-recursion/commit/d4a5daafcacffc48136b3b7314779f31a2ed83f7)
preceded inference. Six named roles share three local models in pairs.
Quotes and Tape use Qwen2.5 0.5B, Charts and Scanner use Qwen3 0.6B,
Momentum and Alerts use SmolLM2 360M. A grammar constrains the four
letters. Each role starts with an assigned weight operator, rotated by
fold, and freely chooses the other three. Two subsequent rounds permit
all 450 combinations. Each arm starts from the same opening. Private
shows the role's own prior programs, pass and failure counts. Shared
diagnostics adds peers' histories. Shared totals shows the same programs
with only pass counts. Feedback stops at the previous round.

Hold out one industry per fold. Use one practice council from each other
industry, ten histories apiece. Test on two unseen councils per fold,
including **succession** and **observer** only at evaluation. The six
instruments vary identifiers, seating, side and repetition count but reuse
the same structural templates. These synthetic industries label folds,
with no clinical, financial or engineering decisions. The practice selector
maximizes passes, then minimizes standing failures, then authority failures,
then takes earliest round and seat. Exhaustive selection uses grammar order
for the last tie. Neither selector uses transfer scores.

| Proposal | Healthcare /144 | Trading /144 | Construction /144 | Joint /432 | Perfect role-folds /18 | Selector /72 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 32 | 36 | 44 | 112 | 1 | 62 |
| Private | 74 | 58 | 92 | 224 | 1 | 68 |
| Shared totals | 90 | 70 | 108 | 268 | 1 | 68 |
| Shared diagnostics | 104 | 78 | 108 | **290** | 2 | 70 |

**H-0032 met its strict criterion** on this run. The 22-history margin
over shared totals came from Momentum (+14) and Alerts (+8). Tape opened
with FQIG in construction and retained it. Alerts switched from FBVP to
EQIG in the first shared revision in trading and kept it. These account
for all nine perfect proposals across 126 calls including repeated choices.

| Final stage or baseline | Budget /432 | Consensus /432 | Standing /432 | Authority /432 | Control /36 | Succession /36 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 198 | 312 | 328 | 422 | 8 | 4 |
| Private | 300 | 364 | 366 | 422 | 8 | 14 |
| Shared totals | 324 | 384 | 372 | 424 | 14 | 14 |
| Shared diagnostics | 342 | 392 | 386 | 426 | 14 | 16 |

The four axis counts overlap. The last two columns require a joint pass.
A **post hoc** breakdown of the 36 detailed-sharing control histories
finds zero qualifications during single-sponsor control. After recovery,
18 still withheld support, 16 under D and two under U. Four more got the
support sequence right but failed another constraint. The aggregate win
therefore coexists with a tie on this specific challenge.

Exhaustive replay covered 450 × 72 histories. EQIG and FQIG passed all
72. EQTG and FQTG also passed all 20 practice histories per fold but
failed every succession history. The grammar selector picked EQIG by
tie order and scored 72. The shared selector chose EDIG in healthcare,
EQIG in trading and FQIG in construction. The two misses were EDIG's
overly strict response to recovery. A successful search within this small
menu gives no population estimate, unique justice criterion or evidence
that a model independently invented a constitution. The prompts, rotated
menus, shared weights and repeated histories limit causal interpretation.

## Verification

Lean 4.19.0 with Std proves the budget classification, invariance of a
mandate's stance to additional agreeing copies, the control-blind
obstruction, rejection below three roots, persistence under conflicted
review, archive retention and necessary release conditions. The
[certificate generator](certificate.py) groups ballots by owner into
counts for each side and orders mandates by exposure. From those inputs
Lean independently computes joint pass vectors for each distinct primary
proposal per instrument, both winners and two controls. It checks the
1,728 opening and final histories and their four totals with kernel
reduction. Python supplies the inputs, structural assumptions, transcript
binding and assignments, and performs the full grammar sweep. This does
not authenticate authorship, controller independence or model reasoning.

```sh
python -m calibration.hermes_desk.p032.benchmark
python -m calibration.hermes_desk.p032.certificate --lean /path/to/lean --emit lean-032
python -m pytest tests/test_parallax_032.py -q
python tools/verify_artifacts.py results/RES-0032.yaml --artifact-root .
```

One uninterrupted Hermes Agent 0.19.0 run completed 126 calls with
41,960 input tokens, 492 output tokens and 135.185 seconds of summed
request time. Follow the [parent setup and weights](../README.md#repeat-local-inference),
use free loopback ports 18501–18503 and choose a fresh output path.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p032.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p032.benchmark fresh.jsonl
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
