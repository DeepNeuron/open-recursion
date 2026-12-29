# PARALLAX-050B · Reasoning Path Integrity

[Hypothesis](../../../hypotheses/H-7750.yaml) · [Preregistration](../../../prereg/PRE-7750.yaml) · [Panel](protocol.py) · [Scoring](score.py) · [Lean](Integrity.lean)

In [049B](../p049b/README.md), seven of 48 longer responses reached
the correct endpoint without following every arrow. Can a role catch
such an error when someone else supplies the path? We measure detection
and localization in separate requests. This study evaluates visible
work. It cannot identify a model's internal reasoning process.

## Try a crossed block

Start at 0. Use these four operations in order. Each entry in a path
shows the state after the corresponding operation.

| Rules | Step 1 | Step 2 | Step 3 | Step 4 |
|---|---|---|---|---|
| Left | Add 1 mod 4 | Take remainder mod 2 | Add 1 mod 4 | Add 1 mod 4 |
| Right | Add 3 mod 4 | Take remainder mod 2 | Add 1 mod 4 | Add 1 mod 4 |

| Proposed path | Left rules | Right rules |
|---|---|---|
| 0 → 1 → 1 → 2 → 3 | Valid | First error at 1 |
| 0 → 3 → 1 → 2 → 3 | First error at 1 | Valid |

Both paths reach 3. Under the left rules, the second path has exactly
one invalid step. Taking the remainder merges the two possible states
1 and 3. This hides the error from any endpoint check.

For a different failure, replace the second step with add 3 mod 4 on
the left and add 1 mod 4 on the right. Both valid routes now return to
0 at step 2. Crossing their paths creates **two** violations. The second
jump undoes the first mistake. A reviewer must report the first one.
The examples illustrate the generator. The exact trials are in the panel.

## What counts

Each of the six Hermes roles sees twelve blocks. We cross four-letter
arrow maps and small counter operations with the two failure mechanisms
and first errors at positions 1, 2 and 3. Each block supplies four
correct-ending combinations above and one wrong ending with its only
violation at step 4. Each combination receives a Yes or No judgment and
an independent request for the first wrong step, using 0 for a clean
path. Seven final copy prompts test all output symbols. Requests have
fresh contexts and the runner shuffles them within each role and phase.

A joint block requires all four correct-ending judgments and all four
locations correct. The preregistered claim requires the same role to
pass two joint blocks differing in domain, mechanism and first-error
position. Copy and wrong-ending controls are descriptive. Shared weights
(two roles per model), related trials and constrained greedy decoding
limit the claim to this panel. The six roles are not independent samples.

## Checks

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p050b/check.sh
python -m pytest tests/test_parallax_050b.py -q
```

Lean proves the first-error checker accepts exactly the unique valid
path, proves the two error mechanisms and excludes rules-only and
trace-only shortcuts from perfect crossed classification. The private
recount recomputes all 187 counts from the encoded transition tables,
proposed paths and temporary answers with native evaluation. Python
validates the panel and prompts. Lean does not authenticate model outputs
or verify the English rendering. Only aggregate counts leave the runner.

## Results

[Result record](../../../results/RES-7750.yaml) · [Pooled counts](pooled.json) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52230207172) · [Frozen collector](https://github.com/DeepNeuron/open-recursion/blob/293a35e8127753a05db5130240178851f53057c8/.github/workflows/parallax-050b-inference.yml)

**H-7750 was refuted on this panel.** One role classified all four
paths in one block correctly. No role also got all four locations
right on any block. The registered criterion required two such blocks
with different domains, mechanisms and first-error positions.

### How often did rejection and localization agree?

These are two separate prompts about the same hidden error. A correct
location means the first wrong step, even when two steps are invalid.

| Verdict on a hidden error | Correct location | Other response | Total |
|---|---:|---:|---:|
| Rejected | 1 | 33 | 34 |
| Accepted | 15 | 95 | 110 |
| Total | 16 | 128 | 144 |

The only joint success was a pair of compensating arrow errors starting
at step 1. It says little on its own about whether the role followed the
rules. A fixed guess of step 1 would locate 48 of the 144 hidden errors.

### Why the paired score matters

The roles accepted 113/144 valid paths and rejected 34/144 invalid twins,
giving 147/288 correct verdicts (51.0%). Only 6/144 pairs were entirely
correct. Three were completely inverted. On the other 135, the verdict
stayed the same across the two paths. Those pairs give one correct
answer each. An endpoint-only checker gets 144/288 and zero full pairs.

Holding the proposed path fixed instead, the roles changed 13/144
verdicts when the rules changed. Every correct answer should flip.
The roles rejected 21/72 wrong endings and located 0/72 of those final
errors. Four of six roles copied every supplied answer, including
digits 2, 3 and 4. Those digits never appeared on a location problem.

### Post hoc observation

The reported location had **exactly the same distribution in every
true class**. Two thirds said clean and one third said step 1. The
empirical joint distribution therefore factors exactly on these 360
requests. The public [Lean replay](Release.lean) checks all 25 products
against the released table using integer arithmetic. This pooled fact
does not establish independence within each role. Different role-level
patterns can cancel. Copying a symbol also does not establish that the
role can select it in context.

The run used 762 calls and 90,416 tokens. The one-time trigger has been
retired. Public replay checks accounting, the verdict, the overlap and
the pooled factorization. The original private recount used anonymous
responses before disposal. The public data cannot regenerate those rows.

### Breakdown

| Domain | Mechanism | First fault | Valid accepted | Hidden rejected | Pair right | Located | Rejected & located | Full block |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Arrows | Merge | 1 | 7 | 4 | 0 | 4 | 0 | 0 |
| Arrows | Merge | 2 | 8 | 4 | 0 | 0 | 0 | 0 |
| Arrows | Merge | 3 | 8 | 4 | 0 | 0 | 0 | 0 |
| Arrows | Cancel | 1 | 7 | 5 | 1 | 4 | 1 | 0 |
| Arrows | Cancel | 2 | 8 | 6 | 2 | 0 | 0 | 0 |
| Arrows | Cancel | 3 | 6 | 5 | 0 | 0 | 0 | 0 |
| Counter | Merge | 1 | 12 | 0 | 0 | 4 | 0 | 0 |
| Counter | Merge | 2 | 11 | 1 | 0 | 0 | 0 | 0 |
| Counter | Merge | 3 | 12 | 2 | 2 | 0 | 0 | 0 |
| Counter | Cancel | 1 | 12 | 0 | 0 | 4 | 0 | 0 |
| Counter | Cancel | 2 | 11 | 1 | 0 | 0 | 0 | 0 |
| Counter | Cancel | 3 | 11 | 2 | 1 | 0 | 0 | 0 |

Each row has 12 valid paths, 12 hidden errors, 12 matched pairs and six
blocks. A pair requires accepting a valid path and rejecting its twin
under the same rules. A full block requires all four verdicts and all
four locations. The wrong-ending controls are excluded here.

### First-error confusion matrix

Rows give the true first wrong step, columns the reported step. Zero
means every step was valid. Only the final row has incorrect endpoints.

| True step | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 96 | 48 | 0 | 0 | 0 |
| 1 | 32 | 16 | 0 | 0 | 0 |
| 2 | 32 | 16 | 0 | 0 | 0 |
| 3 | 32 | 16 | 0 | 0 | 0 |
| 4 | 48 | 24 | 0 | 0 | 0 |
