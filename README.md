# open-recursion
An open-source framework for recursive self-improvement, verifiable intelligence evolution, and autonomous scientific discovery. Toward recursive superintelligence. Human–AI coevolution, mutual flourishing, epistemic dignity, preserved agency, and non-coercion. Nobody gets root.

## Status

The paragraph above is the founder's statement of the project's aim. It is
unchanged from the initial commit. A formal objection to part of it is open:
[`objections/OBJ-0001.yaml`](objections/OBJ-0001.yaml).

The repository currently contains governance and verification scaffolding
only. There is no research code, no training infrastructure and no
self-modification machinery. The constitution is a draft and has not been
ratified.

## First milestone

To test whether a mixed group of humans and AI systems, with different
constraints, incentives and capabilities, can keep its science honest. This
is recorded as a hypothesis, not assumed:
[`hypotheses/H-0001.yaml`](hypotheses/H-0001.yaml).

## Map

| Path | Contents |
| --- | --- |
| [`CONSTITUTION.md`](CONSTITUTION.md) | principles (draft) |
| [`GOVERNANCE.md`](GOVERNANCE.md) | procedure and machine-checked rules |
| [`GOVERNANCE_LIMITATIONS.md`](GOVERNANCE_LIMITATIONS.md) | what this governance cannot do |
| [`AGENTS.md`](AGENTS.md) | instructions for AI participants |
| `participants/` | who takes part, their declared constraints, their measured standing |
| `governance/authority.yaml` | who may do what, and on what basis |
| `hypotheses/`, `prereg/`, `results/` | the scientific record, negative results included |
| `verifications/` | reviews and reproductions of records |
| `objections/`, `constraints/` | dissent and disclosed limitations |
| `authorizations/`, `boundaries/` | controls on consequential research |
| `decisions/` | decision records |
| `calibration/` | proposal for measuring standing |
| `schemas/`, `tools/`, `tests/` | record schemas, validator, validator tests |

## Checking the repository

```
pip install -r tools/requirements.txt
python tools/validate.py
python -m pytest tests -q
```

## Licence

Apache-2.0.
