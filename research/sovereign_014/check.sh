#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lean --version
lean -j1 research/sovereign_014/Invariants.lean
python -m pytest -q tests/test_sovereign_014*.py
