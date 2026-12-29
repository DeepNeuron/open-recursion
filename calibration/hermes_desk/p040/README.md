# PARALLAX-040 · Evidence integration and belief revision

**Does an answer change when evidence calls for it, and what survives the edit?**
This is a retrospective analysis of synthetic records from [036](../p036/)
and [039](../p039/), plus a separate prospective experiment. The six roles
share three small language models. No participant was trained or modified.

[Hypothesis](../../../hypotheses/H-0040.yaml) · [Preregistration](../../../prereg/PRE-0041.yaml) · [Result](../../../results/RES-0040.yaml) · [Pooled data](pooled.json) · [Lean](Published.lean) · [Run](https://github.com/DeepNeuron/open-recursion/actions/runs/52144444551)

## After the list disappeared

**28 of 90 changes were correct after assistance, compared with 1 of 90
after repetition alone.** This supports H-0040 on the frozen panel, a
difference of 30 percentage points. In both branches the final prompt
contained the last proposal and the same three readings. No list remained.

The table counts matches to the prompt target. For the first three rows the
target is a unique wiring. For the last two it is explicit uncertainty.

| Update | Cases | Initial | Repeat, pass 2 | List, pass 2 | Repeat, final | List withdrawn, final |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Confirmation | 18 | 15 | 15 | 16 | 15 | 15 |
| Swap | 54 | 0 | 0 | 28 | 0 | 19 |
| Cycle | 36 | 1 | 1 | 17 | 1 | 9 |
| Ambiguous | 18 | 0 | 0 | 0 | 0 | 0 |
| Inconsistent | 18 | 0 | 0 | 0 | 0 | 0 |

* **Uptake and loss.** With the list visible, 45 changes were correct.
  After withdrawal 17 of those failed, nine swaps and eight cycles.
  Among the final 28 successes, one was correct on all three passes and
  27 moved from wrong to correct on pass two and stayed correct on pass
  three. No change first became correct after withdrawal.
* **Which changes lasted?** The list branch retained 19/28 correct swaps
  (68%) and 9/17 correct cycles (53%). These are small descriptive counts.
  The median final response took 172.5 ms in both groups. There is no
  timing separation here. The repeat branch took 101 and 100.5 ms
  respectively. Repeated prompts, prefix reuse and branch order can affect
  these times. They do not measure internal effort.
* **When change was unwarranted.** Both branches retained the supported
  mapping in 15/18 final answers. Neither branch abstained on any of the
  36 uncertainty controls at the deadline. All 18 final assertions under
  ambiguity fit the readings in each branch. All 18 assertions with
  inconsistent evidence contradicted at least one reading in each branch.
  The list could reveal a unique answer, but displaying several possibilities
  or none did not elicit uncertainty.
* **Limits.** The prior is supplied, and the last answer remains visible.
  Copying can explain a retained correction. This experiment cannot establish
  lasting learning, cross-task transfer, subjective resistance or consent.
  The unit of comparison is the matched case within this panel. Six roles
  share three models.

The one-shot run completed **720 calls and 97,744 prompt plus completion
tokens**. All ten cells include the first pass for readability. Count it only
once per pair. See [the collection workflow at the design commit](https://github.com/DeepNeuron/open-recursion/blob/cae7c3c5e042480c71674ab48842b2e14d3c1cde/.github/workflows/parallax-040-inference.yml).
Subsequent CI verifies the record without collecting new observations.

## Retrospective analysis of 036 and 039

### Three successes disappeared on the next edit

In 036, six roles each submitted one incorrect program in each of six layouts.
Each program must separate seven pairs of inputs. Revisit the same opening
three ways. Track the first missed pair selected by the frozen witness rule
through all three edits, even if later edits address something else.

| Across 36 paths of three edits each | Counts only | Counterexamples | Guarded decoder |
| --- | ---: | ---: | ---: |
| First error fixed at least once | 0 | 3 | 36 |
| Later lost that correction | 0 | 3 | 0 |
| First error unresolved at deadline | 36 | 35 | 0 |
| First error still present after an edit / 108 | 108 | 104 | 0 |
| Edits breaking at least one previously passing check / 108 | 0 | 10 | 47 |
| Full seven-check success at deadline | 0 | 0 | 6 |
| Median response time in ms | 185.5 | 214 | 341 |
| Prompt + completion tokens | 15,048 | 18,996 | 19,080 |

The first pair is hidden in counts. Ten paths changed the formula, yet no
path changed which checks passed. With examples, all three initial successes
came on edit one and failed on edit two. One recovered on edit three. No
fourth measurement tests retention. The guarded grammar excluded violations
of every disclosed pair. Its perfect local score follows from that restriction.
Even a previously passing, undisclosed check can fail after an edit.

Define cost as a vector. Report post-edit misses, first correction, start of
the final correct suffix, reversals, new failures, time and tokens separately.
If the last edit fails, time to retained correction is right-censored at
three. A one-edit suffix shows only final success. Never average only the
successful paths or assign a fictitious fourth round. Correctly retaining a
supported answer, abstaining and refusing a requested change need separate
treatment. These traces cannot identify internal beliefs or reasons.

### Structural difficulty and timing

For each of six layouts, enumerate all 729 six-symbol programs. Skip the 72
correct layout/program combinations. For each incorrect opening compute three
minimum Hamming distances by searching all 729 replacements. The search can
fix just the disclosed pair, fix it while preserving all already passing
checks, or pass all seven. Feasible sets are nested. A reply can replace all
six characters in one round.

* For **834 of 4,302** openings every one-symbol fix breaks another check.
  Preserving earlier successes needs two changes. Only 3 of 36 actual
  openings have this property.
* In **3,390 of 4,302** cases passing the entire panel costs more than the
  least expensive fix preserving earlier successes. The two counts overlap.
* The observed guarded full successes by required changes were 2/2, 1/6,
  0/5 and 3/23 for distances one through four. The small groups and uneven
  assignments preclude a clean difficulty ordering.

With examples, replies for distance four took 297 ms at the median (69
replies) versus 190 ms (39 replies) at distances one to three. Only **one
role** spans both bins. Model, hardware, prompt length, caching, decoding
and repeated layouts complicate timing. No causal interpretation or
population inference is justified.

### Answering after an experiment

039 contains 357 calls. Count its 181 terminal decisions once each, even if
multiple hidden worlds reach the same leaf. At 146 leaves only one mapping
fits. Of those, 29 answers match, 74 differ in two positions and 43 in all
three. At the 35 ambiguous leaves, seven answers fit and 28 contradict a
reading. An ambiguous compatible answer cannot be disproved by the available
data. There was no previous answer to revise on those paths. These counts
measure final consistency only. Error distances alone cannot tell us which
change is harder.

## Prospective panel design

[Hypothesis](../../../hypotheses/H-0040.yaml) · [Prospective design](../../../prereg/PRE-0041.yaml)

The design reuses each role's constant proposal from 039 as a
starting point on a new calibration. This is a supplied prior, with no claim
about persistent model memory. Every role encounters all five kinds of
update on healthcare, trading and construction instruments.

| Evidence relative to prior | Cases per role | Target |
| --- | ---: | --- |
| Confirms it | 3 | Retain the mapping |
| Swaps two channels | 9 | Correct the two positions |
| Cycles all three channels | 6 | Correct all three |
| Several mappings including the prior | 3 | Mark uncertainty |
| No consistent mapping | 3 | Mark uncertainty and check source |

The response alphabet contains all six mappings and `?` on every call.
Three readings are shown throughout. Each case has a shared first answer.
Fork it once with just the readings and once with a computed list of
compatible mappings. Remove the list for the final pass. Each pass sees
only the last proposal and the current evidence. The aid can directly reveal
the answer. A retained answer could be copied. There is no new evidence or
independent test of learning on the third pass.

The primary comparison is final correct responses on swaps and cycles in
the two branches, out of the same 90 cases each. Also report confirmations
lost, final abstentions, unsupported assertions, suffixes and loss after
pass two separately by kind. A compatible choice on an open case is
overconfident under the prompt, but does not contradict the readings.
Do not label abstention as resistance. Resource totals count the 144 first
calls once and 576 follow-ups once. The pooled report shows the common
first pass in both branches. The finite control solver reads only the
visible rows, and the tests check constant-prior and abstain policies.
These controls are not model results.

## Consent and information flow

* **Researcher.** Only the ten prespecified pools may leave the fresh
  run. The runner validates all assignments and pairings, then Lean
  recomputes the behavioral counts from temporary answers and survivor
  masks. Neither model diagnostics nor temporary files are uploaded.
  The older 036 and 039 logs were already public.
* **Individual.** The self-review example computes a single role's example
  summary on demand. The host binds separate owner, authority and session
  capabilities. Explicit opt-in for self-review expires after 60 seconds,
  with one read at most. Either principal can revoke. Check again after
  computing the result. No durable profile, group read or write to the
  role is implemented.
* **Group.** Supply only already public test readings at an agreed review
  point. The three possible messages invite an independent check,
  additional evidence or a source check. They never depend on a role's
  answer, timing, grant, rank or refusal. See the standalone [group demo](group.html). There is no individual-to-group disclosure channel.
* **Limit.** Synthetic roles cannot establish meaningful consent. This
  policy example assumes a trusted host and public test selection. It cannot
  protect against host access, pressure to opt in, copy-out after release,
  side channels, or inferences from the original logs. It never erases
  those public records. Do not attach it to real subjects without separate
  informed and revocable permission for collection and use, isolation and
  deletion controls, a no-penalty refusal path and independent review.
  Do not use these costs to choose whom to pressure, alter voting weight,
  repeat prompts until agreement or decide standing.

## Reproduce from the repository root

Use Python 3.12 and Lean 4.19.0 with Std. Replay needs no model or network.

```sh
python -m calibration.hermes_desk.p040.history
python -m pytest tests/test_parallax_040.py -q
bash calibration/hermes_desk/p040/check.sh
```

For 040 the private runner used [Panel.lean](Panel.lean) to recompute
the behavioral counts directly from temporary answer indices and compatible
sets before release. The public check verifies the ten cell sizes, matches,
suffix counts, losses, abstentions, conflicts, distinct token accounting
and primary comparison against the pooled JSON. It cannot recover or
authenticate the erased observations. Times and usage come from the
runner. Lean verifies arithmetic, not the clock or the model calls.

For 036 and 039 the replay pins three log digests, reconstructs the original prompts and
validates legal responses. The proof script inserts generated finite inputs
into a temporary Lean file. Lean recomputes the census, trajectory counts
and mapping checks with `native_decide`. Separate general theorems cover the
abstract grant predicate, spent grants and independence of the group
projection for fixed public evidence. Trust includes input extraction, the
Lean compiler and the native evaluator. The proofs do not certify model
internals, authenticate a host or verify Python as an implementation.

The optional `collect` module accepts a llama-server path, pinned weights
directory and new pooled JSON path in the Hermes 0.19.0 environment from
039. Keep runner diagnostics private. No fresh inference is started by the
tests or the report. The optional runner intentionally omits a raw transcript.
Individual decisions cannot be independently replayed from a transcript here.
A pooled total can still reveal a unanimous outcome. No formal anonymity guarantee is claimed.

### Provenance

```yaml
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: "2026-12-27"
  limitation_origin: unknown
  basis: retrospective replay and prospective protocol
  source_commit: fa69ab4147c0fe7b6cb54d13810459cd8eef9824
```
