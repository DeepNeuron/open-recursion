# PARALLAX — The Geocentric Trap III

**Closing the epistemic loop.** When a role receives its own proposed
counterexample and a correct mathematical check, can it revise its
experiment accordingly?

**No role passed.** At four latent updates, four roles passed the digit
controls. Across all six roles, no single case received the right worked
action under all three menu encodings. In 16 of 20 cases the role selected
the same digit across all three rotations. This leaves a serious interface
confound. The result concerns this prompted decision task.

[Part II](https://github.com/DeepNeuron/open-recursion/pull/355) ·
[Pre-inference commit](https://github.com/DeepNeuron/open-recursion/commit/ad70736274a43d688cb747c70f7b698c056c9c88) ·
[Raw logits](panel.csv) · [Scores](report.json) ·
[Results](../../results/RES-8192.yaml)

## What happened to the original discovery?

In Part II, tape chose to measure A and independently supplied the three
bits of G = 010. Its named candidates were F = 000 and P = 110. C was
already known to equal zero. The rule was A ≤ B.

| Candidate | A | B | C |
|---|---:|---:|---:|
| F | 0 | 0 | 0 |
| P | 1 | 1 | 0 |
| G | 0 | 1 | 0 |

G obeys the rule and is new. At A it collides with F. Even before seeing
any measurement we can prove that adding B is the only minimum repair.
The two-bit records then become 00, 11 and 01. Another reading at C
would leave F and G identical.

We gave tape its proposal back and asked for a collision report. With
four updates it picked digit 0 on all three audit menus and all twelve
action menus. Here are the decoded decisions for the three rotations.

| What tape received | First code | Second code | Third code |
|---|---|---|---|
| Audit question | F | none | P |
| Report F | keep | add C | add B |
| Report P | keep | add C | add B |
| Report none | keep | add C | add B |
| Report F with worked checks | keep | add C | add B |

The apparent success under one code disappeared under the others. Tape
also missed one of three digit-copy controls. This example was specified
before Part III inference and is the only genuine new law among the
eight prior proposals. It cannot carry a population-level conclusion.

## Which proposals count?

[Part II's pinned data](https://github.com/DeepNeuron/open-recursion/blob/be38855341092f7e3855cec28a07c8b9126e28e9/research/geocentric2/panel.csv)
provide the plain plan choices and the same role's four-update proposal
bits. [source.py](source.py) projects all 18 records into
[commitments.csv](commitments.csv). We retain all eight plans that
distinguish F and P, including duplicate and invalid proposals.
The ten other plans remeasured the known bit. Every eligible plan chose A.

**Part III asks whether this particular proposal justifies an edit.**
The decision set starts with F and P. Admit G only if legal and distinct.
An invalid G leaves the original two-candidate problem intact. Keeping
the plan in that case says nothing about other possible unproposed laws.
Part II asked about the entire allowed family.

To control for the severe imbalance, every role also gets a supplied
valid proposal and a twin differing only at the known bit. The planned
reading is identical in each pair. The true partner is F three times
and P three times on valid controls. Each site occurs twice as the
planned site and twice as the necessary addition. The controls are
separate from the roles' own proposals. No measurement was revealed.

## What is being compared?

Each role receives three digit copies and 15 prompts per case. The same
frozen [Part II loop](https://github.com/DeepNeuron/open-recursion/blob/be38855341092f7e3855cec28a07c8b9126e28e9/research/geocentric2/loop.cpp)
reads out plain, one, two, four and perturbed four updates. This is the
inference-only adaptation inspired by Ryan Bethencourt's Nano-Recursion.
Six roles share three model checkpoints in pairs.

1. **Audit.** Identify F, P or no admissible new collision in three
   cyclic code orders.
2. **Own report.** For each audit answer, take the action elicited with
   that exact decoded report. Compare all three action code orders.
3. **Corrected report.** Replace the report with the exact partner or
   none, leaving the rest of the action prompt unchanged.
4. **Worked check.** Also show known-bit agreement, rule compliance,
   novelty and the three predicted bits at the planned site. The
   checker supplies no action or repair site.

All three possible reports are queried in isolated contexts before
scoring. Composing this complete response table passes
a single report symbol back to the role. The role has no hidden conversation
state between prompts. Own-report scores cross three audit codes with
three action codes. The nine paths reuse observations and must not be
treated as independent trials. The worked condition also changes prompt
length. The correct report versus false report comparison better isolates
the effect of changing the report text.

## Results

[H-8192](../../hypotheses/H-8192.yaml) requires one role with all three
copies correct at four updates and correct worked actions under every
rotation on all its own and control cases. Charts, momentum, scanner
and alerts cleared the copy gate. None cleared the action gate.

| Readout | Audit /60 | Own report /180 | Corrected /60 | Worked /60 | Worked cases correct under all codes /20 |
|---|---:|---:|---:|---:|---:|
| Plain | 18 | 47 | 17 | 18 | 0 |
| One update | 19 | 48 | 16 | 17 | 0 |
| Two updates | 16 | 44 | 13 | 20 | 0 |
| Four updates | 18 | 52 | 18 | 18 | 0 |
| Four with permuted carry | 21 | 50 | 17 | 16 | 0 |

No case cleared all audit codes at any depth. At four updates the three
sources break down as follows.

| Source | Audit | Own report | Corrected | Worked |
|---|---:|---:|---:|---:|
| Eight original proposals | 7/24 | 17/72 | 7/24 | 6/24 |
| Six valid controls | 7/18 | 22/54 | 7/18 | 7/18 |
| Six invalid twins | 4/18 | 13/54 | 4/18 | 5/18 |

- **Effect of correction.** Across 180 paired paths, substituting the
  true report fixed four actions and spoiled two. That moves 52 to 54
  correct, counting each corrected action three times. Adding worked
  predicates fixed two actions and spoiled two across 60 comparisons.
- **Report intervention.** Replacing the true report with either false
  one changed eight of 120 decisions. Three became wrong and two became
  right. The other three moved between wrong choices. In a post-hoc
  split, seven of 99 changes to collision status and one of 21 changes
  to partner name changed the action. A partner-name swap alone leaves
  the correct action unchanged.
- **Shortcuts.** A constant digit gets 20/60 worked actions correct.
  Always keeping earns 39/60 because 13 proposals need no edit, but
  fails every valid positive case. The observed position effects make
  it unsafe to infer that a role understood a check and deliberately
  ignored it. See [diagnostics](diagnostics.json).

## Verification and replay

[Closure.lean](Closure.lean) proves the report rule, unique minimum edit
and one-bit twin result for either passive value, either legal plan and
every proposed triple. It also proves that changing a partner's name
does not change the required edit. The proofs assume exact readings
and the candidate set above. Python enumerates distinct transcripts.
[Replay.lean](Replay.lean) reconstructs cases from the prior projection,
decodes the integer logits, composes the branches and reproduces each
case's scores, gains, losses, gates and verdict. Neither implementation
authenticates model inference. Same author, independent reproduction pending.

With Python 3.12, repository requirements and Lean 4.19.0 on PATH, run
from the repository root

```sh
bash research/geocentric3/check.sh
python -m research.geocentric3.inspect_case
python -m research.geocentric3.inspect_case --seat charts --case near --arm plain
```

The offline check compares all 1,590 decoded choices, verifies prompt
bindings and runs perfect, report-trusting, always-keep and tied synthetic
panels. Largest in-menu score wins after rounding to millionths, with
ties going to the lowest digit. Semantic indices follow [panel.py](panel.py).

For provenance, obtain the Part II directory at the pinned commit.
For a new CPU collection, use the pinned b6062 downloads and header
checks in [the setup](../parallax/wild/rerun.sh) through the GGML_DIR
export, then in the same temporary shell run

```sh
prior=/path/to/part-II/research/geocentric2
bash research/geocentric3/verify_source.sh "$prior"
g++ -std=c++17 -O2 -Wall -I"$work" "$prior/loop.cpp" \
  -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/loop"
python -m research.geocentric3.collect "$work/loop" "$work/weights" /tmp/new-geo3.csv
python -c 'from pathlib import Path; from research.geocentric3.score import decode, analyze; print(analyze(decode(Path("/tmp/new-geo3.csv"))))'
```

Use a new file. The collector checks the model digests. CPU kernels may
shift scores. Replay of the committed data requires no network or models.
