# Collection and proposed blinded evaluation

## Public calibration

[The preregistration](../../../prereg/PRE-5829.yaml) covers the measured
reader trial. It does not claim a blind evaluation. The passive six-seat
desk replay in #303 motivated the question. The two-stream policy, receipt
task, fresh inference and matched controls are new.

Use a clean [Hermes checkout](https://github.com/NousResearch/hermes-agent/tree/281d3248d87732f7cea77866ff619af5b6e7fbb2)
at 281d3248d87732f7cea77866ff619af5b6e7fbb2. Use Python 3.12, the repository
requirements, python-dotenv, requests, portalocker and ruamel.yaml with
the checkout's registry dependencies. [dispatch.py](dispatch.py) reads
the two local skill bodies through real skill_view calls in a temporary
Hermes home. It verifies both returned paths and content. The local
collector uses only the final rule line. It sends no lab data.

For binaries, use the pinned release, headers, weights and checksums in
[the 057 setup](../../../research/parallax/wild/rerun.sh) through its C++
build step. Stop before its collection command. Set GGML_DIR to the
directory containing libllama.so. The following example assumes the
downloaded headers are in HEADERS and the three GGUFs in WEIGHTS. Set
HERMES to the clean checkout. Use absolute paths.

```bash
set -euo pipefail
work=$(mktemp -d)
export GGML_DIR
g++ -std=c++17 -Wall -O2 -I"$HEADERS" research/parallax/wild/digits.cpp \
  -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/digits"
python -m calibration.hermes_desk.causal_agency.collect \
  "$work/digits" "$WEIGHTS" "$HERMES" "$work/new.csv"
bash calibration/hermes_desk/causal_agency/check.sh "$work/new.csv"
python -m calibration.hermes_desk.causal_agency.score "$work/new.csv"
```

The collection command creates a new file exclusively. Replaying a new
CSV checks agreement between implementations on that file. Compare
its report and logits with the committed files separately. Hardware
changes may perturb logits. The setup used x86-64 Linux, four CPU threads,
llama.cpp b6062 and [the same three weight hashes](../collect.py) as the
desk. The probe starts every request with cleared memory. Newlines in the
prompt pass over the line protocol as tildes. Raw logits are scaled by a
million and rounded to integers. The higher of 0 and 1 wins, ties to 0.
The two tags repeat a condition under a changed record ID, then identical
repeat prompts act as stability checks. Codebook inversion changes the rule
and the printed flag together while keeping its meaning fixed.

The scorer uses first replicates. Each of 64 anchors per tag and encoding
has six directed neighbors. A helpful change corrects an error the frozen
copy would have made on the new record. A harmful one introduces an error.
Both directions are counted, including where a branch hides a changed vote.
A vote flip forced with peers fixed measures influence separately from a
real input edit. "Stable" describes reference decisions, never the inputs.
Full supervised skill registry calls plus constrained local decoding differ
from an end-to-end agent deployment.

## Blind design for discussion, before a new draw

[Practice](practice.py) exhausts both side assignments publicly. Anyone
can see the control labels. **There is no challenge key in this PR.**
The questions below are for co-design. They are separate from H-5829.

1. **Custody.** A non-scoring custodian would draw fresh private assignments
   independently per pair after the reviewer freezes the observation contract,
   budget, inference rule and scoring program. Bind that version and a salted
   commitment to the full manifest before any answers. Keep assignments,
   salt, arm-specific metadata and prompt traces away from the evaluator.
   Record affiliations and prior access. Masking alone does not change them.
2. **Matched observation.** For each new anchor capture the same votes and
   joint action on both sides. Give the custodian both arms under identical
   queries. Return only L/R votes and decisions, or decisions alone. Remove
   timing, file order cues, lengths and internal names. Permuting the private
   labels must permute only the public responses. Run a passive-only control
   to detect side cues and repeated identical queries to measure instability.
3. **Budget.** Compare one changed receipt with a six-receipt complement
   and a targeted edit that crosses the gate. Report both requests and
   fields touched. A complement costs six fields. For deterministic seat-local
   functions it reveals both possible responses at every seat together with
   the anchor. A contextual reader can agree on those two inputs and differ
   elsewhere. Include a decoy of that kind before generalizing.
4. **Scoring.** Separate ideal positive controls, two-frozen nulls and
   measured panels that may be constant. Let the reviewer answer L, R,
   abstain or invalid pair. A missing witness cannot identify a frozen model.
   Require a side assignment and a witnessed effect for each positive call.
   Report coverage, errors among calls, all-pair correct fraction, false
   calls on nulls, and cost by view. Deduplicate repeated queries. Keep
   malformed records and conflicting changes visible.
5. **Unseal.** Freeze predictions before revealing the manifest and salt.
   Recompute from both sides, publish disagreements and include nulls. A
   reviewer who knows the public controls can still be blind to fresh
   assignments. A participant who sees the key cannot score that draw blind.

Practice uses the exact-one-responsive promise. Its decision-only
single-edit count is 192 identified and 576 abstained across both side
orders. A control where both arms move violates this promise. A pair
where neither moves remains ambiguous. These are checks on a proposed
instrument, not a score for a person.
