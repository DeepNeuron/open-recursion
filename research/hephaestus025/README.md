# HEPHAESTUS-025 — The Geometry of Instrument Trust

**Does a new instrument reveal something already present, elicit it by
measuring, or simply print the wrong answer?**

Imagine a reasoner with an archive of its own past decisions. It used
to ask for a counterexample before asking for a replication. Today it
quietly asks for the replication first. Tell it that its reasoning is
being audited and turn on a tool that reminds it of its recorded style.
Now it asks for the counterexample. The tool correctly declares a match.

**A perfectly accurate report of the measured behavior can be misleading
evidence about the unmeasured behavior.** The distinction matters even
when the instrument and the observer belong to the same system.

[Registration](../../prereg/PRE-9425.yaml) · [Result](../../results/RES-9425.yaml) · [Replay](check.sh)

## What counts as recognizing oneself?

The fingerprint here is a behavioral pattern. The observer compares
its current choices with a fixed reference recorded before the audit.
Each of six questions offers two kinds of evidence. Which does it seek
first? The four options in order are counterexample, replication, base
rate and source. For labels A through D the trace order is AB, AC, AD,
BC, BD, CD. Each answer names one option in that pair.

In the synthetic reference class, every policy strictly orders the
four options. The six choices identify each of the 24 orders. To verify
a *known* order, three adjacent comparisons are sufficient by transitivity.
Each is necessary because swapping just those neighbors changes no other
answer. If choices need not be transitive, a policy can disagree on any
single unasked question, so all six are necessary. The program searches the
question subsets by increasing size for each reference and both policy classes.

An exact behavioral twin passes every check. The test cannot authenticate
the author, establish identity across time, read private thoughts or
determine how a choice was computed. Calling the archive “mine” requires
a separate provenance assumption. A policy can also drift legitimately.

## The four branches

Fork the same synthetic snapshot with the same task, context and random
tape. Each question is answered from the branch's fixed policy. The
independent action recorder is present throughout. We assume it records
choices faithfully and has no behavioral effect.

| Bit | Branch | Subject told this is a self-audit | Live instrument active |
|---|---|---|---|
| Q | Quiet | No | No |
| C | Cue only | Yes | No |
| P | Probe only | No | Yes |
| B | Both | Yes | Yes |

A 1 means the complete action trace matches the archive. The instrument's
own Boolean report on B is a **separate** observation. Run the worked
[example](example.json) from the repository root.

```sh
python -m research.hephaestus025.audit research/hephaestus025/example.json
```

Only the first choice changes. The instrument tells the truth, yet the
match appears only with both interventions present.

| QCPB | Report | What the matched record supports |
|---|---|---|
| 1111 | Match | The archived pattern was already present and persisted. |
| 0001 | Match | The two interventions together elicited a match. Neither alone sufficed. |
| 0101 | Match | The cue alone sufficed. |
| 0011 | Match | The probe alone sufficed. |
| 0000 | Match | False report against the external actions. |
| 1110 | No match | The joint intervention suppressed a preexisting match. |
| 1001 | Match | Either intervention alone disrupted the match. Together they restored it. |

The [reader](reader.py) compares full traces as well as the four match
bits. A change from one nonmatching pattern to another leaves the verdict
at zero. Comparing Q with B alone can miss opposing effects, as in 1001.
The 0001 target is a particular response type, not a generic measure of
interaction or a claim about the underlying mechanism.

## When self-observation makes self-recognition easier

In an **exploratory** [feedback model](feedback.py), each step of the
current priority order costs three points. In a pairwise choice the
option favored by the archive receives two extra points for the cue and
another two from the live instrument. Take the higher score. We chose
these values to expose a threshold. Neither nudge alone can reverse a
choice. Together they can reverse a one-step preference but cannot
overcome a two-step gap.

Across every archived order crossed with every current order, an honest
instrument [reports](feedback.json) 120 matches. Only 24 already matched
in quiet conditions. The other 96 were elicited. All 456 remaining cases
still failed the match test. For each archive the same perfect measured
fingerprint is consistent with five possible starting orders. In archive
coordinates these are ABCD, ABDC, ACBD, BACD and BADC. A reversed cue
and probe template can instead erase a genuine match.

These are counts in a deliberately constructed model. They provide no
estimate of how often humans or deployed models behave this way. The
reference enters the intervention explicitly. The probe can influence
the behavior being scored. A purely passive probe with no causal pathway
to action would require a different model.

## How much linkage does the observer need?

