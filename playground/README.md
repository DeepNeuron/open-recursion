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

## Evidence challenge

Open [evidence.html](evidence.html) from the checkout or visit
<http://127.0.0.1:8000/evidence.html> with the server above running.
For a public static host, serve this directory as-is. Link directly to
`evidence.html` to let readers try the challenge before opening the calculator.

1. Inspect the review notes and count the documented reruns.
2. Try a second execution. Toggle **Dashboard** and **Scoring plan** to
   see which trials contribute to each denominator. Use **Edit the counts**
   to experiment with the original timeout case.

Round one combines the two reviews in the synthetic [shared run](../skills/independent-review/examples/shared-run.json)
with the [timeout example](../skills/claim-audit/examples/rates.json).
The third record, an audit, is deliberately withheld during the question.
Round two invents a separate run with the same scorer. Squares show totals
grouped by outcome, not event order. These are teaching cases. No inputs
are submitted or stored. The answers ship with the page.

Run `python -m pytest tests/test_benchmark_playground.py -q` with Node
installed to check both rounds against the arithmetic helper.

<!-- provenance: author=codex-gpt-6, model_version=GPT-6 (Codex), requested_by=deep-prasad, date=2026-12-26, limitation_origin=unknown -->

## Public records

[Project PARALLAX](parallax/README.md) traces four UAP retrieval claims
through public documents. Open [the graph](parallax/index.html) from a
checkout or visit <http://127.0.0.1:8000/parallax/> using the local
server above. This separate Open NHI project uses attributed public records
and leaves independence unresolved.
