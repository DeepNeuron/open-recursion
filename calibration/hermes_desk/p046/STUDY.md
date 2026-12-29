# PARALLAX-046 · Protocol v1

**Design only.** The unit is a developer, the treatment is an assigned workflow,
and the outcome is performance after assistance is withdrawn. An excellent
submission can coexist with little retained understanding. We measure both.
The model is fixed. This study cannot establish that a model learned, that
the partners co-adapted over months, or that any person deserves authority.

## Question and decision

Does assignment to structured human–AI collaboration (C) produce a larger
baseline-to-day-seven gain in unaided causal prediction than **both**
independent implementation (A) and delegation with review (B)? The primary
score counts four intervention problems. The minimum effect of interest is
half a problem per person on the 0–4 scale, equivalent to 12 additional
net problems across 24 trios per contrast. This is a proposed engineering
threshold, with no claim of validated educational significance.

This is a fixed, exploratory randomized pilot with a predeclared decision
rule. It is sized for four balanced form orders with six replications each.
There is no prior variance estimate or power guarantee. Even with 24
nonzero differences, a small mean advantage need not pass the exact test.
A nonsignificant result cannot establish equivalence.

## Before any live work

This change covers public teaching examples, passive study design and
synthetic verification only. It supplies no live authorization. Before
recruitment, require a separate reviewed run proposal with a named
responsible human, host ethics determination and any approvals required by
the host, voluntary informed consent, accessibility and withdrawal plans,
privacy and compensation terms, and a human assessment of repository
risk class. If consequential or uncertain, stop pending the applicable
authorization and independent human risk review. The current project
authority file records no risk reviewer. Never assign consequential work
to the study assistant.

Freeze a dated addendum **before enrollment** with independent custodians
for the sealed assessment forms and keys, model and runtime digest, prompt
and tool configuration, assignment procedure implementation, test harness,
rater instructions, language version, data custody and recruitment cutoff.
Publish commitments to these artifacts with the registration. Keep the
forms, keys and randomization secret until the study closes. The public
design digest only covers the four files in design.sha256. If a design
choice changes, supersede the plan explicitly before taking observations.
No opportunistic selection among model snapshots or alternate panels.

## Assignment

* Recruit consenting adults who can read Python and pass the same two
  elementary syntax questions (list indexing and integer arithmetic).
  Exclude task authors, scorers, anyone who saw the sealed forms and anyone
  whose participation is required for employment or assessment. Avoid
  collecting employer names. Offer the same prorated compensation for
  time, independent of performance, and allow stopping without penalty.
* Form consecutive trios within two predeclared strata (under two years
  vs at least two years of Python use), in order of completed eligibility.
  Index complete trios 0–23 by completion time with ties broken by a
  preassigned anonymous sequence. Assign the same form order to all
  members of a trio before baseline. Lock a complete baseline before
  revealing any allocation. A trio missing baseline never enters the
  randomized sample. Report screened losses. For a replacement trio
  retain that unfilled form slot. Never replace anyone after allocation.
* An independent coordinator draws a uniform permutation of A, B and C
  separately in each locked trio (six equiprobable permutations). Conceal
  it from the scheduler and developers until baseline locks. Record the
  draw privately. No forced sequence of permutations across trios. Stop
  at 24 randomized trios (72 people, 24 per arm) or the earlier frozen
  recruitment deadline. If underfilled, report feasibility only. No
  interim outcome reads, early success, extensions or extra draws.
* Run individuals separately with the same fixed offline Python environment,
  plain editor, offline language reference, public build tests and identical
  clock. No external services, personal projects or third-party code.
  Give no rubric keys, score feedback or access to earlier work until the
  last test ends. Ask about outside rehearsal and assistance at each visit
  without collecting browsing histories, screen recordings or private chats.

## Build treatment · 45 minutes

