# One path, two revisions

**PRE-8320 · Protocol PASS · Blind authorship unmet · Qualification not established**

The ARTIFACT rule compares entries within one result. It correctly flagged
all nine differences when we paired historical statements with measurements
of the same paths at a later revision. All nine historical statements also
match the bytes from the executions they describe. A literal path alone
does not identify an artifact across time.

## What the experiment exercised

| Evidence | Eligible results | Matching pairs | Conflicting pairs | Results flagged | Misses | False flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged history | 150 | 0 | 0 | 0 | 0 | 0 |
| Recorded plus measured | 149 | 1,856 | 9 | 3 | 0 | 0 |
| Withheld synthetic | 48 | 100 | 31 | 16 | 0 | 0 |

History has **zero natural comparison opportunities**. The second row is
constructed from observations of real files. We remeasured all 1,865
entries at commit `62706b06`, covering 1,381 distinct paths. The original
result RES-6815 had no artifacts. The original records stayed untouched. Pairs
within a result share data and are not independent trials.

The synthetic draw contained 64 manifests. All 16 conflicts were caught
and all 32 eligible clean controls stayed clean. Eight missing and eight
malformed digests produced SCHEMA findings and were excluded from the
classifier denominator. The 31 conflicting pairs yielded 16 findings.
Classification is by result, not by pair.

The real and synthetic mixed panels both made ordinary validation exit 1
and replay fail its compatibility leg, as required. The planted catch
still passed. Reusing the 16 schema controls alone produced ordinary exit
1 and replay exit 0. An identical error in both versions can coexist with
a successful diagnostic. CI must continue to run ordinary validation.
The experiment also checked the pinned workflow command, ordered binding
findings, structured exposure, CLI reports and input inventories.

## Adversarial controls

Every in-memory substitute ran through the pinned validator. Counts are
misclassified eligible synthetic results, not the number of test assertions.

| Fault | Errors | Fault | Errors |
| --- | ---: | --- | ---: |
| Never flag | 16 | Case folding | 2 |
| Flag every duplicate | 16 | Trim whitespace | 4 |
| Adjacent only | 13 | Share history across results | 4 |
| First two entries only | 16 | First eight digest characters only | 16 |

The test suite also corrupts labels, removes a record, changes verdicts
and perturbs a denominator. It reconstructs the draw and independently
recounts pairs by multiplicity. All eight specified mutants were detected.
This finite set cannot establish correctness for arbitrary rules.

## Follow-up outside the preregistration

[trace.py](trace.py) checks the original execution bytes and the later
measurement for each difference. This analysis does not change any score.

| Result | Entries | Earlier revision | Interpretation |
| --- | ---: | --- | --- |
| RES-3103 | 1 | [a913fab7](https://github.com/DeepNeuron/open-recursion/commit/a913fab71a904ab954274db8ef136160dd0ea2db) | Failed run before correction of the scale factor |
| RES-6811 | 4 | [6e94c288](https://github.com/DeepNeuron/open-recursion/commit/6e94c288e8a9b34ade66c142d3c088d46862e944) | Subsequently retracted |
| RES-6812 | 4 | Same execution | Failure recorded at c02d7e33 with the earlier revision explicitly named |

The last two rows reuse four paths. Nine observations cover five distinct
paths. Preserve the originals. If a future application combines snapshots,
include the revision before interpreting different digests as an error.

## Freeze order and limits

1. [Hypothesis and protocol](https://github.com/DeepNeuron/open-recursion/commit/4be0296c787f345641a07f5eba1e74b404366c70)
2. [Scorer](https://github.com/DeepNeuron/open-recursion/commit/28d8eb58fac76212d566316403d4ddf9f15d1cd3)
3. [Fallback generator](https://github.com/DeepNeuron/open-recursion/commit/15379300036d870b71e7ef68c7a194e93736dbe9)
4. [One seed, inputs and labels locked before scoring](https://github.com/DeepNeuron/open-recursion/commit/21b893c8bc604593f88a8b059e6286fd8c9a01dc)

The exact draw was withheld from the frozen scorer and candidate until
evaluation. The same implementation-aware model wrote the generator and
scorer after reviewing #53. The generator never calls the candidate. That
separation does not satisfy the blind-author condition in [issue 26](https://github.com/DeepNeuron/open-recursion/issues/26).
The published cases are now regression material. A new blind panel must
be authored without reading these cases, this runner or candidate code.
No prospective or adjudicated field rate was measured. All authority and
binding behavior remain unchanged.

## Reproduce

Use a full Git clone containing the pinned commit and its history, Python
3.12 and the dependencies in tools/requirements.txt. From the repository root run

```sh
python -m pytest tests/test_shadowrule_step2.py -q
python calibration/shadowrule/score.py
python calibration/shadowrule/trace.py
```

The scorer reads the original Git blobs, validates temporary copies and
compares its complete output to [first.json](first.json). An optional
new output filename records a separate run with exclusive creation.
See [protocol.md](protocol.md) for the rules and [lock.json](lock.json)
for the exact seed and digests.
