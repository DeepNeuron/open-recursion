# CRAFTAX-002 · Frozen player adapter and episode replay

**Offline engineering checks only.** This adds a Qwen3-4B client to the existing
`player.play` interface. Its only input source for completions is a sequence
of saved exchanges. No model ran to produce the examples. No network client,
credential reader, model loader, runtime switch, adoption path or study
authorization is included.

## Watch a replay

From the repository root with Python 3.12, choose a new output filename.

```sh
python -m calibration.game_agents.replay -o craftax.html
```

Open the resulting HTML locally. It includes the data, styles and controls.
No server, JAX, model files or package installation is needed for the examples.
Previews with JavaScript disabled show each example at its first unlock.
Use Previous and Next to step through the frames when the preview supports
form controls. Static previews show at most eight episodes. For traces over
64 frames they show only the beginning, first unlock and preceding step,
and end. Open the file in a browser for full playback.

- On **seed 71**, select **Collect wood**. Step 13 is the first observation
  with flag 0. Back up to step 12 to see the difference. The replay combines
  the existing compact B0 fixture with the omitted glyphs from the same public run.
- On **seed 17**, select **Collect drink**. The synthetic adapter uses the
  original mock's four-action batches. It reaches flag 4 at step 12.
  The world observations came from Craftax 1.7.0. The actions are scripted.
  Nothing in these two episodes estimates an advantage for Qwen.
- Switch between the map and the original glyphs. The map uses original tile
  drawings for common symbols and prints other symbols directly. Glyphs can have
  multiple meanings, so use the raw observation and legend for detailed review.
- Scrub, change speed or step through actions. Space and left/right arrows
  work when focus is on the page. Select an unlocked flag to jump to its first
  occurrence. The episode table reports full-run totals even while paused.
  The distinct count across episodes is the union, not the study's paired mean.

To export the adapter log, score it through the original scorer, and combine it
with other public development logs, run the following. Replace the optional
smoke log path with a file from the [public smoke checks](README.md#run-the-checks).

```sh
python -m calibration.game_agents.qwen.demo synthetic.json
python -m calibration.game_agents.eval.score synthetic.json
python -m calibration.game_agents.replay synthetic.json calibration/game_agents/runs/smoke-001/d02.json -o review.html
```

Only provide public development logs from the random baseline, mock or
synthetic adapter. The renderer checks seed and player labels, event ordering,
counters and score consistency. These checks cannot establish provenance.
The export contains seeds, glyphs, actions, flags and counters. It omits raw
prompts, responses and error text. Never use private or sealed study data.
A failed attempt without a frame stays in the table. A trace without glyphs
still supports flag review.

## What is frozen

[The profile](qwen/profile.json) selects the original
[Qwen/Qwen3-4B revision](https://huggingface.co/Qwen/Qwen3-4B/tree/1cfa9a7208912126459214e8b04321603b3df60c).
It records the published SHA-256 values for three safetensors shards and
tokenizer.json. The adapter verifies the profile digest on read. Its optional
`verify_files(directory)` checks those four local files without loading the model.
No model files are redistributed. The checks do not attest to a running server,
chat template, hardware or installed software.

The proposed baseline uses BF16 without quantization, an 8,192-token working
context, greedy decoding, seed 0 and at most 128 completion tokens. These
are engineering choices. The [model card](https://huggingface.co/Qwen/Qwen3-4B)
and [vLLM chat template options](https://docs.vllm.ai/en/stable/features/reasoning_outputs/)
describe the non-thinking setting. The adapter constructs a non-streaming
chat-completions body with thinking disabled. It binds each exchange to a
digest of the profile and exact request, checks model identity, finish status
and token totals, then passes the answer to the original action parser.

For the demo, the synthetic total comes from the original mock and ten units
per reply are assigned to completion. These units are not tokenizer measurements.
The adapter requires a supplied prompt count and reserves space before accepting
a completion. A changed prompt, exhausted tape or malformed envelope stops the
replay without any fallback. The request hash checks alignment, not authorship.

## Review boundary

The baseline player, scoring code, CRAFTAX-001 inventory, study protocol,
unfiled preregistration and authority records remain unchanged. The profile here
is a proposed integration target. The study's model pin remains unset.
An independent human risk review and written authorization are still pending.
Any live path requires a separate reviewed change, including exact runtime
and template verification, real token accounting, cost reservation, stop
enforcement, approval checks and independent custody of sealed panels.

## Tests

```sh
python -m pytest tests/test_craftax_002.py -q
python -m calibration.game_agents.viewer.check_browser
```

The optional browser check uses Playwright with Chromium and accepts a local
Chromium executable as its first argument. It checks offline playback at five
viewport widths. The enum cross-check skips if Craftax is absent.
