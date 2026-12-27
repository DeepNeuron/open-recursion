# Validation record

Local checks on 27 December 2026 used Python 3.12.16.

## Repeat the bundled tests

From the package root, run the following commands.

```sh
python3 -B -m unittest discover -s tests -v
python3 scripts/audit.py examples/six-feeds.json | diff - examples/six-feeds.expected.json
python3 scripts/audit.py examples/news.jsonl --events-as-of 2026-10-28T12:30:00Z | diff - examples/news.expected.json
```

The 21 tests cover timing boundaries, invalid inputs, shared releases, disagreement, repeated observations, missing article data, evidence paths and CLI behavior. The six-feed fixture is an original, timestamped illustration of the hidden-source example. The dates and times are synthetic.

## Additional local comparisons

| Check | Outcome | Scope |
| --- | --- | --- |
| [QuantSkills registry](https://github.com/quantskills/registry/tree/d825aa58d855da20020c56a3af2d3e36b3fb829d) | Healthy in enforce mode | Declaration 2.1.0 and repository health. No registry submission or endorsement. |
| [PARALLAX-014](https://github.com/DeepNeuron/open-recursion/tree/f9d98f7e100580cead06283ab19fba3ab102a261/calibration/hermes_desk/p014) | 96 of 96 matching count comparisons | 24 cases × original or faulty × visible or masked links. The 96 comparisons reuse 24 cases. |
| [TradingAgents PR head](https://github.com/TauricResearch/TradingAgents/pull/1780) | 23 rows across 14 pages with article metadata, two news completions without metadata | Scripted local JSONL under Node 24.24.0 using a node:test adapter and uuid 13.0.2. No native Bun, live providers, live models or full build. |

For the PARALLAX comparison, the replay supplied the price predicate, declared routes and receipt types. Valid receipts were direct or delayed. Cached and withdrawn observations were excluded. For each condition we checked whether at least three supporting origins survived, comparing this Boolean with the original metadata rule. The skill also asks for review when there is opposing evidence. The comparison covers the count threshold only. It does not validate origin authenticity, forecast accuracy or profitability.

To repeat that comparison, put a clean checkout of the pinned Open Recursion revision on the Python path and run the optional test below from this package. It imports that checkout's benchmark code, so use a trusted local copy. No upstream checkout is needed for the standard test suite.

```sh
PYTHONPATH=/path/to/open-recursion python3 -B -m tests.compare_parallax
```

To repeat the registry check, use a separate checkout of the pinned registry with its development dependencies. From the parent directory of this package run

```sh
python3 /path/to/registry/scripts/validate_skill.py skill-financial-evidence-audit --contract-mode enforce --json
```
