#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python audit.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
cp Imagination.lean "$tmp/Replay.lean"
python - <<'PY' >> "$tmp/Replay.lean"
import json
from pathlib import Path

data = json.loads(Path("forecast.json").read_text())
print("open Imagination Imagination.Cmd")
print("example : (plan true true).map (fun t => t.1 ++ [t.2]) = [")
rows = []
for word, (base, alt) in data["predictions"].items():
    if len(word) != 6 or set(word) - set("ABC"):
        raise ValueError("unexpected word")
    rows.append("  [" + ",".join(word.lower()) + "]")
print(",\n".join(rows) + "] := by decide")
print("""
def predict (s : Bool) : Word → List Bool
  | [] => []
  | x :: xs => out s x :: predict (step s x) xs
""")
for word, (base, alt) in data["predictions"].items():
    literal = "[" + ",".join(word.lower()) + "]"
    bits = "[" + ",".join({"0":"false","1":"true"}[d] for d in base) + "]"
    if base[:-1] != alt[:-1] or {base[-1],alt[-1]} != {"0","1"}:
        raise ValueError("expected precisely the last bit to differ")
    print(f"example : predict false {literal} = {bits} := by decide")
PY
for t in explore sufficient isolate survives necessary enough count optimal; do
    echo "#print axioms Imagination.$t" >> "$tmp/Replay.lean"
done
lean --version
lean -DwarningAsError=true "$tmp/Replay.lean" | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
