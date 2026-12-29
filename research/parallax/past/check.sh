#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
here=research/parallax/past
lean --version
lean -DwarningAsError=true "$here/Minimum.lean"
python -m pytest tests/test_minimum_past.py -q
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
python "$here/colored.py" > "$tmp"
diff -u "$here/colored.json" "$tmp"
