# Benchmark playground

Can an apparent 40% gain become 12% without changing a single success?
Try the **Timeouts** case and switch between **Exclude** and **Fail**.
In **Missing data**, check how many of the 24 missing outcomes would have
to be successes to reach the headline. Copy the challenge to test a model
before sharing the result.

Open [index.html](index.html) in a browser from your local checkout. Keep
the files in this directory together. No packages, account, network or API
key are needed. GitHub displays the source of the HTML file. To serve it
locally instead, run this command from the repository root and visit
<http://127.0.0.1:8000/> in your browser.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory playground
```

The cases are synthetic and use two groups of equal planned size (1–200)
with a fully observed baseline. Each square represents one trial. The
control and unit examples separate relative gain from percentage points.
Excluding flagged trials changes the population. Only use this interpretation
if it matches the plan. Missing outcomes allow several possible results.
The verdict checks an exact integer claim before display rounding. It
cannot establish causality, independent replication or source authenticity.

The browser scorer is a small implementation of this subset of
[claim-audit](../skills/claim-audit/README.md). With Node.js and the
repository test dependencies installed, run
`python -m pytest tests/test_benchmark_playground.py -q` to compare its
results against the Python checker and exercise the presets.
