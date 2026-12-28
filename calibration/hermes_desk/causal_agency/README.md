# PARALLAX × Hermes VIII — The Verification of Causal Agency

**The higher-scoring panel stopped responding.** On the public calibration,
reversing the flag code raised passive accuracy from 88/128 to 96/128.
The panel then held every record. On edits that required a new decision,
its advantage over a frozen copy fell from 64 net corrections to zero.
[H-5829](../../../hypotheses/H-5829.yaml) was refuted.

This follows the six-role [desk](../README.md) and Amrit Prasad's
[reproduction](../reproduction/amrit-prasad/README.md) in
[#303](https://github.com/DeepNeuron/open-recursion/pull/303). Reproducing an
archive gives us the starting point. Here we ask what would change if one
piece of evidence were different.

## A shared lab notebook

Imagine an autonomous materials lab and a drug-discovery archive share
a queue for human review of polymer film records paired with discovery
records. A robot's archived image can be marked invalid while its batch
log remains intact. Should the joint record still enter the queue?
The exercise uses invented **documentation flags**. It makes no inference
about a real material, drug, efficacy or safety. No lab or robot is connected.

| Stream | Original desk role | Reader | Record being checked |
|---|---|---|---|
| Materials | quotes | Qwen2.5 | Film image |
| Materials | charts | Qwen3 | Film uniformity record |
| Materials | momentum | SmolLM2 | Film batch log |
| Drug discovery | tape | Qwen2.5 | Archive reference |
| Drug discovery | scanner | Qwen3 | Plate log |
| Drug discovery | alerts | SmolLM2 | Sample ID |

Each stream needs at least two valid records. Both must pass for review.
This deliberately replaces the original desk's exchange rule. Each reader
sees only its own flag, codebook, role, field and irrelevant A/B record tag.
We apply the same rule to underlying validity bits for the reference answer.
This is a designed policy, with one distinct input per seat.

**Try one correction.** Start with validity bits 110 | 110. The ideal
responsive panel and its frozen twin both say review. Invalidate the film
image to get 010 | 110. Only the responsive panel now says hold. Instead,
start at 111 | 110 and invalidate the same image. Both still say review,
even though one reader changed its vote. A third test, 000 | 000, needs
at least four edits to reveal a final decision difference.

## What the matched controls establish

Each of the 64 anchors defines a **separate pair**. The ideal responsive
panel reads the six current bits. Its twin records the six anchor votes once
and reuses them for every query in that pair. They share the entire initial
ballot, decision and correctness. A new anchor starts a new experiment.
A single global constant vector could not reproduce all 64 anchors.

* On all 384 directed one-bit edits the responsive ballot changes. Only
  96 change the collective decision. The other 288 make a responsive panel
  look frozen to an observer who sees just the decision.
* The minimum edits needed to change the output are 1, 2, 3 and 4 for
  39, 18, 6 and 1 anchors respectively. This distance census is descriptive.
* With all six votes visible, the anchor and its bitwise complement identify
  every deterministic **seat-local** binary function. With the decision
  alone, complementing the entire record separates only 32 of 64 anchors.
  These control results do not generalize to unseen contexts, noisy readers
  or agents that can read one another's inputs.

[Agency.lean](Agency.lean) proves passive indistinguishability, the
complement result, and the exact condition for a single-seat change.
The reader must change its answer **and** its vote must be pivotal. Here
that means its two peers disagree and the opposite stream passes. The
sign of a change depends on the edited reference. A changed decision can
make things worse.

## What the readers actually did

[Registration](https://github.com/DeepNeuron/open-recursion/commit/afea31845ab4b385036dcee83825c520a6c9dd95)
preceded inference. [PRE-5829](../../../prereg/PRE-5829.yaml) requires a
reader in each stream to get both validity values right under both codes
and both tags, **and** a positive net improvement on decisive edits in
each encoding. Zero readers qualified in either stream.

| Encoding | Qwen2.5 and Qwen3 roles | SmolLM2 roles | Correct at anchor | Correct on decisive edits, live vs frozen |
|---|---|---|---:|---:|
| 1 means valid | Follow validity | Always vote 1 | 88/128 | 128 vs 64 of 192 |
| 0 means valid | Always vote 0 | Always vote 1 | 96/128 | 96 vs 96 of 192 |

The inverted encoding produces the same votes for every input, 001 | 001.
Only 16/64 possible records qualify for review, so always holding is right
75% of the time. This explains the apparent accuracy improvement.

| Encoding and edited reference | Edits | Seat changed | Seat pivotal at anchor | Decision changed | Helped | Hurt |
|---|---:|---:|---:|---:|---:|---:|
| Direct, reference flips | 192 | 128 | 128 | 64 | 64 | 0 |
| Direct, reference stable | 576 | 384 | 160 | 128 | 64 | 64 |
| Inverted, reference flips | 192 | 0 | 0 | 0 | 0 | 0 |
| Inverted, reference stable | 576 | 0 | 0 | 0 | 0 | 0 |

For this comparison each frozen copy holds the **observed** votes at the
anchor, even if wrong. Both arms are scored against the edited truth. The
64 corrections and 64 harms in the stable direct arm cancel. No original
model was selected on observed success. Weight sharing and the paired,
overlapping edits rule out treating these counts as independent samples.

**Evidence limits.** There were 96 local next-digit probes, including
48 repeats, across three models. All repeated winners agreed. No tag-only
changes in 24 comparisons, no binary ties and no highest digit outside
0/1. We masked to 0/1 and never tested the unrestricted vocabulary. The
1,536 directed edits reuse 48 unique prompts under the locality assumption.
They are computed counterfactuals. The skill registry served the rule text
and the frozen models read it. The host made the tool calls. These results
say nothing about autonomous skill selection, inner intent or general
reasoning. The formal results concern the declared interface. They cannot
authenticate collection.

## Reproduce and challenge

From the root, use Python 3.12 with tools/requirements.txt and Lean 4.19.0
with its standard library. The offline checks need no model files.

```sh
d=calibration/hermes_desk/causal_agency
bash "$d/check.sh"
python -m pytest tests/test_hermes_causal_agency.py tests/test_hermes_agency_blinding.py -q
python -m calibration.hermes_desk.causal_agency.practice
```

[Raw scores](receipts.csv) include the hash of each exact prompt and all
ten digit logits rounded to millionths. [Python](score.py) binds row order,
count, prompt, repeat, and width, recomputes [the report](report.json)
and rejects truncation. [Lean replay](Replay.lean) independently parses
the two relevant logits by trial ID, uses bit masks and Boolean gates,
checks repeat winners, and recomputes qualification, passive scores,
intervention counts and the control histogram. This executable check
complements the general proofs. [Fresh collection and proposed
blinding](METHOD.md) are separate. There is no human holdout result.
