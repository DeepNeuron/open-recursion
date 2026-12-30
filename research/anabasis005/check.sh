#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python audit.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
cp State.lean "$tmp/Audit.lean"
# Connect the mathematical model to the actual forecast cells and seed records.
python - <<'PY' >> "$tmp/Audit.lean"
import json
from pathlib import Path

machine = json.loads(Path("forecast.json").read_bytes())["model"]["machine"]
data = json.loads(Path("seed.json").read_bytes())
print("""
open Invention Invention.Cmd
def simulate (o t : Bool → Cmd → Bool) (s : Bool) : List Cmd → List Bool
  | [] => []
  | x :: xs => o s x :: simulate o t (t s x) xs
""")

def bit(b):
    return {"0": "false", "1": "true"}[str(b)]

for s, row in enumerate(machine):
    for x, (d, t) in zip("abc", row, strict=True):
        print(f"example : (out {bit(s)} {x}, step {bit(s)} {x}) = ({bit(d)}, {bit(t)}) := rfl")
print("theorem fromSeed (o t : Bool → Cmd → Bool)")
for w, y in data.items():
    word = "[" + ",".join(w.lower()) + "]"
    bits = "[" + ",".join(map(bit, y)) + "]"
    print(f"    (_h{w} : simulate o t false {word} = {bits})")
print("    : o = out ∧ t = step := by")
print("  simp only [simulate, List.cons.injEq, and_true] at *")
print("  apply identified")
for terms in (["_h"+x+"A.1" for x in "ABC"],
              ["_hB"+x+".2" for x in "ABC"],
              ["_h"+x+"C.2" for x in "ABC"],
              ["_hB"+x+"C.2.2" for x in "ABC"]):
    print("  · intro x")
    print("    cases x")
    for term in terms:
        print("    · exact " + term)
for w, y in data.items():
    word = "[" + ",".join(w.lower()) + "]"
    bits = "[" + ",".join(map(bit, y)) + "]"
    print(f"example : simulate out step false {word} = {bits} := by decide")

PY
for name in identified futures minimal twins noWindow grid update refinement viaLeft viaRight fromSeed; do
    echo "#print axioms $name" >> "$tmp/Audit.lean"
done
lean --version
lean -DwarningAsError=true "$tmp/Audit.lean" | tee "$tmp/axioms"
if grep -q sorryAx "$tmp/axioms"; then exit 1; fi
if [[ $# == 1 ]]; then
    python -B project.py "$1" > "$tmp/projection.json"
    cmp projection.json "$tmp/projection.json"
    echo "LeanDuet agrees"
fi
