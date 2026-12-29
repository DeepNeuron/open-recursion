# Craftax • governed capability growth

**Proposed engineering scaffold · 25 December 2026**
Base [DeepNeuron/open-recursion at bbcb33f](https://github.com/DeepNeuron/open-recursion/tree/bbcb33f0a77d5475468a855b11e996c4545a97c5). Local checks only. No live model, authorization, adoption, private panel or empirical finding.

## Watch an episode

Run `python -m calibration.game_agents.replay -o craftax.html` from the
repository root and open the file locally. The [CRAFTAX-002 guide](CRAFTAX-002.md)
covers the frozen Qwen3-4B adapter, scripted exchanges, replay controls and
achievement dashboard. Live inference stays disabled.

## What works today

| Component | Boundary |
| --- | --- |
| Headless environment | Full Craftax 1.7.0, glyphs, no auto-reset, deterministic JAX key splitting. Floor 0 is the overworld. |
| Player | Uniform random B0 or a trusted offline mock. Only glyphs, allowed actions, the task and textual feedback enter a prompt. Logs include actions, responses, observed frames, errors and usage. Mock units are synthetic. |
| Scoring | Count each observed achievement index once. Sum step rewards and report the percentage of 226 separately. Terminal progress is retained. A crash before the first frame earns zero. |
| Proposals | A single inert, exclusive staging slot. The parent is g000. No application, invocation, training, networking client or active generation pointer. |
| Skills | Deterministic BM25, a test-only skill and a bounded interpreter. The curriculum chooses among development goals. Neither changes a running player. |
| Comparison | A paired bootstrap on ordered, complete logs. It reports a numerical decision, lost flags and failures. It cannot change a player or establish the authenticity of input logs. |

## Run the checks

Use a separate environment on Linux with Python 3.12, libseccomp.so.2 and CPU JAX. Run from the repository root. First JAX execution includes compilation. No provider credentials are required.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r tools/requirements.txt
pip install -r calibration/game_agents/requirements.txt
export JAX_PLATFORMS=cpu
python tools/validate.py --base origin/main
python -m pytest tests -q
python -m calibration.game_agents.eval.score calibration/game_agents/fixtures/wood.json
out=calibration/game_agents/runs/smoke-001
pin=d22df29198db9e7e7c57db4dd7d733b074b4c8d13788e5281134ac1517760649
python -m calibration.game_agents.smoke "$out" "$pin"
python tools/check_coverage.py "$out/roster.json" "$out/ledger.json" --roster-sha256 31bb224b3b3c7fcce3cb3545c2515159f2ed11f2c3549485c6ffccaa5b592c2b
```

Use a fresh output directory for each invocation. Without Craftax installed, the game integration test skips. Other tests exercise stored frames or synthetic inputs. The saved wood fixture removes glyph strings for compactness. The first true flag is index 0 on action 13. It stays set through step 32, giving one unique achievement. The coverage roster is for four public B0 episodes only. Replays and the separate mock are diagnostic checks.

The inventory pin covers the listed source, protocol and mock snapshot bytes. Keep a trusted copy outside the working tree. The smoke runner checks before initialization, before each public seed and on exit. This detects drift at those checks. It cannot secure an untrusted host or attest that an imported package matches its source. For study use, pin an independently reviewed read-only runtime image, dependency artifacts and model configuration. The [Craftax v1.7.0 source](https://github.com/MichaelTMatthews/Craftax/tree/d8499d3da008f21c8b67404aae72551c9b1d636a) is the upstream reference. Tests used the PyPI distribution.

## What stays disabled

The sandbox is for the reviewed demonstration fixture only. It accepts one function returning literal action names, optionally selected by a substring check on the observation. It interprets the permitted syntax without executing Python supplied by a candidate. A separate process denies file opens and sockets, limits CPU and memory and times out. If isolation fails, the fixture fails. Use external human review before executing any new proposal. Arbitrary Python harness execution is unsupported.

The hypothesis and ADR are proposals. The [PRE draft](drafts/PRE-0006.yaml) stays outside the preregistration directory because the consequential grant is absent. No authorization ID has been fabricated. No model pin or private seed commitment has been issued. The mock snapshot covers only the engineering baseline. It cannot stand in for the study player.

Before any live study, obtain an eligible independent human risk review and an unexpired authorization, then freeze the runtime, human approval process, protocol, caps, slot roster and sealed commitments. Require review of each exact diff before use. An adopted snapshot would require the old and new hashes, evidence digest, human identity, scope and date. Keep both snapshots. A regression should trigger human review of a return to the previous hash. This scaffold has no promotion or rollback command.

A custodian should retain two distinct salts of at least 32 random bytes and two disjoint ordered panels. Use gate.commitment for each and publish only their digests. Verify disjointness in custody before evaluation and use verify_reveal after lock. The development panel can inform debugging. A separate gate panel selects the candidate. The final panel is used once for reporting. Retire both panels after the study. Missing observations invalidate the comparison even when coverage records their absence. Store every failure, negative result and deviation.

The planned ablations and budgets are in [the proposal](eval/protocol.json). The current software does not dispatch them. A full study needs an independently operated runner with usage reservations, a wall-clock supervisor, durable append-only logs, separate access controls, external model pinning and grant checks. A passing test suite provides no such authority.

## Design references

[Voyager](https://github.com/MineDojo/Voyager) inspired the separation of skills, curriculum and feedback. The code here is original. Craftax is an optional dependency. [Roger Creus Castanyer's account](https://roger-creus.github.io/blog/astra-craftax-nethack/) motivates distinguishing a single win from average performance. See [B-0001](../../boundaries/B-0001.yaml), [ADR-0008](../../decisions/ADR-0008.yaml), [OBJ-0001](../../objections/OBJ-0001.yaml) and [the authority record](../../governance/authority.yaml).
