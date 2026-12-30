#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python panel.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
python -c 'import panel, oracle; print(oracle.check(panel.comparisons()), "classification rows checked")'
lean --version
lean -DwarningAsError=true Shared.lean
