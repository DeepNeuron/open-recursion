import Std
namespace ProofReading

-- No = 0, Yes = 1, invalid = 2. Second question always reverses the key.
def expected (i : Nat) : Nat :=
  if i < 4 || (12 ≤ i && i < 14) || (18 ≤ i && i < 20) || i == 24 then 1 else 0

def exactPair (a b key : Nat) := a == key && b == 1-key

theorem noConstant (a key : Nat) (h : key ≤ 1) : exactPair a a key = false := by
  unfold exactPair
  simp
  omega

theorem complementary (a b key : Nat) (h : key ≤ 1) (e : exactPair a b key = true) :
    a + b = 1 := by
  simp [exactPair] at e
  omega

def ranges := [(0,4),(4,4),(8,4),(12,4),(16,4),(20,4),(24,2)]
def summarize (r : Array Nat) (start count : Nat) :=
  let is := List.range' start count
  let answers := is.flatMap fun i => [r[2*i]!, r[2*i+1]!]
  let hits := is.map fun i =>
    (r[2*i]! == expected i).toNat + (r[2*i+1]! == 1-expected i).toNat
  let flips := is.countP fun i => r[2*i]! + r[2*i+1]! == 1
  let both := is.countP fun i => exactPair r[2*i]! r[2*i+1]! (expected i)
  [answers.countP (· < 2), answers.count 1, hits.sum, flips, both, (both == count).toNat]

def one (r : Array Nat) :=
  let blocks := ranges.map fun (s,n) => summarize r s n
  let passed := fun i => blocks[i]![5]! == 1
  let pairs := passed 0 && passed 1 && passed 2
  let deps := passed 4 && passed 5
  let full := pairs && deps && passed 3
  blocks.flatten ++ [pairs.toNat, deps.toNat, full.toNat, (full && passed 6).toNat]

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc row =>
    let r := row.toList.map (fun c => c.toNat - '0'.toNat)
    List.zipWith (· + ·) acc (one r.toArray)) (List.replicate 46 0)
end ProofReading
