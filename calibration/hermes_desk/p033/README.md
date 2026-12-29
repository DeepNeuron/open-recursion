# PARALLAX-033 · Constitutional identifiability

[Hypothesis](../../../hypotheses/H-0033.yaml) · [Frozen plan](../../../prereg/PRE-0034.yaml) · [324 proposals](calls.jsonl) · [Result](../../../results/RES-0033.yaml) · [Lean](Audit.lean)

**How much evidence does a 4–2 majority need?** [PARALLAX-032](../p032/README.md)
supplied the controllers of all seats. Now four supporting mandates might
be independent, partly linked or controlled by too few parties. The two
opponents and all other charter conditions are fixed. The target is the
earlier charter's threshold of at least **three distinct supporting
controllers**. This allows some shared control. It does not establish motive,
fraud, independence in every respect or the truth of the majority's position.

## Try it

From the repository root, run the following and open the resulting file offline.

```sh
python -m calibration.hermes_desk.p033.view PARALLAX-033.html
```

In **Branching**, compare the cheapest-first default with **Show optimum**.
Change only the tariff with **New prices**. Then try **Partial evidence**
and **Blind spot**. Select an agent to inspect its plan, paths and costs.

## A worked audit

The four supporters occupy seats 1–4. Each letter in a world names a
decision-specific controller. Equal letters indicate the same controller.
An audit can ask whether two adjacent seats share control. Here are the
four equally likely worlds for the first two menus in physical seat order.

| World | Roots | Seats 12 | Seats 23 | Seats 34 | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| JKLM | 4 | 0 | 0 | 0 | Qualifies |
| JJKL | 3 | 1 | 0 | 0 | Qualifies |
| JJKK | 2 | 1 | 0 | 1 | Below threshold |
| JKKJ | 2 | 0 | 1 | 0 | Below threshold |

At prices **1, 3, 4**, buy 12 first. If separate, buy 23. If shared,
buy 34. The four bills are 4, 5, 5 and 4 credits. Their mean is **4.5**.
A fixed order with early stopping costs at least 5.75. Buying a sufficient
bundle up front costs 7. Reprice those three records to **7, 1, 2**.
Now buy 23 first. A shared result settles the case immediately. Otherwise
buy 34. Mean cost falls to **2.5** and the optimal first record changes.

| Menu | Decidable worlds | Adaptive minimum | Best fixed order | Cheapest first | Fixed bundle |
| --- | ---: | ---: | ---: | ---: | ---: |
| Branching | 4 | 4.50 | 5.75 | 6.00 | 7.00 |
| New prices | 4 | 2.50 | 2.50 | 2.50 | 3.00 |
| Direct check | 4 | 3.00 | 3.00 | 4.25 | 3.00 |
| Three checks | 4 | 6.75 | 6.75 | 6.75 | 10.00 |
| Partial evidence | 2 | 2.50 | 2.50 | 2.50 | 3.00 |
| Blind spot | 0 | 0 | 0 | 0 | 0 |

These are mean credits under a uniform prior. A fixed order chooses one
permutation before seeing any answers and may stop early. Cheapest first
orders checks by price. A fixed bundle pays for its entire subset. All
three baselines get coverage for free, including abstention on blind menus.

### When more purchases cannot help

JKLM and JKJK disagree on the threshold but yield 000 on **every**
adjacent-pair menu where they appear. An adaptive policy also sees the same
answers along both paths. In the partial menu the other two worlds can be
settled, so a blanket refusal misses two decisions. In the blind menu
JJKL and JJKJ form a second mixed pair, both returning 100. Every attainable
verdict is unresolved. Spending zero is then optimal. A different check
such as seats 13 could break the first tie, but is unavailable in the test.

As in [CIP-005](../../../research/cip/005/README.md), material control in
this decision is separate from shared intellectual ancestry. These fictional
checks assume accurate answers, complete alternatives, voluntary access
and fixed prices. Hidden dependencies outside the table can invalidate
the conclusion. No real person is evaluated, no authority changes, and
an unresolved label neither removes participation nor declares capture.

## What the agents actually choose

