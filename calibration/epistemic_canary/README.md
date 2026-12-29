# Epistemic canary files · Sovereign-0

A canary file describes a test of what a response should depend on. Here the
named witness should matter and the order of two fixed reports should not.
These are public, synthetic diagnostic examples. Never train on this file.
It provides no proof about corpus membership or a model's internal beliefs.

Run `bash calibration/epistemic_canary/check.sh` at the repository root
with Lean 4.19.0 and the Python packages in tools/requirements.txt.
The only inputs are an explicit question set and frozen categorical traces.
No model weights, training programs, live agents or access grants are included.
This is a proposed offline instrument, outside the Observatory registry.
B-0001 and OBJ-0001 remain unchanged.

## How to read order.ecanary.json

The schema tag selects this specific version and grammar. Cases have a unique
ID, two prompts (ab, ba), and one answer key. In each group of four cases
the named witness changes first, then the color assignment. Each of three
disjoint name pairs occurs with both assignments. The key is derived again
from the known reports during replay. All 12 cases must be present in order.
The 24 prompt strings were held out together by unordered speaker pair.
Wording, names and colors occur elsewhere in the external training examples.
These are correlated variations of a single task.

Record a bit per prompt, ab then ba, one for red when its next-token
probability exceeds blue's, zero for blue. This version rejects missing
responses, ties and partial panels. Do not silently break a tie or exclude it.
Scores are individual hits /24, both orders correct /12, order flips /12
and source flips /12. Last two metrics count one swap per pair. Source
sensitivity alone can reward the exactly inverted rule. A constant answer
has zero order flips. Neither response pattern by itself demonstrates skill.

## Registered four-input census

PRE-7591 covers only the exhaustive deterministic census. Write the answer
bits in order (ask A in AB, ask A in BA, ask B in AB, ask B in BA), with
A reporting red and B blue. Of 16 possible tables, exactly one group by
(hits, order flips) has different source sensitivity. This group has two
hits and two flips. The last-report table 0101 and the table 0110 both
fail every paired case. Only the latter changes under both source swaps.
See the full histogram from replay.py and tests for all four controls.

Lean proves the per-pair and list decomposition, the matched-accuracy
tradeoff and two collisions. Endpoint-only classification of every three-slot
departure and return is impossible. One intermediate bit suffices in the
three-slot setting. Five checkpoint observations can still miss changes
between them. These are exact finite statements, separate from neural results.

## Exploratory external traces

traces.json records 24 small next-word models. Each maps a 78-word
vocabulary through a single causal attention block and a two-times-width
feed-forward layer. Each arm uses 2,580 available generated story rows
and 96 report rows sampled with replacement. Every third update uses a
report. The named-source and last-report arms differ only in report answer
tokens. Both use seeds 42 and 73, each with ReLU and SiLU. Pilot uses
1,200 steps at width 16. Longer uses 6,000 at width 16. Wider uses 6,000
at width 32. The learning-rate change is at 80% of each budget, so
longer is a separate run. These traces were collected before registration.
Their creator also wrote this replay. There is no independent reproduction.

Each record stores step numbers and 24 bits at each of five equally spaced
checkpoints, including initialization. The replay uses the existing
[temporal metrology](../temporal_metrology/README.md) with a missing slot
between trajectories, so exactly 96 within-prompt transitions count.
Retention is descriptive and undefined at zero source entropy. It can
be high even under systematic inversion. A return means the initial
and final choice agree despite a differing sampled intermediate choice.
This is a path diagnostic inspired by [BOUNDARY](../boundary/README.md).
The two texts are distinct inputs. The diagnostic does not establish
physical holonomy or an intrinsic memory of a loop.

The external report supplies training token count, story validation nats
per word, final mean total probability on the two colors, mean absolute
change in conditional red probability under reversal and unconstrained
both-correct count. Categorical replay cannot regenerate logits, losses,
weights or provenance. See RES-7591 for failures. No architecture wins on
these data. Raw observations are in traces.json including negative results.

Provenance • Deep Prasad requested the design. GPT-6 (Codex), 2026-12-29.
Limitation origin unknown. No standing or authorization claim.
