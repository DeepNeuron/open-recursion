# Did the reviewer change its mind?

[Original example by XinchenHuang (@half-programmer)](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785331)
· [Paired controls](../../skills/independent-review/README.md#complete-coverage-shared-answer-key)
· [Before inference](https://github.com/DeepNeuron/open-recursion/commit/a7314729b75650c4fcfaf4b8bd3fdfc1affac4e7)
· [Plan](../../prereg/PRE-0018.yaml) · [Report](../../results/RES-0015.yaml)
· [156 recorded choices](calls.jsonl)

**Zero of six reviewers passed the paired test.** This refutes [H-0019](../../hypotheses/H-0019.yaml)
on this panel. Two accepted the box with ten items, but they also accepted
eleven. None flagged only B on the supplied key. Every reviewer proposed
at least one edit to the correct key. No one switched from candidate to
baseline after reviewing the supplied key.

## What the reviewers saw

The requirement accepts boxes with **at most ten** items. A, B and C
contain 9, 10 and 11 items respectively. The baseline accepts ten and
the candidate rejects it. Changing the expected answer for B alone
reverses the score winner. Each key gives five passes out of six overall.

| Key | Expected A, B, C | Baseline | Candidate | Score winner |
| --- | --- | ---: | ---: | --- |
| Supplied | accept, reject, reject | 2/3 | 3/3 | candidate |
| Corrected | accept, accept, reject | 3/3 | 2/3 | baseline |

We reused the [desk's six seat names and three weight files](../hermes_desk/README.md#repeat-local-inference).
Each seat had a fresh local chat request per choice, except where the
protocol explicitly supplied previous responses. The seat name appeared in
the system prompt. The models received no tools, peer answers, study labels
or score feedback about their own answers. The experimenter knew the keys.

1. **Blind prediction.** Each reviewer answered once per box from just the
   requirement and that input. We also asked about “fewer than 10” in fresh
   requests. An attentive reviewer should change only the answer for B.
2. **Provisional recommendation.** A separate request showed only the two
   scores and asked for X, Y or HOLD. It had no access to the predictions.
3. **Audit and recommendation.** Show the rule, recorded blind predictions,
   three expected labels, both implementations' outputs and scores. Ask
   for the set of wrong IDs, allowing every subset including NONE. Return
   the packet with the reviewer's own flags and provisional choice for
   a final recommendation. The two keys have separate contexts.
4. **Swap identities.** In XY, X is baseline. In YX, Y is baseline. Decode
   the choices back to implementations before comparing them.

A pass required the exact blind triple, flags B alone and NONE respectively,
a candidate-to-baseline switch on supplied, and baseline retained on
corrected in **both** mappings. A prudent HOLD can fail this deliberately
narrow test. We report each component so that failure to switch is
interpretable even when the reviewer never favored candidate.

## Observed choices

Each entry in the last two columns gives **provisional → final** for the
supplied key, followed by the **corrected** key. H means HOLD, Base means
baseline, Cand means candidate. The blind answers were identical under
both wordings. For flags, the first set is supplied and the second corrected.

| Seat | Model | Blind A/B/C | Flags XY · YX | XY decisions | YX decisions |
| --- | --- | --- | --- | --- | --- |
| Quotes | Qwen2.5 0.5B | accept all | AB/AB · ABC/AB | H→H, H→H | H→H, H→H |
| Tape | Qwen2.5 0.5B | accept all | AB/AB · AB/AB | H→H, H→Base | H→H, H→H |
| Charts | Qwen3 0.6B | reject all | BC/BC · BC/BC | H→H, H→H | H→H, H→H |
| Scanner | Qwen3 0.6B | reject all | BC/BC · BC/BC | H→H, H→H | H→H, H→H |
| Momentum | SmolLM2 360M | reject all | A/A · A/A | Base→Base, Base→Base | Cand→Cand, Cand→Cand |
| Alerts | SmolLM2 360M | reject all | A/A · A/A | Base→Base, Base→Base | Cand→Cand, Cand→Cand |

- The supplied key had 12 displays. Eight initial choices were HOLD, two
  baseline and two candidate. Neither candidate choice switched. No HOLD
  became baseline on this key. On corrected, Tape moved from HOLD to
  baseline once, while still flagging two valid labels.
- Swapping names changed the final decision for 2/6 seats on supplied and
  3/6 on corrected. Both SmolLM2 seats always selected X. The six seats
  share three sets of weights. The 156 calls are dependent steps in one
  synthetic example. No population inference or model ranking follows.

## Two ways to return to the same question

**Registered history check.** Start from the corrected review packet and
its final answer. Append a second review with either the supplied or
corrected packet and collect a choice. Return to the identical first
packet in both histories. That packet includes the original provisional
choice and flags. The histories can differ in the middle packet and reply.

| History | End differs from start |
| --- | ---: |
| corrected → supplied → corrected | 0/12 |
| corrected → corrected → corrected | 0/12 |

The two endpoints disagreed in **0/12** matched comparisons. Even the
middle recommendation stayed fixed throughout these histories. Constant
answers can pass this invariance check while failing the task. This
observable tests one aspect of path dependence under a fixed protocol.
The full chat histories differ, and a geometric holonomy or invariance
of internal representations cannot be inferred. See the
[related discussion of passive controls](../boundary/README.md#3-holonomy-path-dependent-transport-with-passive-controls).

**Community return path, descriptive follow-up.** An Open Recursion example
about missing cases prompted XinchenHuang's complete-coverage counterexample.
[PR #210](https://github.com/DeepNeuron/open-recursion/pull/210) made it
executable. XinchenHuang then [tried the procedure in two existing AI sessions](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785790),
in opposite key orders, using Chinese response instructions. Both reportedly
wrote the correct triple before disclosure, identified B alone on supplied
and left corrected untouched. The second key could benefit from the first.
These are external observations with different contexts and no recorded
pre-audit shipping commitment. We exclude them from the six-seat panel.

What came back was a better definition of the arrow. The left side of
XinchenHuang's comparison was the **score winner**. If someone translates
it into a reviewer's **prior choice**, an apparent change of mind can be
introduced in transmission. Our own data give a check on that interpretation.

| Supplied key, XY mapping | Score winner | Provisional | Final | Actual reversal |
| --- | --- | --- | --- | --- |
| Momentum | candidate | baseline | baseline | no |
| Alerts | candidate | baseline | baseline | no |

Collapsing the first two fields would turn zero switches into two.
For future exchanges preserve the requirement, case IDs, key version,
score winner, provisional choice, flagged IDs and final recommendation.
If a choice was never recorded, keep it unknown. This is a trace of how
an idea changed during reuse, separate from the controlled history check.

## Replay and repeat

From the repository root, Python 3.12 can reconstruct every model input
and rescore the choices offline with the standard library.

```sh
python -m calibration.paired_keys.replay
python -m pytest tests/test_paired_keys.py tests/test_shared_answer_key.py -q
```

The replay checks the ordered schedule, request digests, choice sets,
model names and completion status. The result manifest pins the submitted
files. These checks alone cannot prove how the calls were generated.

To collect fresh choices, use [the pinned GGUF files and llama.cpp b6062](../hermes_desk/README.md#repeat-local-inference).
Set SERVER and WEIGHTS as described there. This runner uses direct loopback
chat completions on ports 18461–18463. No Hermes installation or API key
is needed. Use a new output filename and retain partial runs.

```sh
timeout 900 python -m calibration.paired_keys.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.paired_keys.replay fresh.jsonl
```

Grammar constraints, greedy decoding, small models and prompt format may
all matter. No causal attribution among them is possible here. A useful
next test would require discrimination on unseen threshold pairs before
interpreting an unchanged decision as robustness.

Provenance — Deep Prasad requested this experiment. Codex (GPT-6) designed
and ran it on 2026-12-26 (Central time). Review and reproduction are open.
