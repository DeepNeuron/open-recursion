#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean --version
lean -DwarningAsError=true Panel.lean
cp Transport.lean "$tmp/Audit.lean"
for name in paths_iff_loops maximal_core commute translated_iff today_iff adds_iff \
            one_iff_adds writes_iff hidden some_survives anchor_survives all_today \
            all_separates strongest_consequence; do
    echo "#print axioms Transport.$name" >> "$tmp/Audit.lean"
done
lean -DwarningAsError=true "$tmp/Audit.lean" | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
python transport.py > "$tmp/report.json"
cmp "$tmp/report.json" report.json
python - <<'PY'
import audit, transport
routes = transport.loops(transport.read_panel())
expected = audit.audit()
for mode in transport.MODES:
    claims = transport.predicates(transport.partition(routes, mode))
    if claims != expected[mode]:
        raise SystemExit("disagreement: " + mode)
    print(mode, len(claims))
PY
if [[ $# == 1 ]]; then
    python -B extract.py "$1" > "$tmp/projection.json"
    cmp "$tmp/projection.json" projection.json
    echo "Fresh LeanDuet projection agrees"
fi
