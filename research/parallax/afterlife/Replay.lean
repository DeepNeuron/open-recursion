import Routes

open Afterlife

/-- Structural prediction from fixed points. No scoring across worlds. -/
def main : IO Unit := do
  let idx := List.range 6
  for n in [0:46656] do
    let r := idx.map (fun i => n / 6^(5-i) % 6)
    let code := String.join (r.map toString)
    let k := r.eraseDups.length
    let h := (idx.filter (fun i => r[i]! == i)).length
    IO.println s!"{code} {k} {h} {96 + 16*h}"
  for p in [0:2] do
    for i in [0:16] do
      let fits := i % 4 == 2 - p
      let inv := (i%2 == i/8) && (i/2%2 == i/4%2)
      let misses := (i/4%2 != 1-p).toNat + (i/8 != p).toNat
      IO.println s!"{p} {i} {fits.toNat} {inv.toNat} {misses}"
  for i in idx do
    for p in [0:2] do
      for c in [0:9] do
        let n := if c == 0 then 16 else 8
        IO.println s!"{i} {p} {c} {n} {n/2}"
  for i in idx do
    for q in idx do
      for p in [0:2] do
        for v in [0:4] do
          let hit := compareBits (p == 1) (v ≥ 2) (v%2 == 1)
          let ones := if i == q then 4 * hit.toNat else 2
          IO.println s!"{i} {q} {p} {v} 4 {ones}"
