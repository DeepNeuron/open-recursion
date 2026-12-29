# PARALLAX-022 · Mathematical structure discovery

[Hypothesis](../../../hypotheses/H-0022.yaml) · [Preregistration](../../../prereg/PRE-0021.yaml) · [Result](../../../results/RES-0018.yaml) · [360 calls](calls.jsonl) · [Lean proofs](Structure.lean)

**Two drafts got all eight readings right while violating a commuting square.**
The charts and scanner roles, both using Qwen3 0.6B, proposed the same
incorrect map on the native switch task. Lean verifies the failure in
`live_counterexample`. These are two observations from shared weights.

**H-0022 was refuted.** Generic review and symbolic feedback each scored
0/36 on the paired test. Feedback needed to beat review and succeed in
both mathematical families. The only paired success came before revision,
when quotes found the flags map twice under different state names.

## Try the counterexample

Build a standalone page from the repository root with Python 3.12.
The viewer and numerical replay use the standard library.

```sh
python -m calibration.hermes_desk.p022.view structure.html
python -m calibration.hermes_desk.p022.benchmark > scores.json
```

Open `structure.html`. On the initial switch example, toggle all four
R bits from 0101 to 1010. The structural failure disappears. The forecast
score stays at 8/8. Now flip the last detector reading. The valid map
scores 7/8. Both directions of the distinction matter.

Here is the first failed equation. Edge f takes fine state 0 at L to
state 0 at R, while its reduced operation flips a bit. The draft reads
0 at both ends. Moving first gives 0 and reading first gives 1.

All eight held-out paths start at L. Once the model has the initial L bit,
it predicts using only reduced edges. The R map is invisible to these
forecasts. Indeed, **every choice of the four R bits** gives the same
numbers with L held fixed. A direct calibration at R state 0 would reject
this particular draft. The ability to describe R is a separate testable
claim.

## What the agents searched

The apparatus, operations and hypothesis families are supplied. The agents
synthesize the maps as bit strings, with no menu of candidate answers.
They have no access to the hidden readings. This evaluates a bounded part
of structure discovery. It does not test invention of the categories,
discovery of a new physical mechanism or autonomous theorem proving.

- **Monoid homomorphisms.** A four-state preparation combines with another
  by a supplied table. Find a surjective binary readout preserving the
  unit, calibration and every product, so that h(x ⋆ y) = h(x) ⊙ h(y).
  Forecast eight triples by combining their projected bits. The synthetic
  detectors represent rotation parity, latched flags and flip parity.
- **Natural transformations.** Two functors from the free category on
  parallel arrows f,g from L to R and a return arrow r from R to L
  describe fine and reduced instrument transitions. At L and R choose
  surjective four-to-two maps. For every generator e from i to j require
  ηⱼ(F(e)(x)) = G(e)(ηᵢ(x)). Forecast the two paths f,r,g and g,r,f,r
  starting at each of four L states. Lean proves the equation for all
  composable paths, including identities.

The simulated detectors are hand-specified for these finite models. The
designer knew the keys. Measurements are exact, the triples were selected
for varied readings, and the fault is a deliberate one-bit perturbation.
No real physical apparatus was measured.

### Finite ground truth

Native strings list the outputs for states 0 through 3, L first on diagrams.
The other presentation renames states by 2031 on L or the monoid and 1302
on R. Scores convert answers back to physical coordinates before transfer.

| Problem | System | All calibrated solutions in native labels |
| --- | --- | --- |
| rotor | Quarter turns, parity | 0101 |
| flags | Inclusive OR on two flags | 0101 |
| spins | Two independent binary flips | 0110 |
| fork | Underconstrained flip detector | 0101, 0110 |
| jam | Quarter turns projected to OR | None |
| cycle | Two forward transports and a return | 0110 / 1100 |
| relay | Two independent toggles and return | 0011 / 1100 |
| switch | Direct path, shifted path and return | 0101 / 1010 |
| split | Ambiguous instrument calibration | 0011 / 0110 or 0101 / 0101 |
| clash | Same fine edge with conflicting reduced edges | None |

An exhaustive search scores 36/36 paired recoveries by construction.
It checks every assignment and withholds a unique answer on all controls.
Its unique solutions predict 48/48 clean readings and 42/48 with the
fault. This is a solvability check with full enumeration.

## Live protocol and results