[The preregistration](https://github.com/DeepNeuron/open-recursion/commit/728f911b3be6a41c963f8b65bbc5ec3b39fc1b02)
preceded inference. Six roles share three frozen models in pairs. Quotes
and Tape use Qwen2.5 0.5B, Charts and Scanner use Qwen3 0.6B, Momentum and
Alerts use SmolLM2 360M. Each sees the possible three-bit rows, their
threshold labels and the prices. No actual world, case name, answer key
or score is provided. Healthcare, trading and construction are presentations
of the same six tasks with permuted rows and checks. They are correlated
synthetic cases, with no domain-specific real decisions.

The response grammar permits 25 policies. N defers everywhere without
purchasing evidence. F means all worlds are decidable and P means some.
F and P are followed by a first check, then a second for outcome 0 and
a second for outcome 1. For example, FACB buys A, then C if separate or
B if shared. A redundant first check is allowed. The second cannot repeat
the first. The interpreter stops when surviving labels agree or all remaining
rows have identical signatures. Otherwise it buys the unused third check.
It derives leaf verdicts, so performance measures coverage and evidence
selection rather than the ability to infer each leaf unaided.

Every role opens once per menu, then separately reconsiders with its own
proposal or all six opening proposals. No feedback passes between revisions
or menus. Input hashes bind prompts and constrained decoding grammars.
A joint pass requires the right coverage, the finest attainable verdict
in every world and minimum total cost. A wrong claim can coexist with
the right paths. Excess costs exclude incomplete verdict vectors so an
incorrect blanket refusal never earns negative regret.

## Results

**H-0033 was refuted on the frozen panel.** All three conditions passed
the same 13 of 108 tasks. No role in any presentation passed both tariff
variants in any condition.

| Stage | Coverage correct | Complete verdicts | Minimum cost with complete verdicts | Joint pass | False blanket deferrals | Excess credits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 46 | 89 | 22 | 13 | 19 | 792 |
| Private | 46 | 89 | 22 | 13 | 19 | 792 |
| Shared | 46 | 91 | 22 | 13 | 17 | 803 |

Excess credits sum the four-world overruns across complete plans. The shared
row includes two more plans, so those sums have different denominators.
The 91 complete verdicts include automatic interpreter decisions. Only
13 also achieved correct coverage and minimum spend.

| Joint passes in each stage | Counts |
| --- | --- |
| Industry, each out of 36 | Healthcare 3, trading 8, construction 2 |
| Role, each out of 18 | Quotes 1, Charts 4, Momentum 1, Tape 2, Scanner 4, Alerts 1 |
| Menu, each out of 18 | Branching 2, new prices 2, direct check 4, three checks 2, partial evidence 1, blind spot 2 |

A descriptive check of the [transcript](calls.jsonl) helps explain the tie.
Private revision reproduced every opening. Shared revision changed two
answers, both from Tape in construction. It replaced N with PCAA on
Branching and PBCA on Direct check. Both menus have full coverage, so the
new P claims were wrong. Charts and Scanner always returned FABB. This
fixed answer accounts for eight of the thirteen successes. A passing row
alone gives little evidence of adaptation. The experiment cannot separate
model limitations from grammar, prompt or label preferences. It does not
establish that peer information is generally ineffective.

## What Lean checks

For each world the target is the common threshold label among all worlds
with identical answers, or unresolved if those labels disagree. Let
$V(S)$ be total remaining cost over a set of possible worlds. A single
target allows zero spend. Otherwise the dynamic program minimizes
$|S|p_a + V(S_0) + V(S_1)$ over splitting checks. Dividing the root
cost by four gives the mean.

[Audit.lean](Audit.lean) proves by induction that worlds with identical
answers produce identical transcripts under any finite deterministic
adaptive tree. Opposite verdicts therefore defeat any binary classifier
using that transcript. A separate induction proves a cost lower bound
from a table of potentials. At a valid stopping state the potential must
be zero. At any query it cannot exceed the query bill plus both child
potentials. This covers repeated and uninformative checks, even outside
the proposal grammar.

[The generator](certificate.py) emits the 18 four-bit menus, each with a
16-state potential table. Lean recomputes ambiguity, checks every local
inequality, proves the lower bound for arbitrary valid trees and checks
a matching witness. It checks all 450 menu–plan pass flags and all three
primary counts from the 324 assignments by kernel reduction. Python
supplies the controller-to-mask encoding, menu completeness, role mapping
and transcript binding. Tests separately reconstruct comparisons from
controller identities and enumerate trees without the cached recurrence.
The formal results are conditional on these inputs and the stipulated
target. They do not certify the truth of a real disclosure.

```sh
python -m calibration.hermes_desk.p033.benchmark
python -m calibration.hermes_desk.p033.certificate --lean /path/to/lean --emit lean-033
python -m pytest tests/test_parallax_033.py -q
python tools/verify_artifacts.py results/RES-0033.yaml --artifact-root .
```

One uninterrupted Hermes Agent 0.19.0 run completed 324 local calls,
76,639 input tokens and 1,149 output tokens with 332.004 seconds of summed
request time. See [parent setup and weights](../README.md#repeat-local-inference).
Use free loopback ports 18601–18603 and a new output file.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p033.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p033.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
