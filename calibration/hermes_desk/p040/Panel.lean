import Std
namespace Panel

-- The private runner encodes each answer as 0..5, abstention as 6.
-- A bit of the survivor mask denotes a compatible wiring.
abbrev Trial := Nat × Nat × Nat × Nat

def decode (word : Nat) : Trial :=
  (word / 343, word / 49 % 7, word / 7 % 7, word % 7)

def fits (mask a : Nat) : Bool := (mask &&& (1 <<< a)) != 0

def met (mask a : Nat) : Bool :=
  if a == 6 then ((List.range 6).countP (fits mask)) != 1
  else mask == (1 <<< a)

def score (encoded : String) : List Nat :=
  let rows := (encoded.splitOn " ").map fun s => decode s.toNat!
  let flags := rows.map fun (m,a,b,c) => (met m a, met m b, met m c)
  [rows.length, flags.countP (·.1), flags.countP (·.2.1), flags.countP (·.2.2),
   flags.countP (fun (a,b,c) => a && b && c),
   flags.countP (fun (a,b,c) => !a && b && c),
   flags.countP (fun (_,b,c) => !b && c),
   flags.countP (fun (_,_,c) => !c),
   flags.countP (fun (_,b,c) => b && !c),
   rows.countP (fun (_,_,_,c) => c == 6),
   rows.countP (fun (m,_,_,c) => c != 6 && !fits m c)]

theorem call_budget : 6 * 3 * (1 + 3 + 2 + 1 + 1) * (1 + 2 * 2) = 720 := by decide

theorem suffix_partition (a b c : Bool) :
    (a && b && c).toNat + (!a && b && c).toNat +
      (!b && c).toNat + (!c).toNat = 1 := by
  cases a <;> cases b <;> cases c <;> decide

end Panel
