#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/policy_evidence
lean --version
lean "$d/Policy.lean"
python "$d/benchmark.py" audit
python -m pytest -q tests/test_policy_evidence.py