Each of six roles saw ten cases in two labelings. A forced initial map
was followed by two separate calls sharing that draft. One asked for
review. The other supplied the first failed public constraint or confirmed
that all constraints held, without checking uniqueness. Both revisions
could submit a map or declare NONE or MANY. Neither saw the other's
answer. The checker during inference was Python. Lean independently
checked the emitted mathematical certificates after inference.

Each of the 36 primary role–case pairs requires a valid map and all
eight clean forecasts in both presentations. A single presentation is
one of 72 attempts. Each map is executed on the reduced system. These
are tool-computed forecasts. Missing maps earn zero bit credit.
The draft is descriptive because it could not abstain.

| Stage | Monoids / 18 pairs | Diagrams / 18 pairs | Valid / 72 | Perfect vectors / 72 | Clean bits / 576 | Fault bits / 576 | No map / 72 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Draft | 1 | 0 | 12 | 14 | 310 | 312 | 0 |
| Review | 0 | 0 | 5 | 5 | 164 | 162 | 32 |
| Feedback | 0 | 0 | 4 | 4 | 142 | 142 | 34 |

Of 12 valid drafts on the unique tasks, review discarded seven and
feedback discarded eight. Neither repaired any of the 60 invalid drafts.
The four feedback successes were all the renamed relay. Each role that
succeeded there also returned 10101010 on native relay, where it failed.
The higher draft bit total on faulty sensors is possible because some
incorrect forecasts happen to match the flipped reading.

| Role | Local model | Valid drafts / 12 | Review / 12 | Feedback / 12 |
| --- | --- | ---: | ---: | ---: |
| quotes | Qwen2.5 0.5B | 4 | 2 | 1 |
| charts | Qwen3 0.6B | 2 | 0 | 0 |
| momentum | SmolLM2 360M | 1 | 1 | 1 |
| tape | Qwen2.5 0.5B | 2 | 1 | 1 |
| scanner | Qwen3 0.6B | 2 | 0 | 0 |
| alerts | SmolLM2 360M | 1 | 1 | 1 |

| Control | Required | Correct review / 12 | Correct feedback / 12 |
| --- | --- | ---: | ---: |
| fork | MANY | 4 | 4 |
| jam | NONE | 3 | 3 |
| split | MANY | 4 | 4 |
| clash | NONE | 1 | 0 |

Returning any one valid map on an ambiguous problem fails the control.
None of these results establishes a general effect of checking. Model
weights repeat, the output grammar changes after the draft, the
counterexample is limited to one violation and only two labelings
were tested.

## Verify with Lean

Use Lean 4.19.0 and Std. The [certificate checker](certificate.py)
regenerates the finite section from the registered tables, solutions and
synthetic readings, rejects stale text and runs Lean with warnings as
errors. Run the following from the repository root.

```sh
python -m calibration.hermes_desk.p022.certificate --lean /path/to/lean
python -m pytest tests/test_parallax_022.py -q
```

The direct Lean test requires Lean on PATH, otherwise pytest marks it
skipped. The explicit certificate command above requires the pinned
executable and fails if it is unavailable.

- `descends` proves the factorization criterion proposed in
  [PARALLAX-021](../p021/README.md). A readout on reachable transcripts
  exists precisely when indistinguishable inputs agree on the target.
- `hom_transfer` and `path_transfer` extend local constraints to
  arbitrary lists and paths. The latter uses typed composable paths,
  identity and associativity laws and functorial composition.
- `encode`, `complete`, `pair_complete`, `hom_exact` and `diagram_exact`
  connect all functions to finite filtering. Kernel reduction checks
  both monoid laws, all 20 solution lists, six clean vectors and
  disagreement with six deliberately faulty ones. Changing the claimed
  native rotor solution to 0111 was rejected locally.
- Lean checks the propositions expressed in the file. The table
  translation, inference log, Python implementation and physical
  applicability remain outside that proof. The two false-positive
  examples at the end were added for diagnosis.

## Fresh inference

Follow the [parent setup](../README.md#repeat-local-inference). Use ports
17501–17503, a new output filename and the pinned local files. The recorded
run consumed 81,852 prompt and 2,103 completion tokens across 360 calls.
Summed request time was 201.040 seconds under concurrent CPU load.
The log binds role, task, model and message plus grammar digest. Its
file hash and source hashes appear in the result record.

```sh
timeout 1200 /tmp/desk-env/bin/python -m calibration.hermes_desk.p022.collect "$SERVER" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p022.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Author-run evaluation. Pending independent reproduction.
```
