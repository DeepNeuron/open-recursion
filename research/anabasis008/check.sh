#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python audit.py > "$tmp/report.json"
cmp report.json "$tmp/report.json"
cp Escape.lean Dynamics.lean Bridge.lean ../anabasis007/Humility.lean "$tmp/"
python - <<'PY' > "$tmp/Replay.lean"
from audit import pinned
import experiment as ex

seed = pinned("seed")
plan = pinned("forecast")
print("import Bridge\nopen Escape Escape.Cmd")
for form, item in zip(("X","Y"),plan["selected"],strict=True):
    coef = ",".join(map(str,item["coeff"]))
    print(f"example : {form} = ⟨{coef}⟩ := rfl")
    bits = " ".join(str(item["effect"][x]) for x in "ABC")
    print(f"example : active {form} {bits} := by unfold active sample isBit; decide")
rows = seed["left"] + seed["right"]
print("example (f : Form) (a b c : Int) : sample f a b c ↔")
conditions = []
for i in [0,1,2,3,5,15]:
    x,u,v,r,s,_ = rows[i]
    conditions.append(f"value f {u} {v} - value f {r} {s} = {x.lower()}")
print(" ∧\n".join(conditions)+" := by rfl")
for cmd,u,v,r,s,moved in rows:
    if moved != 1:
        raise ValueError("unexpected stall")
    z = f"decode ({u},{v})"
    print(f"example : 1 < ({z}).1 ∧ 1 < ({z}).2 ∧ "
          f"advance ({z}) {cmd.lower()} = decode ({r},{s}) := by decide")
for (x,y),(u,v) in zip(ex.STARTS,seed["initial"],strict=True):
    print(f"example : decode ({u},{v}) = ({x},{y}) := by decide")
PY
for t in coefficients identify noAffine found cover viaSpend viaKeep invert forecast \
         observable noScalar safe fork escape; do
    echo "#print axioms Escape.$t" >> "$tmp/Replay.lean"
done
(
  cd "$tmp"
  export LEAN_PATH=.
  lean --version
  for mod in Escape Humility Dynamics Bridge; do
    lean -DwarningAsError=true -o "$mod.olean" "$mod.lean"
  done
  lean -DwarningAsError=true Replay.lean | tee axioms
  if grep -q sorryAx axioms; then exit 1; fi
)
if [[ $# == 1 ]]; then
    python -B project.py "$1" > "$tmp/projection.json"
    cmp projection.json "$tmp/projection.json"
    echo "LeanDuet agrees"
fi
