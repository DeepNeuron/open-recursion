#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
lean --version | grep -F 'version 4.19.0,'
export LEAN_PATH="$build"
for name in Wisdom Comparisons Relative Attacks Axioms Replay; do
  lean -DwarningAsError=true -o "$build/$name.olean" "$name.lean" | tee "$build/$name.log"
done
python - "$build/Axioms.log" <<'PY'
import re
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text().splitlines()
audited = set()
for line in lines:
    result = re.fullmatch(r"'Wisdom\.([\w.]+)' (?:does not depend on any axioms|depends on axioms: \[(.+)\])", line)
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
python worlds.py rows > "$build/python.rows"
cmp "$build/lean.rows" "$build/python.rows"
test "$(wc -l < "$build/lean.rows")" -eq 117649
python worlds.py | cmp counts.json -
echo 'Matched diagnosis and action support in 5,647,152 archive/log/budget combinations.'
python explain.py 020000 0000 0 > "$build/example"
test "$(grep -c ' | both | ' "$build/example")" -eq 8
grep -Fx "Required actions by case [[0, 1], [0, 1], [0, 1], [0, 1]]" "$build/example"
python explain.py 211100 0000 0 | grep -Fx 'Inconsistent archive'
