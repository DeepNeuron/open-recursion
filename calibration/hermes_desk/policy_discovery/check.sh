#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=calibration/hermes_desk/policy_discovery
lean --version
lean "$d/Discovery.lean"
python -m pytest tests/test_policy_discovery.py -q
