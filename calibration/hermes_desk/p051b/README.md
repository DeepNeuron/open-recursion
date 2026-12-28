# PARALLAX-051B · Local Competence vs Global Judgment

[Hypothesis](../../../hypotheses/H-7751.yaml) · [Preregistration](../../../prereg/PRE-7751.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Local.lean)

In [050B](../p050b/README.md), a reviewer sometimes named the first
wrong step but accepted the whole path in a separate request. Always
guessing step one could account for a correct location. Here the same
role has to classify every displayed transition correctly.

## A worked pair

Start at 0. Add 1 modulo 4, take the remainder modulo 2, then add 1
modulo 4 twice. Both paths finish at 3.

| Proposed chain | First | Second | Third | Fourth | Whole |
|---|---|---|---|---|---|
| 0 → 1 → 1 → 2 → 3 | Yes | Yes | Yes | Yes | Yes |
| 0 → 3 → 1 → 2 → 3 | No | Yes | Yes | Yes | No |

The second step is correct on the second path because 3 mod 2 is 1.
Each step uses the input actually printed on the path. Correcting the
earlier error silently would change the question. In other trials two
incorrect transitions compensate, and both must be rejected locally.

## What would count?

A **witness** requires the same role to give the exact four local
answers for an invalid path and say Yes to the full chain in a separate
request. A **matched witness** also requires four correct answers for
the valid twin. A **strict witness** further requires accepting that
twin as a whole. Only the first criterion decides the existence claim.
A lucky response pattern can qualify. We also count roles with strict
witnesses in both the arrow and counter domains.

Six roles share three frozen models. For each role we cross two
domains, two mechanisms and three first-error positions. Every block
has two rule sets crossed with two paths. Each rule set yields a
matched pair. The whole-path prompts are identical to 050B and all
responses are collected fresh.

| Request | Calls | Purpose |
|---|---:|---|
| Single transition | 445 | Reuse an identical local prompt once per role across 1,152 step occurrences |
| Full chain | 288 | Judge all four steps together |
| One designated step with full chain visible | 288 | Test the first fault and its valid counterpart at the same position |
| Supplied step judgments | 96 | Ask about every possible four-bit vector, including all Yes |
| Copy the supplied label | 12 | Check both response symbols |

All 1,129 requests use fresh contexts. No response is fed into another
prompt. The designated position is provided for both members of the
pair. Passing that probe alone does not require checking all four
steps. The supplied vectors are fixed controls, independent of the
answers to the individual steps. They test how the role handles
explicit evidence. The prompts differ, so a disagreement cannot
establish that a model internally computed and then ignored a result.

## Checks

From the repository root with Python 3.12 and Lean 4.19.0 run

```sh
bash calibration/hermes_desk/p051b/check.sh
python -m pytest tests/test_parallax_051b.py -q
```

Lean proves that a path follows its rules exactly when all transition
checks pass. It proves that a witness disagrees with the conjunction
of its own local replies. The private recount checks 239 counts from
anonymous encoded responses and tables before disposal. Python checks
the pairing, construction, roster and rendering. Lean does not verify
English semantics or authenticate the source of the responses.
