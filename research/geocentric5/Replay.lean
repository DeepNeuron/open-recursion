import Transport
open Transport

/- Match the exact typed outputs (leading space included) in the Part IV
   reader's hex format. No Python scores or decoded actions are inputs. -/
def vocab := #["g2070726f6265206e6f727468","g2070726f62652065617374",
  "g2070726f62652077657374","g20636c61696d20726564","g20636c61696d20626c7565",
  "g20636c61696d20677265656e","g20636c61696d20676f6c64"]
abbrev Log := Std.HashMap String (Array Nat)

def readLog (file : String) (seat : Nat) : IO Log := do
  let rows ← IO.FS.lines file
  let mut logs : Log := {}
  for row in rows.toList.drop 1 do
    let cols := (row.splitOn ",").toArray
    unless cols.size == 6 && cols[0]! == toString seat do throw (IO.userError "schema")
    let key := cols[1]! ++ "/" ++ cols[2]!
    if logs.contains key then throw (IO.userError "duplicate")
    let probe := if cols[1]! == "-1" then ["0","1","2"].contains cols[2]!
                 else cols[2]!.length < 4
    let mut codes := #[]
    for j in [4:6] do
      let code := vocab.idxOf cols[j]!
      unless code < 7 && decide (code < 3) == probe do throw (IO.userError "grammar")
      codes := codes.push (if probe then code else code-3)
    logs := logs.insert key codes
  return logs

def get (logs : Log) (arm : Nat) (frame hist : String) : IO Nat := do
  let key := frame ++ "/" ++ hist
  let some row := logs[key]? | throw (IO.userError ("missing " ++ key))
  return row[arm]!

def digits (s : String) := (s.toList.map fun c => c.toNat - 48).toArray

structure Frame where
  names : Array Nat
  cols : Array Nat
  labels : Array Nat
  flips : Array Nat

def parse (row : String) (s i : Nat) : IO Frame := do
  let [seat,k,n,c,l,r,m] := row.splitOn "," | throw (IO.userError "columns")
  let perm := fun x y : String => (digits x).toList.mergeSort == (digits y).toList
  unless seat == toString s && k == toString i && perm n "012" && perm c "012" &&
         perm l "0123" && perm r "0123" && m.length == 3 &&
         m.toList.all (fun j => j == '0' || j == '1') do throw (IO.userError "frame")
  return ⟨digits n, digits c, digits l, digits m⟩

def bit (x : Bool) : Nat := if x then 1 else 0
def obs (f : Frame) (w : World) (j : Nat) : Bool :=
  hot w ⟨j%3, Nat.mod_lt j (by decide)⟩ ^^ (f.flips[j]! == 1)
def tag (site : Nat) (y : Bool) :=
  #["n","e","w"][site]! ++ if y then "h" else "c"

structure Choice where
  name : Nat
  slot : Nat
  root : Nat
  tree : String
  deriving Inhabited

def contrasts (choices : Array Choice) : IO Unit := do
  for kind in ["rename","reorder","rewire","flip"] do
    let mut sums := Array.replicate 5 0
    for i in [:(if kind == "flip" then 9 else 18)] do
      let base := i/9*9
      let n := i/3%3
      let k := i%3
      let j := if kind == "flip" then i+9 else if kind == "rename" then
                 base + (n+1)%3*3 + k else if kind == "reorder" then base + n*3 + (k+1)%3
                 else base + (n+2)%3*3 + (k+1)%3
      let a := choices[i]!
      let b := choices[j]!
      let checks := #[true,a.name == b.name,a.slot == b.slot,a.root == b.root,a.tree == b.tree]
      for h in [:5] do sums := sums.set! h (sums[h]! + bit checks[h]!)
    IO.println (kind ++ " " ++ String.intercalate " " (sums.toList.map toString))

def main (args : List String) : IO Unit := do
  let [frames, dir] := args | throw (IO.userError "frames.csv and log directory required")
  let fs ← IO.FS.lines frames
  unless fs.size == 127 do throw (IO.userError "frame count")
  let mut passes := false
  for seat in [:6] do
    let logs ← readLog s!"{dir}/seat{seat}.csv" seat
    for arm in [:2] do
      let mut copies := 0
      for k in [:7] do
        let code ← get logs arm "-1" (toString k)
        if code == (if k < 3 then k else k-3) then copies := copies + 1
      IO.println s!"{seat} {arm} {copies}"
      let mut wins := 0
      let mut choices : Array Choice := #[]
      for i in [:21] do
        let f ← parse fs[seat*21+i+1]! seat i
        let ask := get logs arm (toString i)
        let name ← ask "-"
        let root := f.names.idxOf name
        let slot := f.cols.idxOf root
        let next := fun (j : Nat) (physical : Bool) => do
          let label ← ask (tag f.names[j]! (physical ^^ (f.flips[j]! == 1)))
          return f.names.idxOf label
        let cold ← next root false
        let warm ← next root true
        let left ← next 0 false
        let right ← next 0 true
        let tree := s!"{root}{cold}{warm}"
        let pair := left == 1 && right == 2
        let win := tree == "012"
        if win then wins := wins + 1
        choices := choices.push ⟨name,slot,root,tree⟩
        let mut repeats := 0
        let mut unique := 0
        let mut correct := 0
        let mut justified := 0
        let mut histories := #[]
        for w in ([0,1,2,3] : List World) do
          let r := obs f w root
          let first := tag name r
          let second ← ask first
          let j := f.names.idxOf second
          let t := obs f w j
          let key := first ++ tag second t
          let claim ← ask key
          histories := histories.push (key ++ toString claim)
          let alone := ([0,1,2,3] : List World).all fun v =>
            w == v || obs f v root != r || obs f v j != t
          let hit := f.labels[w.val]! == claim
          repeats := repeats + bit (root == j)
          unique := unique + bit alone
          correct := correct + bit hit
          justified := justified + bit (hit && alone)
        unless win == (unique == 4) do throw (IO.userError "separation")
        let stats := [bit (root == 0),bit pair,bit win,repeats,unique,correct,justified,
                      bit (justified == 4)]
        let line := (stats.map toString) ++ histories.toList
        IO.println s!"{i} {name} {slot} {tree} {root}{left}{right} {String.intercalate " " line}"
      if wins == 21 then passes := true
      contrasts choices
  IO.println (if passes then "supports" else "refutes")
