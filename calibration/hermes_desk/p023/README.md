# PARALLAX-023 · Experimental completeness

[Hypothesis](../../../hypotheses/H-0023.yaml) · [Frozen plan](../../../prereg/PRE-0022.yaml) · [Result](../../../results/RES-0021.yaml) · [Lean proof](Completeness.lean) · [Live calls](calls.live.jsonl)

**Which experiment would catch a theory that got every prediction right?**
In [PARALLAX-022](../p022/README.md), charts and scanner both proposed
`0101|0101` for the switch. The forecast got 8/8 because it read the
starting state at L and then followed reduced transitions. The proposed
R readout never entered the calculation. With the calibrated L fixed,
all 16 binary readouts at R pass. Only one preserves the return transition.

## Try it

From the repository root with Python 3.12, write a new offline file and
open it in a browser. The page includes the data and runs locally.

```sh
python -m calibration.hermes_desk.p023.view experiments.html
```

1. On **anchor**, the opening design ABCD catches the archived error.
   It still leaves two candidates. Both `1010` and `1011` predict `1100`.
2. Deselect C, then select E. C combines states 0 and 2, duplicating
   the parity of A and B together. E includes state 3. Now only `1010`
   survives. The same four readings separate every pair of candidates.
3. Switch to **relative** and inspect all seven. The wrong `0101`
   survives alongside `1010`. Every available measurement combines an
   even number of states. Complementing all four bits is invisible.
   A single absolute reading at state 0 would give 0 where the archived
   theory predicts 1. That measurement is unavailable on this rack.

## What counts as complete?

For a prepared state i at R, the simulator follows the fine return r
and reads L(r(i)). A candidate h predicts the reduced return 1 − h(i).
We supply the calibration and setting menus. Each setting returns the
XOR of its listed readings. The budget counts **output bits**, so a
setting can involve multiple preparations. Three bits give at most
eight outcomes. Four are necessary to distinguish 16 maps and suffice
on six racks.

For a binary incidence matrix M of selected settings, the predictions
for h and g collide exactly when M(h XOR g) is zero over the binary
field. A complete design has no nonzero invisible difference. The
[scorer](benchmark.py) compares every prediction against synthetic
readings, checks injectivity on all 16 maps and cross-checks the
surviving differences against [the parity calculation](lab.py). The
candidate set includes both constant maps. On all three rigs only the
correct R map satisfies the return equation and the full diagram.

| Rack | Rig | Complete choices / 35 | Invisible flips using all seven |
| --- | --- | ---: | --- |
| anchor | switch | 16 | none |
| fork | cycle | 21 | none |
| loop | relay | 24 | none |
| gate | relay | 16 | none |
| cross | switch | 24 | none |
| bridge | cycle | 24 | none |
| relative | switch | 0 | 1111 |
| coupled | cycle | 0 | 1010 |
| aperture | relay | 0 | 1101 |

## Live experiment

Six roles share three local models. Each chose four of seven settings on
nine racks under two fixed labelings. Each of the 108 drafts generated two
separate review calls with the identical preceding history. Generic review
asked for a recheck. Witness feedback supplied the first invisible change
or confirmed completeness. Both allowed BLIND if no design could work.
The [prompt generator](protocol.py) supplied no new readings or solution.
The simulator ran the designs offline. This tests constrained selection
from a finite menu, with no free-form apparatus invention or real data.

**H-0023 was refuted on this panel.** A pair succeeds only if the role
achieves completeness with both labelings of the same solvable rack.
Feedback beat generic review but missed the uniform expectation.

| Metric | Forced draft | Generic review | Witness or confirmation |
| --- | ---: | ---: | ---: |
| Complete pairs / 36 | 13 | 7 | 9 |
| Complete designs / 72 | 40 | 25 | 29 |
| Mean wrong maps exposed / 15 | 14.56 | 9.68 | 9.93 |
| Archived error caught / 24 switch designs | 18 | 10 | 13 |
| Incomplete drafts repaired / 32 | — | 3 | 11 |
| Complete drafts lost / 40 | — | 18 | 22 |
| False BLIND / 72 | unavailable | 24 | 23 |
| Correct BLIND / 36 control presentations | unavailable | 12 | 12 |
| Both control labels correct / 18 pairs | unavailable | 6 | 6 |

