#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean calibration/epistemic_canary/Canary.lean
python -m pytest tests/test_epistemic_canary.py -q
python -m calibration.epistemic_canary.replay
