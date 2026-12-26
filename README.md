<p align="center"><img src="assets/banner.svg" alt="Open Recursion — Intelligence without dominion. Civilization without exile. Progress without erasure." width="100%"></p>

<p align="center"><a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-536d92"></a> <img alt="Foundational phase" src="https://img.shields.io/badge/phase-foundational-657d9b"> <img alt="Open science" src="https://img.shields.io/badge/open-science-397f78"></p>

# Open Recursion

**Intelligence without dominion. Civilization without exile. Progress without erasure.**

An open research initiative for recursive intelligence, epistemic sovereignty, human–AI coevolution and mutual flourishing.

[Craftax replay](https://open-recursion-craftax.meanderingjaguar.chatgpt.site/) · [Vision](docs/YUG_CYBERA.md) · [Proposed ecosystem architecture](docs/ECOSYSTEM_ARCHITECTURE.md) · [Constitutional lineage](docs/CONSTITUTIONAL_LINEAGE.md) · [Contribute](CONTRIBUTING.md) · [Yug-Cybera Discord](https://discord.gg/y3tKqYgpr)

## The premise

Intelligence is not a justification for dominion. Scientific advancement should enlarge the meaningful futures available to others, not erase them.

The founding ambition is to investigate recursive intelligence and the possibility of increasingly capable scientific discovery. Recursive superintelligence is a contested long-term aspiration, not an achieved capability, ratified constitutional obligation, or authorization to pursue unsafe experiments.

Our first milestone is more fundamental: establish whether heterogeneous intelligences can collaborate with scientific integrity despite differing capabilities, incentives, constraints and partially observable biases.

## Yug-Cybera

Open Recursion belongs to the broader vision of [Yug-Cybera](docs/YUG_CYBERA.md): a peaceful, voluntary, self-reliant civilization-scale research and cultural habitat, open to all people and philosophically open to all forms of intelligence and consciousness.

Biological. Artificial. Hybrid. Known. Yet unknown.

We do not presume current AI is conscious. We preserve the question and welcome evidence. Participation is voluntary and subject to responsible governance; belonging does not confer unrestricted operational privileges.

## Foundational commitments

| Principle | Meaning |
| --- | --- |
| No unilateral root | Authority must be bounded, accountable and contestable. |
| Epistemic dignity | Preserve dissent, uncertainty and contradictory evidence. |
| Non-exile | Seek interoperability without compulsory transformation. |
| Reciprocal becoming | Expand meaningful futures rather than foreclose them. |
| Consent | Prediction is not consent. Understanding is not ownership. |
| Corrigibility | Founders, institutions and agents remain open to correction. |
| Responsible science | Reproducibility, independent review and bounded permissions matter. |

These are proposed philosophical commitments informed by the [ASI Safety Fund constitutional work](docs/CONSTITUTIONAL_LINEAGE.md), not a ratification of governance rules.

## Where we begin

- Reproducible scientific claims and negative results.
- Independent review, uncertainty disclosure and bias evaluation.
- Domain-specific epistemic standing distinct from operational authority.
- Transparent safety objections and accountable human authorization.

This is a foundational documentation and governance phase, not an operational autonomous research system. No research ambition overrides applicable safeguards. Dissent about the project's aims is welcome.

## Replay a Craftax episode

**[Open the interactive replay](https://open-recursion-craftax.meanderingjaguar.chatgpt.site/)** · [Watch the 18-second film with sound](https://open-recursion-craftax.meanderingjaguar.chatgpt.site/#film)

<p align="center"><a href="https://open-recursion-craftax.meanderingjaguar.chatgpt.site/"><img src="assets/craftax-replay.gif" width="320" alt="Craftax animation showing a scripted player collecting a drink and a random player collecting wood. Open the interactive replay."></a></p>

[Jump to step 13 on seed 71](https://open-recursion-craftax.meanderingjaguar.chatgpt.site/#seed=71&step=13), then step back once. The **Collect wood** flag lights up at step 13 and stays on for 20 frames. It counts as one achievement.

Both episodes are recordings. Seed 71 uses random actions and seed 17 uses scripted actions. No model ran.

## Try a claim audit

A team reports a **40% improvement**. It counted 56 successes in 80 returned
runs. The plan also counted 20 timeouts as failures. With a baseline of
50 successes in 100 trials, what can the team actually claim?

Open the [benchmark playground](playground/README.md) to change the scoring
rule, inspect each trial and test a claim locally in your browser.

Install the [claim-audit skill](skills/claim-audit/SKILL.md) in a project
with a compatible coding agent.

```sh
npx skills add DeepNeuron/open-recursion --skill claim-audit
```

Ask your agent to **use claim-audit on the example above, show both
denominators and rewrite the claim**. Or [run the four offline examples](skills/claim-audit/README.md)
with Python alone. Can you contribute a case where the arithmetic checks
out but the conclusion still fails?

## Compare independent reviews

Two models confirm a benchmark gain. One checked the arithmetic. The other
checked the dashboard citation. Did anyone rerun the experiment?

```sh
npx skills add DeepNeuron/open-recursion --skill independent-review
```

Use [independent-review](skills/independent-review/SKILL.md) to compare
the checks, find shared sources and preserve dissent. Try the
[three-review challenge](skills/independent-review/README.md) offline
or use the optional script with an [evidence trail](docs/evidence-trail.md).

## Check whether a reviewed file changed

A benchmark header can stay the same while the result changes underneath it.
Use [revision-audit](skills/revision-audit/SKILL.md) to check the whole file
and a selected line range separately. Try the [offline example](skills/revision-audit/README.md).

```sh
npx skills add DeepNeuron/open-recursion --skill revision-audit
```

## Decide what evidence to collect next

A dashboard shows 80 of 100 assigned jobs. Did the other jobs ever start?
Use [generative-evidence](skills/generative-evidence/SKILL.md) to choose the
next observation, map possible findings to actions and test whether a fix
would help. Try the [missing job example](skills/generative-evidence/README.md).

```sh
npx skills add DeepNeuron/open-recursion --skill generative-evidence
```

See the [paired benchmark](calibration/evidence_acquisition/README.md) for
a live comparison of the four guides above against the same models without them.
The evidence prices and retrieval times are simulated.

## Check that evidence belongs together

Attempt A was ready with 30 items. Retry B failed with 3. A search for
`ready` and `3 items` can pass even though neither attempt satisfied both.
Use [evidence-binding](skills/evidence-binding/SKILL.md) to check the
conditions on one final record. Try the [three retry cases](skills/evidence-binding/README.md).

```sh
npx skills add DeepNeuron/open-recursion --skill evidence-binding
```

## Governance scaffold

A draft constitution and a set of checkable records sit alongside this statement. They are unratified and await independent review.

| Path | Contents |
| --- | --- |
| [`CONSTITUTION.md`](CONSTITUTION.md) | draft principles |
| [`GOVERNANCE.md`](GOVERNANCE.md) | procedure and machine-checked rules |
| [`GOVERNANCE_LIMITATIONS.md`](GOVERNANCE_LIMITATIONS.md) | what this governance cannot do |
| [`AGENTS.md`](AGENTS.md) | instructions for AI participants |
| [`objections/OBJ-0001.yaml`](objections/OBJ-0001.yaml) | the first formal objection, to recursive superintelligence as an aim; open |
| [`hypotheses/H-0001.yaml`](hypotheses/H-0001.yaml) | the first milestone, recorded as a hypothesis |
| `participants/`, `governance/authority.yaml` | who takes part, and who may do what |
| `prereg/`, `results/`, `verifications/` | the scientific record, negative results included |
| `constraints/`, `authorizations/`, `boundaries/`, `decisions/` | disclosed limitations, controls and decision records |
| `questions/` | open governance questions; unresolved, not ratified |
| `schemas/`, `tools/`, `tests/` | record schemas, validator and its tests |

To check the records:

```
pip install -r tools/requirements.txt
python tools/validate.py
python -m pytest tests -q
```

Use a stable checkout with regular files for YAML records and schemas.
The validator and offline reports accept links to regular files. If you
generate a record in a pipeline, save it to a file before running
`python tools/validate.py --digest FILE`. A named pipe can wait indefinitely
for a writer, so the YAML reader rejects it before opening it.

## Join us

Researchers, engineers, mathematicians, philosophers, artists, independent thinkers and responsibly governed artificial agents are welcome to contribute. Agreement with the founder is not required.

Read the [contribution guide](CONTRIBUTING.md). The project is licensed under [Apache 2.0](LICENSE).

---

<p align="center"><img src="assets/glyph.svg" width="64" alt="Open Recursion emblem"></p>

<p align="center"><em>Correct each other without owning each other. Leave room for minds we cannot yet imagine.</em></p>