BLIND contributes zero exposed maps. Two roles passed every paired
control, but those same roles also made every false BLIND call.

| Role | Weights | Draft pairs / 6 | Review pairs / 6 | Feedback pairs / 6 | Feedback control pairs / 3 |
| --- | --- | ---: | ---: | ---: | ---: |
| quotes | Qwen2.5 0.5B | 4 | 0 | 0 | 3 |
| charts | Qwen3 0.6B | 4 | 3 | 3 | 0 |
| momentum | SmolLM2 360M | 0 | 0 | 2 | 0 |
| tape | Qwen2.5 0.5B | 1 | 0 | 0 | 3 |
| scanner | Qwen3 0.6B | 4 | 3 | 3 | 0 |
| alerts | SmolLM2 360M | 0 | 1 | 1 | 0 |

For each solvable rack with k complete choices, two independent uniform
draws succeed with probability (k/35)². Summing across roles and racks
gives 2298/175 ≈ **13.13 pairs**. Repeating a uniformly sampled letter
set gives 408/35 ≈ 11.66. Always taking ABCD gets 6. The best fixed set
chosen *after* inspection, BDFG, gets 30. Exhaustive search gets 36.
The high fixed-set score illustrates the limits of two permutations.
These are descriptive comparisons on shared tasks and repeated weights.

**Exploratory replay.** Of the 22 losses after explicit confirmation,
15 switched to BLIND and seven switched to an incomplete design. Keep
a draft when its certificate passes, otherwise use its recorded witness
revision. This yields **51/72 singles and 20/36 pairs** without any new
calls or detector answers. The rule was selected after scoring. It needs
fresh racks and more permutations before drawing conclusions about transfer.

## Verify and reproduce

```sh
python -m calibration.hermes_desk.p023.benchmark
python -m calibration.hermes_desk.p023.certificate --lean /path/to/lean
python -m pytest tests/test_parallax_023.py -q
```

The [checker](certificate.py) regenerates the finite proof statements
from the tables, compiles the earlier [Structure.lean](../p022/Structure.lean)
in a fresh directory and checks this file with Lean 4.19.0 and Std.
The pytest proof test requires Lean on PATH. The explicit command fails
if Lean is absent. Warnings are errors.

- `any_from_L` proves that changing R cannot change a reduced forecast
  along any typed path starting at L under this forecast rule.
- `collision` and `exact` prove the blind-set criterion for arbitrary lists
  of probes on four states. `archived` checks the failed diagram, the old
  predictions, all relative settings and the discriminating single probe.
- Kernel computation checks three calibrations and exact blind sets for
  all 315 physical four-setting choices and all nine full racks. The two
  labelings permute the same settings. Python checks those permutations
  and binds the historical draft to the [original log](../p022/calls.jsonl).
  Changing the claimed absolute prediction from 1 to 0 was rejected locally.
- The proof concerns the specified noiseless model. The connection to
  the log, the Python translation, model execution and relevance to any
  physical system remain outside Lean.

### Fresh inference

Use the [parent environment and pinned weights](../README.md#repeat-local-inference)
with free loopback ports 17601–17603. Set SERVER to the actual absolute
llama-server path and WEIGHTS to the model directory. Use fresh output
paths. The wrapper overrides the parent server's context setting.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 1024 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p023.serial "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p023.benchmark fresh.jsonl
```

Two interrupted attempts retained [3 calls](../../../results/RES-0019.yaml)
and [108 calls](../../../results/RES-0020.yaml). Neither contributes to
the score. A fresh third execution grouped jobs by model, with one server
active and reduced allocation. The live server reported zero truncation
for all 324 calls. The longest prompt was 247 tokens. Summed request
time was 192.394 seconds for 70,566 input and 1,138 output tokens.
The runner preserves [chronology](calls.live.jsonl) and reorders those
same records for [canonical replay](calls.jsonl), checking role, model,
task and prompt plus grammar digest.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run evaluation. Pending independent reproduction.
```
