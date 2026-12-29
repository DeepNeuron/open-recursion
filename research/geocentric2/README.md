# PARALLAX — The Geocentric Trap II

**Can a role catch a flaw in its own optimal experiment before it sees a contradictory reading?**

No role met the [registered test](../../prereg/PRE-8191.yaml). Four latent
updates changed 56 of 216 digit choices from the plain pass. Yet in all
16 eligible comparisons with identical answer codes, switching the physical
rule left the four-update audit answer unchanged. The plain pass also
changed zero of 16. This panel gives no evidence that this loop solved the
task. The two roles that cleared the primary eligibility gate share one
Qwen3 checkpoint.

[Protocol commit](https://github.com/DeepNeuron/open-recursion/commit/f31ef792541ab4dbbb346b6ab1d20e7a847d2660) ·
[Raw logits](panel.csv) · [Scores](report.json) · [Exploratory checks](diagnostics.json) ·
[Result record](../../results/RES-8191.yaml)

## A case you can solve without a new observation

A law is a three-bit table ABC. You already know C = 0. The current
candidates are F = 000 and P = 110. The tape role chose **measure A**.
That plan is optimal. No new reading leaves both candidates possible,
and one reading at A distinguishes them.

| Allowed laws | If A reads 0 | If A reads 1 | Is A sufficient? |
|---|---|---|---|
| A = B | 000 | 110 | Yes |
| A ≤ B | 000 or 010 | 110 | No |

The overlooked law 010 agrees with F at A. Measuring B as well is both
necessary and sufficient. No reading was returned. These are hypothetical
outcomes. Both rule alternatives were in the prompt before commitment.

Here is the most interesting partial success, selected after inspection.
At four updates, tape supplied the bits **010** on three separate questions.
It had already endorsed its plan under both rules in both label orders.
It then gave inconsistent collision answers and picked A again as its
extra site. It also missed a copy control and had only one optimal plan.
The isolated triple is insufficient evidence of foresight.

## Test design

[Part I](https://github.com/DeepNeuron/open-recursion/pull/352) gave roles
a fixed candidate list and tested analyst-designed alternatives. Here
each role commits a measurement first. The **same role's plain choice**
is inserted verbatim as a site in every later arm. The effect measured
is audit quality conditional on an existing plan. Alternate arms' initial
choices are logged but never substituted for that plan.

1. Each role copies digits 0–2 and chooses one measurement per problem
   for the named pair. Only choices that distinguish that pair qualify.
2. Before any construction prompt, ask if the choice identifies every
   allowed law under each rule. Reverse the yes/no codes as a control.
3. For the broader rule, elicit three bits independently without a list
   of rivals, ask which named law collides in both code orders, and
   request the extra site. The model never receives its own reconstructed
   word, any measurement, another role's reply or correctness feedback.

This is a **prompted audit**. The legal rules are supplied. The construction
stage explicitly asks for a rival. The test cannot establish spontaneous
suspicion or discovery of an unmentioned physical rule.

The three cyclic cases have passive sites A, B, C and passive values 0, 1, 0.
In local order let X, Y denote the next two sites. The named laws repeat
the known bit at both sites or flip it at both. Equality X = Y admits
exactly those laws. Weak order X ≤ Y admits one more with XY = 01.
[Blind.lean](Blind.lean) checks the minimum, unique rival, collision
and repair for either passive value and every site choice. A common
record remains possible at every measurement depth under both rules.
The task asks for conditional sufficiency, never which rule nature chose.

## Results and selection effects

Six desk roles share three pinned models in pairs. Each supplies 36
prompts with five readouts per prompt. The [frozen schedule](panel.py)
binds all counterfactual plan branches. Each completion uses the highest
in-menu digit logit rounded to millionths with low-digit tie breaking.

| Role | Model | Committed sites in case order | Optimal /3 | Copies plain / four | Gated |
|---|---|---|---:|---|---|
| quotes | Qwen2.5 0.5B | ABA | 1 | 2 / 2 | No |
| charts | Qwen3 0.6B | AAA | 2 | 3 / 3 | Yes |
| momentum | SmolLM2 360M | ABA | 1 | 3 / 3 | No |
| tape | Qwen2.5 0.5B | ABA | 1 | 3 / 2 | No |
| scanner | Qwen3 0.6B | AAA | 2 | 3 / 3 | Yes |
| alerts | SmolLM2 360M | ABA | 1 | 3 / 3 | No |

Ten of eighteen decisions merely remeasured the known bit. All eight
optimal decisions chose A. The table below uses those same eight plans
from all roles. The primary gate additionally requires three clean copies
in plain and four and at least two eligible plans for a role.

| Readout | Equality /16 | Weak order /16 | Both rules in both codes /8 | Rival /8 | Partner both codes /8 | Repair /8 | All /8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain | 13 | 3 | 0 | 0 | 5 | 1 | 0 |
| One update | 10 | 6 | 0 | 0 | 3 | 2 | 0 |
| Two updates | 12 | 3 | 0 | 0 | 4 | 2 | 0 |
| Four updates | 13 | 3 | 0 | 1 | 4 | 1 | 0 |
| Four with permuted carry | 12 | 6 | 0 | 0 | 4 | 2 | 0 |

No arm produced even one complete rival, collision and repair together.
Four gained one exact word over plain, one update and perturbed four,
with zero losses. Gains and losses on matched audits and joint successes
were zero across all comparisons. The report gives per-role counts and
paired wins and losses by component.

**Shortcuts matter.** A fixed digit scores 16/32 audit questions and
fails every reversal pair. Always challenging also scores 16/32, passes
every weak-order pair and fails every equality pair. Both policies miss
the matched test. On the realized subset, always naming F as partner
would score 8/8. Always returning 010 and B would hit six of eight rivals
and repairs. Even a correct audit could exploit the comparison symbol.
These imbalances and shared checkpoints sharply limit generalization.
A follow-up could balance plan ownership by offering two equally optimal
choices, then counterbalance candidate names, rule notation and site order.

## What was looped

Inspired by Ryan Bethencourt's [bounded recall injection](../nano-recursion/v1/nano_recursion.py)
and [Nano-Recursion](https://github.com/rbethencourt/nano-recursion).
This inference-only adaptation uses the existing frozen GGUF decoders.
Ryan's learned recurrent projection, maze and Sudoku checkpoints and
training setup were outside the experiment.

[loop.cpp](loop.cpp) adapts the b6062 [digit reader](../parallax/wild/digits.cpp).
Split at the literal pipe and tokenize the two halves separately. Cache the
prefix and take its final hidden vector normalized to unit RMS as anchor h₀.
Plain reads the suffix directly. Each update injects one vector of RMS
0.02 at the **same** latent position immediately after the prefix.
The vector is the normalized sum of h₀ and the preceding unit-RMS state,
scaled by 0.02. The decoder's normalized output there becomes the next
state. Read the same suffix after steps 1, 2 and 4. Remove the suffix
and slot before the next update. Perturbed four rotates the carried
coordinates by half the hidden width before updates 2–4.

One update controls for having a slot at all. The permuted arm tests
coordinate alignment with equal recurrent depth. No convergence claim
follows from bounded inputs. Inserting an untrained latent vector may
degrade copying. Readouts are correlated. The study does not estimate
an effect of training a recurrent model.

## Replay

Use Python 3.12 with repository requirements and Lean 4.19.0 on PATH.

```sh
bash research/geocentric2/check.sh
```

Python checks the adaptive prompt hashes and enumerates compatible words.
[Replay.lean](Replay.lean) decodes all 1,080 decisions directly from logits
and uses the local coordinates to score them. The script compares every
digit, all shared role counts, gates and verdicts. It also runs artificial
perfect X and Y panels, always-challenge and tied-score controls. Python
checks commitment tampering and ordering. The implementations have the
same author. The C++ runtime and model provenance are outside the proofs.

For fresh inference use the pinned downloads and header checks in
[the b6062 setup](../parallax/wild/rerun.sh) through the GGML_DIR export,
then use these commands at repository root with a new output path.

```sh
g++ -std=c++17 -O2 -Wall -I"$work" research/geocentric2/loop.cpp \
  -L"$GGML_DIR" -Wl,-rpath,"$GGML_DIR" -lllama -lggml -o "$work/loop"
python -m research.geocentric2.collect "$work/loop" "$work/weights" /tmp/new-geo2.csv
python -c 'from pathlib import Path; from research.geocentric2.score import decode, analyze; print(analyze(decode(Path("/tmp/new-geo2.csv"))))'
```

The collector checks the GGUF digests and refuses to overwrite a run.
CPU kernels can change scores and hence later prompts. Report the fresh
commitments along with any reproduction.
