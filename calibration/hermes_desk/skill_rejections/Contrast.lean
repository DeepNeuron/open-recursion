import Std

/- Replay aggregate comparisons from the verified transcript. Every plain
   winner is correct on an admitted key, so loser sets are comparable. -/
structure Answer where
  mask : String
  rank : String
  deriving Inhabited

def oldLabel (g : Nat) (h : String) : Char :=
  "1234".toList[(g + (h.toList.getLast!).toNat - '0'.toNat)%4]!

def main (args : List String) : IO Unit := do
  let text ← IO.FS.readFile args.head!
  let mut rows : Std.TreeMap (Nat × String × Nat × String) Answer := {}
  let mut admitted : Std.TreeSet (Nat × String) := {}
  for line in text.trim.splitOn "\n" do
    match line.splitOn " " with
    | ["r",s,k,g,h,m,_,r,_] => rows := rows.insert (s.toNat!,k,g.toNat!,h) ⟨m,r⟩
    | ["g",s,k,"1"] => admitted := admitted.insert (s.toNat!,k)
    | _ => pure ()
  let mut hist := Array.replicate 6 0
  let mut totals := Array.replicate 8 0
  let mut trans := Array.replicate 8 0
  for k in ["J","K","L","M"] do
    let ids := (List.range 6).filter (fun s => admitted.contains (s,k))
    for g in [1:5] do
      for h in ["early0","early1","early2","late0","late1","late2","clean"] do
        if ids.length == 6 then
          let m := (ids.map fun s => rows[(s,k,g,h)]!.mask).eraseDups.length
          hist := hist.set! (m-1) (hist[m-1]!+1)
        for s in ids do
          let a := rows[(s,k,g,h)]!
          if h != "clean" && a.rank != "-" then
            let stale := oldLabel g h
            let before := a.mask.toList[1]! == stale
            let after := a.rank.toList.head! == stale
            let i := (if h.startsWith "early" then 0 else 4) + 2*(!before).toNat + (!after).toNat
            trans := trans.set! i (trans[i]!+1)
          for t in ids do
            if s ≥ t then continue
            let b := rows[(t,k,g,h)]!
            let j := if s%3 == t%3 then 4 else 0
            let ok := a.rank != "-" && b.rank != "-"
            let flags := #[true,a.mask != b.mask,ok,ok && a.rank != b.rank]
            for i in [:4] do
              totals := totals.set! (j+i) (totals[j+i]!+flags[i]!.toNat)
  let showNums := fun (a : Array Nat) => String.intercalate " " (a.toList.map toString)
  IO.println ("shared " ++ showNums hist)
  for i in [:2] do
    IO.println (s!"pairs {i} " ++ showNums (totals.extract (4*i) (4*i+4)))
  IO.println ("shift early " ++ showNums (trans.extract 0 4))
  IO.println ("shift late " ++ showNums (trans.extract 4 8))
