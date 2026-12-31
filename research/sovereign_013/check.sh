#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean --version
lean -j1 research/sovereign_013/Principle.lean
lean -j1 research/sovereign_013/Orientation.lean
python -m pytest -q tests/test_sovereign_013*.py
