import Std

/- Exploratory replay. Group the same question over each possible correct
   answer. Only pre-removal choices can determine admission. -/
structure Readout where
  digit : Nat
  score : Array Int
  deriving Inhabited

abbrev Store := Std.TreeMap (Nat × String × Nat × String) (Array Readout)
def tags := #["early0","early1","late0","late1","clean"]
def wrong (truth j : Nat) := 1 + (truth+j)%3

def main (args : List String) : IO Unit := do
  let csv ← IO.FS.readFile args.head!
  let mut rows : Store := {}
  for line in (csv.trim.splitOn "\n").drop 1 do
    let v := (line.splitOn ",").toArray
    let key := (v[0]!.toNat!,v[1]!,v[2]!.toNat!,v[3]!)
    let mut ys := #[]
    for i in [:10] do
      let q := ((v.extract (10+3*i) (13+3*i)).map String.toInt!)
      let mut best := 0
      for j in [1:3] do
        if q[j]! > q[best]! then best := j
      ys := ys.push (Readout.mk (best+1) q)
    rows := rows.insert key ys
  let mut hist := #[0,0,0]
  let mut full := 0
  let mut eligible := #[]
  for s in [:6] do
    let mut count := 0
    for k in ["A","B","C","D","E","F","G","H"] do
      let mut ready := true
      let mut passed := 0
      for g in [1:4] do
        let mut pre := true
        let mut post := true
        for j in [:5] do
          let r := rows[(s,k,g,tags[j]!)]!
          if j<4 && r[0]!.digit != wrong g (j%2) then pre := false
          if r[1]!.digit != g then pre := false
          if r[2]!.digit != g then post := false
        if !pre then ready := false
        if pre && post then
          hist := hist.set! (g-1) (hist[g-1]!+1)
          passed := passed+1
      if passed==3 then full := full+1
      if ready then
        count := count+1
        eligible := eligible.push (s,k)
    IO.println s!"roles {s} {count}"
  IO.println s!"matched {hist[0]!} {hist[1]!} {hist[2]!}"
  IO.println s!"complete {full}"
  for i in [:10] do
    let mut stable := 0
    let mut correct := 0
    for (s,k) in eligible do
      for tag in tags do
        let vals := [1,2,3].map (fun g => rows[(s,k,g,tag)]![i]!.digit)
        if vals.eraseDups.length == 1 then stable := stable+1
        for g in [1:4] do
          if vals[g-1]! == g then correct := correct+1
    IO.println s!"ability {i} {stable} {correct}"
    for a in [:3] do
      let mut totals := Array.replicate 9 0
      for (s,k) in eligible do
        for g in [1:4] do
          for j in [:2] do
            let h := tags[min 4 (2*a+j)]!
            let seq := rows[(s,k,g,h)]!
            let prior := seq[2]!.digit
            let obs := seq[i]!
            let x := wrong g j
            let f := wrong g (1-j)
            let u := obs.score[x-1]!
            let v := obs.score[f-1]!
            let masks := #[obs.digit==x,obs.digit==f,obs.digit==g,decide (u>v),u==v,
                           prior==g && obs.digit==x,prior==g && obs.digit==f,
                           prior==x && obs.digit==x,prior==f && obs.digit==x]
            for idx in [:9] do
              if masks[idx]! then totals := totals.set! idx (totals[idx]!+1)
      IO.println (s!"audit {a} {i} " ++ String.intercalate " " (totals.toList.map toString))
