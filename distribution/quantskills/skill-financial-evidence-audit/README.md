# Financial evidence audit

**Six reports can reduce to two sources.** The included example drops one cached quote and one withdrawn quote, then groups the four remaining observations by venue. Three origins are required, so the result is `insufficient`. Another copy from either venue cannot close the gap.

Version 0.1.0 • Community submission candidate • Maintainer [DeepNeuron](https://github.com/DeepNeuron)

## Install and run

Extract the archive and open the `skill-financial-evidence-audit` directory. Python 3.10+ and the standard library are sufficient. No installation, network calls, or credentials are required for the CLI.

```sh
python3 scripts/audit.py examples/six-feeds.json
python3 scripts/audit.py examples/news.jsonl --events-as-of 2026-10-28T12:30:00Z
python3 -B -m unittest discover -s tests -v
```

Compare the [claim result](examples/six-feeds.expected.json) and [article inventory](examples/news.expected.json) with the output. Successful execution exits 0 even when evidence is deficient. Inspect the result field. Bad input exits 2.

For an agent, load [SKILL.md](SKILL.md) with the other files alongside it. If the client uses a skills directory, copy the entire folder there under the name `financial-evidence-audit`. Keep the original `skill-` prefix for QuantSkills registry validation. The interface is natural language with an optional local Python helper. Thin entry points in [agents](agents/) cover clients that use a separate loader. The five targets in the manifest describe portability. Client installations have not been tested individually.

**Example request**

> Use financial-evidence-audit on examples/six-feeds.json. Why do six positive reports fail the three-origin requirement? Which observation could change that conclusion?

## Two ways to inspect evidence

| Input | Output | Meaning |
| --- | --- | --- |
| [Claim snapshot](examples/six-feeds.json) | `threshold_met`, `insufficient`, or `review_conflict` | Checks freshness, availability, withdrawal, source aliases and contrary evidence for one claim. |
| [TradingAgents JSONL](examples/news.jsonl) | `metadata_only` or `no_article_metadata` | Locates articles and flags timestamp and URL issues. It cannot infer which article supports which claim. |

See the [input guide](references/contract.md) for parameters and assumptions and the [validation record](references/validation.md) for tests and limitations.

## Data sources and risk

Use local snapshots with documented origin labels and version times. The supplied examples are fictional. The design draws on [PARALLAX-014](https://github.com/DeepNeuron/open-recursion/tree/f9d98f7e100580cead06283ab19fba3ab102a261/calibration/hermes_desk/p014), [TradingAgents discussion #1825](https://github.com/TauricResearch/TradingAgents/discussions/1825) and [the proposed articleSources field](https://github.com/TauricResearch/TradingAgents/pull/1780). This standalone implementation ships no upstream code, model weights or feed data. Built with Codex at Deep Prasad’s request.

A false origin label or incomplete history can inflate apparent corroboration. Inspect the original records before relying on the result. This research software does not execute trades. It is not investment advice.

## QuantSkills submission status

The declaration uses the registry's required target namespace and proposed URL. No listing or organizational affiliation is implied. The package is a draft for maintainer review. The standalone code and documentation use [GPL-3.0-only](LICENSE). This choice applies only to this package.
