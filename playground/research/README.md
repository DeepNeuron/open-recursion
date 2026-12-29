# Open Recursion research playground

[Open the lab](https://open-recursion-lab.meanderingjaguar.chatgpt.site/) · [Shipping](https://open-recursion-lab.meanderingjaguar.chatgpt.site/#shipping) · [Boolean cube](https://open-recursion-lab.meanderingjaguar.chatgpt.site/#cube)

The site runs client-side. No login, live feed, model call or API key is needed.
Use the tabs or link to each experiment by its URL fragment. The link opens
the named experiment at its defaults. It does not transmit your selections.

## Rebuild from the repository root

Use Python 3.12 and an output path that does not exist. The builder uses the
standard library and the existing replay generator.

```sh
python -m playground.research.build /tmp/open-recursion-research
python -m http.server 8000 --bind 127.0.0.1 --directory /tmp/open-recursion-research
```

Visit http://127.0.0.1:8000/. Serve the output folder alone. The published
copy is a snapshot, so merging a change does not automatically redeploy it.
Use Node 20+ and pytest for the regression checks.

```sh
python -m pytest -q tests/test_research_playground.py tests/test_parallax_014.py tests/test_benchmark_playground.py
```

## What each comparison measures

- **Six feeds.** The animation isolates the metadata rule on the fictional
  [hidden-1 case](../../calibration/hermes_desk/p014/README.md). Hiding the
  source map makes two real origins appear to be four. The recorded agent
  screen failed its primary prediction. With faults and disclosed origins it
  got 12 of 24 right, versus 15 for majority and 17 for the metadata rule.
  Replay all 24 cases to compare the original controls. No trades are placed.
- **Shipping.** In the [Inspect adapter example](../../integrations/inspect_ai/README.md),
  changing a single test label reverses the ranking. The checkout answers
  stay fixed. The independent rule comes from the stated store policy.
  The original three-order example is credited to
  [XinchenHuang](https://github.com/agentskills/agentskills/discussions/740#discussioncomment-20785331).
- **Boolean cube.** The browser enumerates all 16 or 256 vertices and
  recomputes the largest mean squared half-difference and variance. The
  four-bit example expands the seventh witness in the
  [paper](https://github.com/DeepNeuron/open-recursion-lean/blob/549aa365a15ddcac7bc987d576363ce373aabbe4/research/contact-geometry/main.tex).
  Its centered drop is 128t⁴/(1+4t²)². Removing the shift preserves the
  arithmetic but breaks feasibility at nonzero t. The
  [Lean proof](https://github.com/DeepNeuron/open-recursion-lean/blob/549aa365a15ddcac7bc987d576363ce373aabbe4/research/contact-geometry/FourthOrder.lean)
  covers the eight-bit path. The linked Song–Yue notebook explores a
  hypothetical counterexample and proposed arguments. It settles neither direction.
- **Further labs.** The build includes the existing static benchmark,
  evidence challenge and PARALLAX viewer using the existing release allowlist.
  The Craftax replay remains a separate hosted site. No live council server is included.

## Provenance

OpenAI Codex (GPT-6) prepared the combined interface and checks at Deep Prasad’s
request on 2026-12-27. The Song–Yue notebook is the supplied MATH-011 visual
companion. The examples reuse the linked Open Recursion materials. These
author-run checks do not constitute an external reproduction.
