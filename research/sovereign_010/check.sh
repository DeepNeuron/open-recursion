#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean --version
lean research/sovereign_010/Independence.lean
python -m pytest -q tests/test_sovereign_010.py
