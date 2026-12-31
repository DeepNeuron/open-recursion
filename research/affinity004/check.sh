#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
lean --version
lean -DwarningAsError=true Inverse.lean > "$tmp/axioms"
if grep -q 'sorryAx' "$tmp/axioms"; then exit 1; fi
cmp axioms.txt "$tmp/axioms"
for job in audit decisions; do
  python "$job.py" > "$tmp/$job"
  cmp "$job.json" "$tmp/$job"
done
echo "Affinity IV proof reports, four inverse comparisons and decision audit passed"
