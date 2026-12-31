#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean --version
lean research/sovereign_011/Discovery.lean
python -m pytest -q tests/test_sovereign_011.py
