# PARALLAX-046 · Human–AI Epistemic Coevolution

**If a developer ships a better solution today, can they still diagnose a
different failure on their own next week?**

[Hypothesis](../../../hypotheses/H-4646.yaml) ·
[Preregistration](../../../prereg/PRE-4646.yaml) ·
[Study plan](STUDY.md) · [Assessment and keys](ASSESSMENT.md) ·
[Practice sheet](PRACTICE.md) · [Proofs](Coevolution.lean)

This is a design and synthetic verification package. There are no
participants, observations, study results or live-run permissions.
Unlike the earlier six-role panels, this question requires human
participants. Agent simulations cannot answer it.

## The comparison

A proposed pilot assigns 72 developers in 24 matched trios. Everyone
gets the same build task and 45 minutes. Only the workflow changes.

| A · Independent | B · Delegate and review | C · Structured collaboration |
| --- | --- | --- |
| Design, implement and test alone | Request a complete AI draft, inspect and revise | Predict a failure first, challenge a competing design, run a distinguishing check, defend the choice |

Four fresh **unaided** forms measure baseline, immediate performance, 24
hours and seven days. Each form covers pooling, boundaries, tie breaking
and identity. Each case earns seven separate bits for tracing, mathematical
reasoning, intervention prediction, alternatives, verification, repair
and scope of evidence. The build artifact has a different scorecard.
An optional assisted-versus-solo comparison happens after the final lock.

For example, consider synthetic unaided scores of 1, 3, 2 and 2 on one
coordinate. The developer retains a gain of **+1** at day seven while
losing **1** relative to the immediate test. Neither number alone captures
both facts. The same scores are compatible with an excellent or a broken
build. See [review guidance](../../../docs/human-ai-review.md) for how
to describe what someone actually checked.

### What would count?

The primary coordinate is the number of cases where **both** the faulty
and corrected outputs were predicted correctly. Compare changes from
baseline to day seven within trios. C has to clear both controls by at
least half a case on average and pass both exact one-sided tests at
0.025 each. For each comparison, exchanging labels independently in 24
trios gives 16,777,216 possible assignments conditional on the third arm.
The threshold allows at most 419,430 equally or more favorable assignments.

| Synthetic differences for one comparison | Mean | Exact upper tail | Outcome for this comparison |
| --- | ---: | ---: | --- |
| Three +4, 21 ties | 1/2 | 1/8 | Too few informative trios |
| Eleven +1, 13 ties | 11/24 | 1/2048 | Below the size threshold |
| Twelve +1, 12 ties | 1/2 | 1/4096 | Clears both thresholds |
| One unavailable endpoint | Interval | Withheld | Joint decision incomplete |

A strong build, extra model calls, gains on other dimensions or one
positive contrast cannot make up for the other contrast. Assignment
effects concern these workflows as bundles. The study has no test of
model learning, general intelligence, personal reliability or authority.

## Reproduce the checks

Use Python 3.12 with the repository's test requirements and Lean 4.19.0.
From the repository root run

```sh
python tools/validate.py --base origin/main
python -m pytest tests/test_parallax_046.py -q
bash calibration/hermes_desk/p046/check.sh
```

The [Python reference](protocol.py) takes adjudicated marks in memory.
The panel is indexed by zero-based trio and assigned arm. Each value is
a tuple of four Visit or None slots. The caller must establish identity,
allocation, timing, consent and assessment integrity independently.
`primary` computes the numerical decision only. Its return value never
authorizes data use or publication. The [design manifest](design.sha256)
covers the study, rubric, reference and public examples. The tests
check that the preregistration pins the manifest.

The Lean model proves signed change and its bounds, eligibility, isolation
of the causal coordinate, coverage and width of paired attrition intervals,
the four-order rotation and the number of equally weighted relabelings.
It proves that a recursive tail counter with pruning agrees with literal
sign enumeration, including ties. The Python implementation instead
uses a histogram. [Generated checks](crosscheck.py) compare their integer
counts on 81 small panels and seven full-length synthetic panels, plus
the form schedule and all 16 possible four-bit causal marks.

Those finite cross-checks do not prove equivalence for all Python inputs.
The proofs cannot establish blinding, independence of real draws, lack
of outside help, equal form difficulty, rater validity or a treatment
effect. Missing live materials and approval requirements are listed in
[the plan](STUDY.md#before-any-live-work). No human study starts here.
