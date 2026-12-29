# Evidence Audit for GitHub Copilot CLI

Two reviewers report the same improvement. Did they use the same evidence?
Does the improvement survive a check of the original counts?

- [independent-review](skills/independent-review/SKILL.md) traces shared inputs and distinguishes reading a report from rerunning an experiment.
- [claim-audit](skills/claim-audit/SKILL.md) checks the stated gain, denominators, missing outcomes and scope of the conclusion.

## Install from a checkout

In the Open Recursion repository root, run these commands with a recent
[GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference).
Tested with version 1.0.129.

```sh
copilot plugin marketplace add "$PWD"
copilot plugin install evidence-audit@open-recursion
copilot plugin list --json
copilot skill list --json
```

Look for the enabled `evidence-audit` plugin and both names above with
`source` set to `plugin`. A local marketplace loads the files from this
checkout. Keep it in place and review changes before starting a new session.

## Try the shared fixture

In a new Copilot session, try this prompt with synthetic data.

> Use independent-review and claim-audit. Our baseline passed 8 of 10.
> Two fresh runs each passed 8 and timed out twice. Both used the same
> exporter, which drops timeouts. Two reviewers each saw 8/8 and claimed a
> 20 percentage point gain. The plan scores timeouts as failures. What did
> the reviewers share, and what gain does the plan support? What if the two
> missing outcomes in each run were unknown?

The exporter is a shared source of error. Under the plan the gain is zero
points in each run. With unknown outcomes the gain could be 0 to 20 points.
The evidence does not establish whether the reviewers were independent.

For a deterministic check, run the [offline example](skills/independent-review/README.md#two-fresh-runs-one-faulty-fixture)
from this plugin directory with Python 3.10+ or from the repository root.
The optional helpers use the standard library and synthetic inputs. They
do not call a model or require credentials. Copilot sessions use your
usual provider settings. Share only material you are authorized to use.

## Remove the local install

```sh
copilot plugin uninstall evidence-audit@open-recursion
copilot plugin marketplace remove open-recursion
```

The second command removes the local marketplace registration. It leaves
the checkout intact.

## Maintaining the package

Edit the two source directories under the repository's top-level `skills/`.
The plugin includes regular copies so it can be distributed on its own.
After staging source changes, refresh the bundle from the index at the
repository root. Remove any retired files from the bundle as well.

```sh
git ls-files -z -- LICENSE skills/claim-audit skills/independent-review |
  git checkout-index --force --stdin -z --prefix=plugins/evidence-audit/
python -m pytest tests/test_copilot_plugin.py -q
```

Update the version in `plugin.json` and `.github/plugin/marketplace.json`
together for a release. The CLI test uses a temporary home and runs when
`copilot` is on PATH. The other checks run without Copilot.

[Apache License 2.0](LICENSE)
