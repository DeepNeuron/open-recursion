#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean --version
lean research/sovereign_012/Invention.lean
python -m pytest -q tests/test_sovereign_012.py