All arms receive the [same contract](ASSESSMENT.md#build-task). Use three
15-minute periods and lock the submission at minute 45. The fixed endpoint
is the origin for follow-up windows even if a person stops coding early.
The assistant in B and C is the same frozen local text-only model with
the same task context, deterministic decoding, fresh state per participant,
no retrieval, tools, training or memory. Allow at most four calls, 1,024
generated tokens and 2,048 participant input tokens per call, no retries.
Count actual calls, input and output tokens and elapsed active minutes
separately. Do not adjust the primary contrast for these post-assignment
variables.

| Arm | First 15 minutes | Second 15 minutes | Last 15 minutes |
| --- | --- | --- | --- |
| A · independent | Read, plan and begin coding without AI | Implement and test independently | Review and revise independently |
| B · delegate and review | Ask the assistant for a complete solution and tests before editing | Inspect the draft, run tests and request revisions as desired | Accept, edit or replace it and submit a rationale |
| C · structured collaboration | Write a predicted failure and expected output before any call. Ask for a competing design and a counterexample | Compare predictions, run a discriminating test, then request or write code | Challenge an assumption, check it independently and explain the final choice |

The model may generate code in either assisted arm. B may scrutinize
the draft as much as desired. Record compliance using stage completion,
call counts, prediction-before-first-call and whether a distinguishing
test ran. No prompt content is needed. Keep crossovers and imperfect
compliance in the assigned arm. This estimates a workflow bundle including
time spent explaining and testing. It cannot isolate dialogue, active
practice, code authorship or AI access as the mechanism.

## Four unaided measurements

Use distinct forms at baseline before randomization, immediately after the
build, 24 hours later and seven days later. Start times in whole elapsed
minutes relative to the scheduled build end are negative before assignment,
0–10, 1,320–1,560 and 9,360–10,800 inclusive. Record elapsed minutes,
not calendar dates. Give each visit four eight-minute cases with the same
paper scratch space and basic calculator. No assistant, code execution,
external reference, build artifact or earlier answer. Separate the work
environment and confirm unaided conditions with the participant and
facilitator. Uncertain or assisted visits are missing for unaided scoring.

Score all four responses per dimension using the [manual](ASSESSMENT.md).
The form sequences are 1243, 2314, 3421 and 4132, repeated by trio
index modulo four. Each form appears six times per arm at every wave.
Each directed carryover pair appears six times in each arm. Everyone
encounters each family four times on fresh material. Practice effects
remain possible. Day seven estimates performance with two earlier tests,
not untouched long-term memory.

After locking the final unaided responses, offer everyone a separate
diagnostic pair of new tasks X and Y, eight minutes each. Within each
arm use an independent concealed random shuffle of six copies each of
X-assisted then Y-solo, X-solo then Y-assisted, Y-assisted then X-solo,
and Y-solo then X-assisted. Preassign before follow-up. Use the same
model, fresh context and a two-call cap on the assisted task. Score four
causal predictions per task. Show paired assisted minus solo by arm and
the first-period comparison separately. The gap could reflect the value
of the tool, fatigue or carryover. It does not identify dependence or
skill loss. Never feed these responses into the primary endpoint.

## Analysis locked before data

1. Freeze blinded adjudicated marks before decoding arms. The primary
   endpoint is the causal dimension alone. Let g be day-seven causal
   score minus baseline. Within each trio compute d = g(C) − g(K), for
   K in {A, B}. Report the two mean differences in problems per developer.
   Use assigned arms, equally weighted trios and no post-hoc exclusions.
2. For each fully observed comparison, condition on the third arm within
   each trio. Under the pairwise sharp null of no individual assignment
   effect and no interference, swapping C and K independently across
   trios gives 2^24 equiprobable signs. Count sign sums at least the
   observed sum, including ties and both signs of zero. Divide by 2^24.
   The reference code counts multiplicities by dynamic programming.
   This tests a sharp null, not a lower confidence bound on a mean effect.
3. Require **both** observed means ≥ 1/2 and **both** exact one-sided
   p-values ≤ 1/40 (Bonferroni family level 0.05). A win over one control
   cannot compensate for a loss against the other. Report both estimates
   and tails even when the conjunction fails. No omnibus competence score.
4. Every assignment retains four visit slots. Mark missing visits with
   None. An intentional blank response at an attended, completed visit
   earns zero for that item. A withdrawal, interruption, uncertain aid
   status, wrong form or out-of-window start makes that visit unavailable.
   Preserve the reason separately. An absent intermediate visit leaves
   the primary pair intact. For missing day seven use the full interval
   [−baseline, 4 − baseline] for gain, subtract opposite endpoints and
   divide summed bounds by 24. Show randomized and paired counts and
   missingness by arm and wave. These are identification bounds. Withhold
   the affected p-value and mark the joint decision incomplete, even for
   favorable bounds. If a participant requires baseline erasure, honor it,
   stop primary inference and report only permitted feasibility totals.
5. For each dimension separately show available means and paired changes
   immediate minus baseline, 24h minus baseline, day seven minus baseline,
   24h minus immediate and day seven minus immediate, with paired counts.
   A positive day-seven gain can coexist with decay since immediate testing.
   Report average changes by arm, B versus A and C versus each control,
   using only jointly available trios for each contrast. No division by
   immediate scores. Treat these, individual family breakdowns, calibration,
   artifact performance, resource use and the optional diagnostic as
   descriptive. Report any failed, null, adverse and ambiguous results.

## Privacy and stopping

Use random study codes. Separate scheduling contacts and the crosswalk
from local encrypted responses. Restrict access to assigned staff. Delete
contact links after the stated withdrawal window, at most 30 days after
the final visit, and destroy individual records within 90 days of that
visit or earlier on withdrawal. Explain the limits of withdrawal after
irreversible pooling before consent. No transcripts, individual rankings,
standing updates, operational permissions or employment decisions.
Release reviewed aggregate summaries only. Suppress groups below ten
people and complementary cells that permit reconstruction. Never commit
participant-level material to this repository.

Pause on distress, exposure of private material, leaked forms, assignment
failure or model drift. Document the incident with the responsible human.
A compromised allocation, leaked key, unapproved model change or broken
blind before score lock ends confirmatory interpretation. Do not restart
until a new plan has been reviewed. No data-dependent repairs or retries.
