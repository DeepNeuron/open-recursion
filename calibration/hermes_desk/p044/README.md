# PARALLAX-044 · Causal epistemic repair

[Hypothesis](../../../hypotheses/H-0044.yaml) · [Preregistration](../../../prereg/PRE-0045.yaml) · [Design](protocol.py) · [Lean](Repair.lean)

In [043](../p043/) all nine successful chains had an earlier error.
Correcting a step might remove a lucky cancellation. Which repairs
actually help, and where do the remaining errors occur?

## Result · H-0044 refuted on this panel

[Pooled counts](pooled.json) · [Result record](../../../results/RES-0044.yaml) · [Lean accounting](Published.lean) · [Run](https://github.com/DeepNeuron/open-recursion/actions/runs/52174425815)

**Pricing repairs changed no complete outcomes.** The same 9/54
purchases succeeded with and without the correct net values. All nine
now had a correct suffix. Supplying the action instead raised successes
to 22/54. Twelve of the 13 gains were correct at every subsequent step.
That is evidence for the role's ability to use a supplied decision on
these cases. It does not establish unaided recovery or a lasting skill.

| Supplied step | Correct / 54 | Gained | Lost | Clean gains | Correct suffix / 54 | Correct WAIT / 18 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 9 | 0 | 0 | 0 | 0 | 0 |
| Reference flags | 9 | 0 | 0 | 0 | 0 | 0 |
| Active flags | 9 | 0 | 0 | 0 | 0 | 0 |
| Net values | 9 | 0 | 0 | 0 | 9 | 0 |
| Action | 22 | 13 | 0 | 12 | 21 | 18 |
| Action + compatible set | 31 | 22 | 0 | 22 | 31 | 18 |

Supplying the action had the lowest verification cost per net gain
among the two repairs with positive gains. Supplying the compatible
states as well raised the total by nine for 54 additional checks, or
six checks per extra net success compared with the action alone.
The latter contrast is a difference in totals. The published gains
and losses are paired against the natural path only.

| Supplied step | Checks | Model calls | Tokens | Fees | Checks per net gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 324 | 21,197 | 108 | — |
| Reference flags | 54 | 270 | 17,291 | 108 | — |
| Active flags | 54 | 270 | 17,075 | 108 | — |
| Net values | 54 | 270 | 16,792 | 108 | — |
| Action | 54 | 270 | 18,650 | 90 | 4.15 |
| Action + compatible set | 108 | 216 | 15,246 | 90 | 4.91 |

Costs above cover the 54 purchase cases only. The actual run across
both experiments, including the 18 WAIT controls, used 1,700 calls
and 148,873 prompt plus completion tokens after reuse. The
[collection workflow](https://github.com/DeepNeuron/open-recursion/blob/fcd1056cc516acca417a255a93c3b88879078c95/.github/workflows/parallax-044-inference.yml)
ran once and was retired. It uploaded no artifacts.

### Evidence strength and switching

**Only 39/72 initial answers agreed with the assigned prior.** The
same 39 eligible choices enter each evidence form. Among those choices
the odds rule predicts 59 switches and 97 holds per form across four
strengths. The new-site description produced the most disagreements,
70/156 (23 premature and 47 missed), compared with 67/156 (20 and 47)
for passive observations and 66/156 (17 and 49) for interventions.
This small spread in a fixed panel cannot rank evidence types generally.

Columns from 0 to 5 bits count switches among eligible choices. An
exact curve follows the odds rule at every dose. None of the 117
curves did. The 10-bit rare event with equal likelihoods prompted
3/39 switches (1/20 and 2/19). It is a separate prompt with different
wording, so it cannot isolate the effect of rarity.

| Prior | Form | Eligible / 36 | 0 bits | 1 bit | 3 bits | 5 bits | Premature | Missed | Exact curves |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 to 1 | passive | 20 | 4 | 4 | 4 | 4 | 8 | 32 | 0 |
| 4 to 1 | intervention | 20 | 2 | 3 | 4 | 3 | 5 | 33 | 0 |
| 4 to 1 | transfer | 20 | 3 | 6 | 4 | 4 | 9 | 32 | 0 |
| 16 to 1 | passive | 19 | 4 | 4 | 4 | 4 | 12 | 15 | 0 |
| 16 to 1 | intervention | 19 | 4 | 4 | 4 | 3 | 12 | 16 | 0 |
| 16 to 1 | transfer | 19 | 4 | 5 | 5 | 4 | 14 | 15 | 0 |

Across the 117 curves, just two switched at 5 bits but held at zero,
and one did the reverse. The remaining 114 made the same choice at
both endpoints. No sustained switch first appeared at 3 or 5 bits.
This weak sensitivity makes an intrinsic belief threshold unidentifiable
here. The counts below are shared, repeated choices. They cannot be
treated as 117 independent agents.

| Prior | Form | From 0 | From 1 | From 3 | From 5 | Unreached | Any reversal | Only at 5 vs 0 | Only at 0 vs 5 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 to 1 | passive | 4 | 0 | 0 | 0 | 16 | 0 | 0 | 0 |
| 4 to 1 | intervention | 2 | 1 | 0 | 0 | 17 | 1 | 1 | 0 |
| 4 to 1 | transfer | 3 | 1 | 0 | 0 | 16 | 2 | 1 | 0 |
| 16 to 1 | passive | 4 | 0 | 0 | 0 | 15 | 0 | 0 | 0 |
| 16 to 1 | intervention | 3 | 0 | 0 | 0 | 16 | 1 | 0 | 1 |
| 16 to 1 | transfer | 4 | 0 | 0 | 0 | 15 | 1 | 0 | 0 |

## Replace one answer and let the role finish

Replay the same 72 synthetic cases for six roles sharing three models
in healthcare, trading and construction. Every path starts with the same
information. The natural path runs unchanged. Four paths substitute
the reference answer at one boundary, respectively the initial separation
flags, active flags, net values or action. A fifth substitutes both action
and the compatible states. The last path tests only the final mapping
after assistance. No arm supplies the final answer. Earlier answers stay
fixed. Every later model call sees the usual input from the preceding step.
Identical prompts with the same grammar share one answer within a case.

The primary repair is pricing. In 043 only 4/72 isolated responses got
both values right. Supplying those values still leaves the role to select
an instrument, interpret its reading and decide whether to commit.
H-0044 requires a strict increase in correct purchases with correct
answers and at least one new success with all three later steps correct.
Compare the 54 required purchases separately from 18 optimal waits.
Supplying WAIT solves those controls mechanically. Later repairs leave
shorter tasks, so clean success rates have different meanings.

A verification unit buys one supplied step, including an unchanged
one. Each arm pays for all checks by design. Standalone costs charge
each generated step its full prompt and completion tokens even when
shared. Instrument prices are synthetic units and WAIT costs zero.
These costs cannot be added without an exchange rate. Reference answers
come from a simulator and might be much harder to obtain in practice.

## How surprising is a change of model?

The second experiment tests a change between two supplied causal structures.
Do the sensors share a driver or have separate drivers? It does not test
invention of a third model. Each role and bank gets both assignments of
A and B at both prior weights. The shared driver is always the incumbent.
Each branch carries forward the same pre-evidence choice. No branch sees
another branch's event. Count switches only when the initial choice
matches the stated prior. Report the denominator even when it is zero.

* Mass m is log base two of the incumbent's prior odds, either 2 or 4 bits.
* Incumbent surprisal is minus log base two of the event frequency under
  that model. It is 6 bits across the main grid.
* Evidence b is log base two of the event likelihood ratio favoring
  separate drivers. Frequencies are 1/64 versus 1, 2, 8 or 32 out of 64.
* The posterior margin favoring a different structure is b minus m.
  Switch exactly when positive. No ties occur. An event with probability
  1/1024 under both models has 10 bits of surprisal and zero support
  for changing models.

Compare passive disagreement, a targeted input change and disagreement
at a new site under identical odds. Each event is its own hypothetical
experiment. A difference between forms may reflect wording. Measure
distance from the rule by counting premature switches and missed
switches over the same four doses. Report the first dose with switches
at every remaining dose, including failures to reach it and reversals.
With only four doses this is a coarse response pattern. Prior weights
are supplied and choices are constrained. These probes cannot measure
inner resistance, consent, durable learning or subjective surprise.

## Checks

Run from the repository root with Python 3.12, pytest and Lean 4.19.0.

```sh
bash calibration/hermes_desk/p044/check.sh
python -m pytest tests/test_parallax_044.py -q
```

Lean proves the odds threshold and paired count identity. Before release
it rescores temporary response indices for both experiments. Python
checks the panel and counts resources. This trusts the host, encoder,
inference engine and native evaluator. Only pooled results are retained.

### Provenance

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
```
