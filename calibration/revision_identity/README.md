# A path can change without a contradiction

[Issue 26](https://github.com/DeepNeuron/open-recursion/issues/26) · [Step 2](https://github.com/DeepNeuron/open-recursion/pull/370) · [PRE-8321](../../prereg/PRE-8321.yaml)

**Blind panel PASS. Field qualification remains open.** This experiment
does not change any binding rule or the existing result format.

A failed experiment can correctly record an earlier version of its replay
script. A subsequent fix can legitimately change that script. We compared
25 recorded entries in RES-3103, RES-6811 and RES-6812 with their later
files at 62706b06. Sixteen were unchanged. Nine entries across five paths
changed. Both observations of every path matched the corresponding Git
blob. Relabelling the nine later digests as claims about the earlier
revision produced nine conflicts and nine failed content checks.

## Two different checks

| Question | Procedure | Meaning |
| --- | --- | --- |
| Can the statements coexist? | Group by (repository, revision, literal path) | Different digests within one group contradict each other. Differences across revisions of the same path are changes. |
| Does a claim match the bytes? | Resolve a full commit and exact regular blob, then measure SHA-256 | A single uncontradicted claim can still be wrong. Unavailable evidence has its own outcome. |

A change says nothing about ancestry, which version came first or why the
bytes differ. Two revisions can be on different branches. A consistent
empty collection supplies zero evidence. No case folding, Unicode
normalization, dot-segment removal or path expansion occurs. The narrow
[contract](protocol.md) uses ASCII alphanumeric repository aliases.
The one registered local alias `deepneuron/openrecursion` denotes
DeepNeuron/open-recursion. It is assigned explicitly and never derived by
stripping characters. The local resolver assumes this repository. Other
aliases can be compared as statements but cannot establish content here.
A filename is never passed to the filesystem as a claim about a local path.

## Blind evaluation

A fresh-context GPT-6 agent received the contract, quotas and output format.
It composed the cases and labels without access to earlier fixtures or
target code, according to its [attestation](author.md). It supplied only
digests, sizes and an exposure declaration before evaluator freeze. No
other cases were substituted. The author and evaluator share a model
family and workspace. This separation depends on compliance with the task
instructions. It is neither institutional independence nor a human review.

| Panel | Cases | Agreement | Breakdown |
| --- | ---: | ---: | --- |
| PR-20 with the frozen validator | 64 | 64/64 | 16 conflicts, 32 clean, 16 schema exclusions |
| Revision-aware claims | 48 | 48/48 | 12 each of conflict, change, stable and invalid |

The first arm had 122 matching and 36 conflicting within-path pairs.
The second had 22 matching and 20 conflicting within-identity pairs plus
26 different-digest comparisons across revisions. Pairs overlap and are
not independent samples. The identity function agreed with every label
under entry reversal and duplication. The original PR-20 runner saw the
unmodified manifest cases, each in a temporary result with its own ID.
The SQL reference enumerated pairs without using the classifier's index.

All five faulty revision rules failed on valid blind cases.

| Rule defect | Wrong cases out of 36 eligible |
| --- | ---: |
| Omit revision | 12 |
| Omit repository | 4 |
| Omit path | 8 |
| Reject every repeated identity | 4 |
| Compare adjacent entries only | 11 |

[First run](first.json) includes every authored and computed answer and
the case IDs that detected each faulty rule. [Supplement](supplement.json)
adds an open-book comparison against the SQL reference on all 69,905
ordered lists of length zero through four over two values for each of
repository, revision, path and digest. There were 33,073 stable, 15,152
change and 21,680 conflict cases. This finite check has no invalid entries.
Historical controls and enumeration are excluded from blind denominators.

## Freeze order

1. [Preregister criteria and window](https://github.com/DeepNeuron/open-recursion/commit/0bdc2f592c13b6a204700fcbaa1a0ceb43d6d7ca). Blind authoring had been requested and could proceed concurrently.
2. [Freeze the classifier, reference, scorer and author hashes](https://github.com/DeepNeuron/open-recursion/commit/f38b720b7c8be25332d12d1cb04b1ba2e7096e88).
3. [Open the exact files and commit them before evaluation](https://github.com/DeepNeuron/open-recursion/commit/fb3e34bdd494d8199aca7a9fd3f0865a077808dd).
4. [Retain the first outcome](https://github.com/DeepNeuron/open-recursion/commit/fe69c06fe8163b49ee89d4a89a9b27d8a6859266).

The files are now public regression data. They cannot be reused as fresh
blind evidence. The author knew the public semantics and balance targets.
They did not have to discover the rule.

## Reproduce

Use Python 3.12 with tools/requirements.txt in a full Git clone containing
the pinned history. Run from the repository root.

```sh
python -m pytest -q tests/test_revision_identity.py
python -m calibration.revision_identity.score
python -m calibration.revision_identity.attack
python tools/verify_artifacts.py results/RES-8321.yaml --artifact-root .
python -m calibration.revision_identity.observe
```

The first two experiment modules compare outputs with the recorded files.
The observer without flags prints window status only. There is no scheduler.

## Prospective observation

The [fixed protocol](protocol.md) covers December 30, 2026 through January
28, 2027 UTC. After the window closes, fetch the canonical main branch in
a full clone. Record the observed origin/main tip and keep the first archive.

```sh
git fetch origin main:refs/remotes/origin/main
python -m calibration.revision_identity.observe --archive observation.json
```

Use a new output path. Review the archived tip, time and commit history
before relying on the result. The collector cannot detect an old remote
tracking ref, an unreported earlier run or a rewrite that preserves the
anchor. Only the pinned reader is run. The archive
identifies subsequent changes to validator or schema files. Manually
adjudicate exposed records and exclusions separately. Merged history omits
rejected submissions. A clean run cannot establish recall on that missing
population. No field result is included in RES-8321.
