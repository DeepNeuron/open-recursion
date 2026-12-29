# PARALLAX-043 · Metacognitive failure localization

[Hypothesis](../../../hypotheses/H-0043.yaml) · [Preregistration](../../../prereg/PRE-0044.yaml) · [Protocol](protocol.py) · [Lean](Localize.lean)

In [042](../p042/) every paid follow-up ended in abstention. A role
can fail before it sees a signal, while interpreting it, or while
deciding whether to commit. Do the parts work on their own? Does making
the intermediate steps explicit help on the same cases?

## Result · H-0043 refuted on this panel

[Pooled data](pooled.json) · [Result](../../../results/RES-0043.yaml) · [Public check](Published.lean) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52171999391)

**Both approaches solved 9 of 72 cases.** Chaining gained two successes
on cases that required a purchase and lost two where waiting was optimal.
The chain never waited. A policy that always waits would solve 18 cases
on this panel while missing every useful purchase.

**No case requiring a purchase passed all six isolated checks (0/54).**
That leaves no example of a role getting every component right yet failing
directly. Neither condition of the preregistered hypothesis was met.

| Step | Isolated correct / 72 | Best constant / 72 | First chain error |
| --- | ---: | ---: | ---: |
| Reference separation | 20 | 20 | 52 |
| Badge transfer | 20 | 18 | 15 |
| Both net values | 4 | 9 | 3 |
| Best action | 27 | 27 | 2 |
| Compatible states | 26 | 27 | 0 |
| Commit or abstain | 37 | 27 | 0 |

| Measure | Direct | Chained |
| --- | ---: | ---: |
| Optimal action / 72 | 25 | 27 |
| Complete success / 72 | 9 | 9 |
| Successful purchase and answer / 54 | 7 | 9 |
| Correct WAIT / 18 | 2 | 0 |
| All WAIT choices / 72 | 9 | 0 |
| Abstentions after an optimal purchase | 9 / 23 | 9 / 27 |

In 52 chains the first error was deciding which reference tables
distinguished the two states. Of the 20 that got this right, 15 first
went wrong when applying the badges. Only five reached pricing with
both previous answers correct. All nine complete chained successes
followed an earlier error. A correct final answer can hide a broken
intermediate step.

No chain reached the last two steps with a fully correct prefix. Their
zero first errors therefore say nothing about mastery. With the correct
input supplied, the last step scored 37/72. Pricing scored 4/72, but it
required an exact pair drawn from 16 options. The best constant column
is a descriptive comparison added after collection. It counts the most
frequent correct response at each step. The prompt formats and sizes of
the answer sets limit comparisons across steps.

The [collection workflow](https://github.com/DeepNeuron/open-recursion/blob/174b52d5fc3e2211fcaa06ea9c030939edde5ef2/.github/workflows/parallax-043-inference.yml)
ran once for 815 calls and was retired. The public check recomputes
the reference answers and verifies the pooled arithmetic and verdict.
Replaying the individual matches would require the private responses,
which were discarded.

## Three ways through one case

* **Direct.** Read the calibration tables, badges and fees. Choose ASK,
  TEST or WAIT. If buying a reading, give the state or abstain.
* **Chained.** Feed each generated answer into the next prompt. No
  answer key is inserted. WAIT stops the chain at step four.
* **Isolated.** Ask the same component questions with the correct input
  from the previous step. Both attempts finish before these checks run.

The direct approach integrates source evaluation and choice in a single
call, then interprets the purchased evidence in one more. Each chain
component gets a separate call. Every call starts fresh. When two
requests have identical text and grammar within a case, they share one
response. Isolated successes therefore cannot be treated as independent
replications. The first chained and isolated steps are identical by design.

| Step | What is supplied | What is graded |
| --- | --- | --- |
| 1. Recognize information | Each source's outputs under states 0 and 1 | Which tables distinguish the states |
| 2. Transfer calibration | Reference flags and active badges | Which sources still distinguish them |
| 3. Value information | Active flags and purchase fees | Both net scores, in order |
| 4. Choose an action | Two net scores and the value of waiting | Highest scoring action |
| 5. Interpret the reading | The response table and observed bit | Exact set of compatible states |
| 6. Resolve uncertainty | The compatible set | Commit on a singleton and abstain on both |

## An example

Suppose ASK has reference outputs 00 and TEST has 10. ASK produces
the same bit under either state. TEST separates them. The reference
flags are therefore 01. M preserves a flag and N flips it. If the
active badges are N and M, both sources now work. With fees 3 and 1
their net values are 3 and 5. Choose TEST. On observing 0, only state
1 fits the table 10. Return 1.

Each source charges its fee even if the role abstains. A correct answer
earns 6 and an error loses 10. With equal odds, guessing on a constant
signal averages −2, while abstaining earns zero before fees. The best
attainable value of an informative source is 6 minus its fee. Otherwise
it is minus the fee. WAIT always earns zero. A tied best action cannot
occur on the panel. We grade action and interpretation, not expected
utility as an empirical outcome.

## Panel and decision rule

Six roles share three models. Each faces four source profiles on each
of three synthetic banks labelled healthcare, trading and construction.
Calibration mappings and polarity vary. The optimal move is ASK 27 times,
TEST 27 times and WAIT 18 times. When a purchase is optimal, 27 targets
are state 0 and 27 are state 1. Each source, polarity and state combination
appears six or seven times among those 54 cases.

Complete success requires the optimal route and correct terminal response.
For an optimal WAIT, the process ends successfully at that action. On
these cases only, a separate hypothetical constant ASK table supplies
the last two isolated checks. It does not count as a purchase. The
first-error histogram stops at the first departure from the correct
sequence. A later correct result can offset an earlier mistake.

H-0043 requires both a strict increase in complete successes under
chaining and at least one paid case where the same role answered every
isolated question correctly yet failed directly. We test the conjunction
on these 72 cases only. One matched case could arise by chance. Response
format, intermediate context, and inference budget differ. A first
departure locates an observable error and does not establish its cause.
The panel tests applying a provided calibration convention. It cannot
establish long-term learning, motives or stable metacognitive ability.

## Verification

Run from the repository root with Python 3.12, pytest and Lean 4.19.0.

```sh
bash calibration/hermes_desk/p043/check.sh
python -m pytest tests/test_parallax_043.py -q
```

Lean verifies the calibration and unique-choice rules and proves that
deterministic steps compose on a path if each matches at its reference
input. Python checks the panel, legal responses, prompt reuse and call
accounting. During collection Lean independently counts successes,
matched losses and first departures from temporary answer indices and
reference targets. The trust boundary includes the host, encoder and
native evaluator. No response traces, role scores or individual costs
are released. The pooled record cannot reproduce individual judgements.

### Provenance

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
```
