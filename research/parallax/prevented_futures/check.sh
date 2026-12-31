#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Prevention Replay Attacks Axioms; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
python - "$build/Axioms.log" <<'PY'
import re
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text().splitlines()
audited = set()
for line in lines:
    result = re.fullmatch(r"'Prevention\.([\w.]+)' (?:does not depend on any axioms|depends on axioms: \[(.+)\])", line)
    if not result:
        raise SystemExit(line)
    if result[2] and set(result[2].split(", ")) - {"propext", "Quot.sound", "Classical.choice"}:
        raise SystemExit(line)
    audited.add(result[1].split(".")[-1])
declared = {name for src in Path(".").glob("*.lean")
            for name in re.findall(r"^theorem (\w+)", src.read_text(), re.M)}
if not declared or declared != audited:
    raise SystemExit(f"Audit mismatch: {declared ^ audited}")
print(f"Checked dependencies of {len(audited)} theorems.")
PY
lean --run Replay.lean > "$build/lean.rows"
python census.py rows > "$build/python.rows"
cmp "$build/lean.rows" "$build/python.rows"
test "$(wc -l < "$build/lean.rows")" -eq 117649
python census.py | cmp counts.json -
echo 'Matched all four minimum budgets for 117,649 archives. Reproduced counts.'
python - <<'PY'
from census import label, rows
from explain import inspect, intact_losses

losses = intact_losses()
if losses != {"prevented": 576, "safe_anyway": 576}:
    raise SystemExit(losses)
for archive, costs in rows():
    # At budget two inspect emits every retained reconstruction from budgets 0..2.
    support = [set(), set(), set()]
    for dropped, load, verdict, witness in inspect(archive, 2):
        support[len(dropped)].add(verdict)
    seen = set()
    for k, batch in enumerate(support):
        seen.update(batch)
        result = "ambiguous" if len(seen) > 1 else next(iter(seen), "inconsistent")
        if result != label(costs, k):
            raise SystemExit((archive, k, result, costs))
print("Matched all 352,947 joint explanations and the intact archive subset.")
PY
