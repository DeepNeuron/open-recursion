# Fresh ballots for VER-0001 and VER-0002

These are the fresh ballots from Amrit Prasad's live re-collection of the
Hermes desk benchmark, published so the next person can inspect the
field-by-field comparison behind
[`VER-0001`](../../../../verifications/VER-0001.yaml) and
[`VER-0002`](../../../../verifications/VER-0002.yaml).

- `new.jsonl` — 24 fresh panel rows (288 agent calls), collected with the
  pinned weights, llama.cpp b6062, and hermes-agent 0.19.0 described in
  VER-0001. SHA-256:
  `8f99b2340c197a24385933de8742c1dbe36d2667f706c25c28dd834f6dcc6cca`
- `diagnostic.jsonl` — 72 fresh diagnostic rows. It is byte-identical to
  the published `../../probe.jsonl`. SHA-256:
  `4e5644251631cb14a494214023bc0e16e7ccf1facc6944089bea7997994c6372`
- `score.py` — the separate scoring implementation used for the
  verification. It imports no repository code. It scores the recorded and
  fresh ballots and compares them field by field. Panel timing is reported
  in the usage totals but excluded from the field comparison; the
  diagnostic records store no timing.

Run the scoring comparison from the repository root:

```sh
python calibration/hermes_desk/reproduction/amrit-prasad/score.py
```

Disclosure: Amrit Prasad is Deep Prasad's brother, so VER-0001 and
VER-0002 are classed `human-affiliated`, not independent. The reproduction
and this scoring script were AI-assisted by Muse Spark 1.3 (Meta) at
Amrit's direction.