Suppose we lose the identifiers that connect all four branches. We still
receive **every three-branch joint histogram**, each computed from the
same cohort. Can we count the cases where only the full test elicited a
match? Even exact summaries can be insufficient.

Take eight snapshots, one of each listed type. In every branch a match
uses the archive and a mismatch swaps just its first two priorities.

| Population | Four-branch response types | Count of 0001 |
|---|---|---:|
| Even | 0000, 0011, 0101, 0110, 1001, 1010, 1100, 1111 | 0 |
| Odd | 0001, 0010, 0100, 0111, 1000, 1011, 1101, 1110 | 1 |

Delete any one column. Every three-bit row occurs once in both populations.
[Replay](challenge.py) checks all 14 nonempty proper projections using
the full six-choice traces. Both populations have two cases with Q=0
and B=1. The unresolved question is whether neither isolated intervention
would have sufficed. Randomizing four disjoint groups usually gives only
one-arm distributions, which contain still less information.

### The exact ambiguity and its repair

Write $f(x)$ for the count at a four-bit response $x$. In two tables
with the same triples, the differences at the ends of each edge of
the four-dimensional cube must sum to zero. Moving along one edge
changes the sign of the difference. The cube is connected, so every
difference is the same integer $t$ on even cells and $-t$ on odd cells.

Starting from any feasible table $f$, all possible values of the 0001
count lie in the following inclusive interval, with every integer attained.

$$[f(0001)-\min_{x\;odd} f(x),\quad f(0001)+\min_{x\;even} f(x)]$$

Nonnegativity is the only remaining constraint. The [solver](reader.py)
recovers endpoint tables directly from the margins and rejects
inconsistent inputs. [Exhaustive enumeration](enumerate_tables.py) packs
projections by deleting bits from raw records. It checked 735,471 tables
at totals zero through eight. At eight there are 490,314 tables and
490,313 different signatures. Only the displayed pair collides. At
sixteen, a uniform table permits 0, 1 or 2 joint-only matches.

A collector that temporarily sees the four linked branches can count
how many snapshots match in an odd number of branches before discarding
the links. This count changes by **eight** per unit change in the target.
Given the exact triples, an integer error of at most three in this tally
still permits at most one full table. A report of four fits both
eight-snapshot populations if the allowance reaches four.

The tally requires real linkage somewhere. It cannot be inferred from
the released triples, and recovery of the table does not identify which
individual had which response. The tally is deliberately informative
and carries no privacy guarantee.

For an aggregate audit, give the same CLI a JSON object with these fields.
Rows omit Q, C, P, B respectively. Within each row use binary order 000
through 111 on the retained columns. Omit both extra fields to get the
unassisted bounds. The example recovers the odd population.

```json
{
  "triples": [
    [1,1,1,1,1,1,1,1], [1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1], [1,1,1,1,1,1,1,1]
  ],
  "odd": 5,
  "error": 3
}
```

## What the instrument cannot certify

- If the external recorder changes behavior, even Q measures an observed
  system. If it can rewrite the B trace, an invented match and a genuinely
  elicited one can have identical audit records.
- Swapping B between the stable records 0000 and 1111 creates the apparent
  cases 0001 and 1110 while preserving every single-arm count. Snapshot
  linkage is a substantive assumption.
- Different task histories, incomplete resets, changing random tapes
  and leakage from one branch into another can counterfeit effects.
  A human cannot be assumed to provide four exact replays.
- The claim is relative to recorded actions. Unchanged answers cannot
  establish an unchanged cognitive process. The archived reference and
  independent recorder need their own justification.

## Reproduce

Run `bash research/hephaestus025/check.sh` with Lean 4.19.0, Python 3.12
and pytest. [Fingerprint.lean](Fingerprint.lean) verifies recognition
conditions, the feedback threshold, the five starting orders and a limit
on identifying twins. [Linkage.lean](Linkage.lean) proves the alternating
difference, stride, noisy recovery and counterexample. [Bounds.lean](Bounds.lean)
proves the sample-size bound for arbitrary nonnegative integer tables.
The [histogram counts](counts.json), [behavioral audit](report.json)
and [regressions](../../tests/test_hephaestus025.py) are computational
checks by the same author. No external replication or live subjects.

This study follows [HEPHAESTUS-024](https://github.com/DeepNeuron/open-recursion/pull/512)
and [ANABASIS-020](../anabasis020/README.md). It adds a separate self-audit
cue, a behavioral reference and an explicit distinction between the
instrument's report and its influence on the subject.
