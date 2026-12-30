#!/usr/bin/env bash
# A separate replication. Keep new observations even on mismatch.
set -euo pipefail
out="${1:?Supply a fresh absolute output path}"
[[ "$out" = /* && ! -e "$out" ]] || { echo "Expected an unused absolute path"; exit 2; }
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gcc -std=c11 -O2 -Wall -Wextra -Werror -fno-fast-math -frounding-math meter.c -lm -o "$tmp/meter"
python experiment.py seed "$tmp/meter" "$out"
cmp forecast.json "$out/forecast.json"
python experiment.py holdout "$tmp/meter" "$out"
cmp observed.json "$out/observed.json"
echo "Fresh run agrees. Outputs retained at $out"
