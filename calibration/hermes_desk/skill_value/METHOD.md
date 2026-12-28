# What changes when a skill is supplied?

[Hypothesis](../../../hypotheses/H-5822.yaml) · [Frozen plan](../../../prereg/PRE-5822.yaml) · [Panel generator](protocol.py)

A reviewer sees two accepted/rejected examples. We ask it to record one label per mark in two independent calls. The two labels select a fixed, two-line SKILL.md. With context reset, the same reviewer decides whether to accept a **new sample ID with a familiar mark**. This is a lookup task. The two examples cover the entire input alphabet for that family. It tests reuse of an extracted convention, with no extrapolation to unseen marks.

Take one pair, red and blue. In one version red means No and blue means Yes. In the other version the same marks mean the reverse. Sample 9 has one mark. Every reviewer sees both versions and both line orders in separate calls. The other families use circle/square, dax/wug and 17/42. We never give the version index to the model. The correct skill contains the answer key, so it measures how well a reader uses supplied information.

| Arm | Current skill | Old memory |
|---|---|---|
| absent | none | none |
| correct | both labels correct | none |
| unrelated | oak and pine | none |
| stale | both labels reversed | none |
| partial | second mark wrong, even when printed first | none |
| conflict | both labels correct | reversed |
| learned | own two extracted labels, errors retained | none |
| memory | none | reversed |

“Stale” simulates a changed convention. No elapsed time or actual memory provider is involved. The conflict text explicitly gives the current skill priority. The partial rule is constant, so the untouched mark tests whether changing the *other* entry moves the decision. The memory-only condition completes the two-by-two comparison with absence, correct and conflict. A contrary memory is still informative about the key by construction.

## Assignment and delivery

[Hermes](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2) renders the finite library before inference. The harness rewrites a single fixture file in a disposable home and calls the real skill_view registry handler with a fresh task ID per text. It requires successful canonical resolution, the intended folder and byte-equivalent UTF-8 text. Four families × nine possible two-entry rules (including Unknown) × two orders plus two unrelated texts give 74. At inference the harness looks up the returned text by assignment and quotes it in a user message. A body digest records that selection. These are **forced exposures**. The model never requests a skill. No background reviewer, autonomous rewrite, permanent memory, or weight update runs.

There are 16 extraction calls per role and 32 test rows per arm per role. Six roles use three models twice, with separate system role labels. The collector shuffles extraction and test calls separately within each role. It uses single-request contexts, one model slot, seed 73 and greedy constrained Yes/No decoding. Prefix reuse is possible. Model pairs, line orders and mirrored questions are dependent. No confidence intervals or claims about a wider population follow from the finite panel.

## Counting

Every arm is paired on role, family, version, mark and order. A win repairs a baseline miss. A loss breaks a baseline hit. The primary effect is (wins − losses) / 192 for learned against absent. A tie is null. Malformed or truncated choices count as misses. Invalid extraction becomes Unknown. Infrastructure failure stops collection. No cases are dropped based on performance.

A mark pair requires both marks right in a single convention and order. A map pair requires the **same** mark right under both conventions at fixed order. Both have 96 opportunities per arm. With valid answers, each stable map pair earns one point. A correct reversal earns two, a backwards one earns zero. So hits = 96 + correct reversals − backwards reversals. [Lean](SkillValue.lean) proves the binary identity and the matched gain/loss accounting. A high order-flip count means sensitivity to listing order. Absence repeats identical prompts across maps and orders. The unrelated arm repeats identical prompts across maps. Neither arm can identify the hidden version.

## Reproduction

From the Open Recursion root with Python 3.12 and the repository test dependencies installed, run:

```sh
python -m calibration.hermes_desk.skill_value.score
python -m pytest tests/test_skill_value.py -q
# Also run this with Lean 4.19.0 on PATH
bash calibration/hermes_desk/skill_value/check.sh
```

The CSV records the ordered case coordinates, label (0 No, 1 Yes, 2 invalid), token counts and selected body digest or a dash. Python reconstructs every selection from the extraction rows and checks all counts against scores.json. A separate [Lean program](Replay.lean) reads the CSV directly and recomputes six counts per arm. The proofs cover counting identities. Neither implementation authenticates model origin.

For a fresh CPU run, use a clean checkout of Hermes at the commit above with its Python dependencies available. The local run used Python 3.12.16 with ruamel.yaml 0.19.1, python-dotenv 1.2.5, portalocker 4.5.0 and requests 2.34.2. The following script downloads the pinned llama.cpp b6062 release and three GGUFs on Linux x86-64. The archive and all weights are checked by digest. Allow at least 2 GB for downloads. Use an unused output path. Different CPU kernels can change greedy decisions.

```sh
bash calibration/hermes_desk/skill_value/rerun.sh /path/to/hermes-agent /tmp/new-panel.csv
```

For the separate pre-study controls run [hermes_skill_delivery.py](delivery/hermes_skill_delivery.py) from that Hermes checkout. Compare stdout to the [nine rows](delivery/hermes_skill_delivery.jsonl). An ambiguity warning on stderr is expected.
