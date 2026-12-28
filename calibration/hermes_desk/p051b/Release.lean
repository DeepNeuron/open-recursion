
namespace Scope

-- A matched witness rules out an unchanged local response vector.
theorem separated (u v : List Bool) (clean : u.all id = true)
    (fault : v.all id = false) : u ≠ v := by
  intro eq
  rw [eq, fault] at clean
  contradiction

-- Separate correct local answers plus a faithful AND gate are sufficient.
theorem faithful (s : Nat) (fs : List (Nat → Nat)) (xs : List Nat)
    (answers : List Bool) (globalYes : Bool)
    (exactSteps : answers = checks s fs xs)
    (aggregate : globalYes = answers.all id) :
    globalYes = true ↔ follows s fs xs := by
  rw [aggregate, exactSteps, conjunction]

-- Fair independent bits per distinct prompt. For one event, k required
-- bits leave 2^(10-k) assignments on a padded ten-bit space. Linearity
-- of expectation across the 144 pairs needs no independence across pairs.
def fairUnits (sizes : List (Nat × Nat)) : Nat :=
  (sizes.map fun (n,k) => n * 2^(10-k)).sum

theorem referenceCounts :
    fairUnits [(142,5),(2,4)] * 16 = 73*1024 ∧
    fairUnits [(125,7),(14,6),(5,5)] * 128 = 173*1024 ∧
    fairUnits [(125,8),(14,7),(5,6)] * 256 = 173*1024 := by decide

structure Cell where
  goodStep : Nat
  badStep : Nat
  clean : Nat
  invalid : Nat
  both : Nat
  yesClean : Nat
  yesBad : Nat
  globalPair : Nat
  hit : Nat
  matched : Nat
  strictHit : Nat
  reverseClean : Nat
  focus : Nat
  focusYes : Nat
  isolated : Nat
  jointProbe : Nat
  dissent : Nat
  maskReject : Nat
  deriving Inhabited

structure Counts where
  witness : Nat
  matched : Nat
  strictHit : Nat
  bothDomains : Nat
  copy : Nat
  masks : Nat
  singles : Nat

def overlap (a b both : Nat) : Bool :=
  a ≤ 12 && b ≤ 12 && both ≤ a && both ≤ b && a+b ≤ 12+both

-- A block contains twelve pairs. Each role supplies two pairs and one
-- verdict on the corresponding supplied mask. Bit 3 encodes step one.
def admissible (c : Cell) (i : Nat) (m : List Nat) : Bool :=
  let f := 1 + (i/3)%2
  let idx := 15 - (if f == 1 then 8 else 12) / 2^(i%3)
  let supplied := m[idx]!
  overlap c.clean c.invalid c.both &&
  overlap c.yesClean (12 - c.yesBad) c.globalPair &&
  overlap c.invalid c.yesBad c.hit &&
  overlap c.clean c.hit c.matched &&
  overlap c.both c.yesBad c.matched &&
  overlap c.matched c.yesClean c.strictHit &&
  overlap c.clean (12-c.yesClean) c.reverseClean &&
  overlap c.focus c.yesBad c.focusYes &&
  overlap c.focus c.isolated c.jointProbe &&
  c.strictHit + c.globalPair ≤ c.yesClean &&
  c.matched ≤ c.reverseClean + c.strictHit &&
  c.strictHit + c.reverseClean ≤ c.clean &&
  c.both ≤ c.isolated && c.isolated ≤ c.badStep &&
  c.hit ≤ c.dissent && c.dissent ≤ c.yesBad &&
  c.dissent ≤ c.badStep + (12*(8-f) - c.goodStep) &&
  c.maskReject ≤ c.hit && c.maskReject + 2*supplied ≤ 12 &&
  c.hit ≤ c.maskReject + 2*supplied &&
  4*c.clean + (4-f)*c.invalid ≤ c.goodStep && c.goodStep ≤ 12*(8-f) &&
  f*c.invalid ≤ c.badStep && c.badStep ≤ 12*f &&
  c.goodStep + c.badStep + 24 ≤ 96 + c.clean + c.invalid

def total (cs : List Cell) (p : Cell → Nat) := (cs.map p).sum

def coverage (cs : List Cell) (p : Cell → Nat) (n : Nat) : Bool :=
  n ≤ 6 && n ≤ total cs p && cs.all (fun c => p c ≤ 2*n)

def consistent (r : Counts) (cs : List Cell) (m : List Nat) : Bool :=
  cs.length == 12 && m.length == 16 && m.all (· ≤ 6) &&
  (List.range 12).all (fun i => admissible cs[i]! i m) &&
  coverage cs Cell.hit r.witness && coverage cs Cell.matched r.matched &&
  coverage cs Cell.strictHit r.strictHit && r.strictHit ≤ r.matched &&
  r.matched ≤ r.witness && r.bothDomains ≤ r.strictHit &&
  r.bothDomains ≤ total (cs.take 6) Cell.strictHit &&
  r.bothDomains ≤ total (cs.drop 6) Cell.strictHit &&
  r.bothDomains + r.strictHit ≤ total cs Cell.strictHit &&
  r.copy ≤ 6 && r.masks ≤ r.singles && r.singles ≤ m[15]! &&
  (m.take 15).all (fun n => r.masks + n ≤ 6) &&
  [7,11,13,14].all (fun i => r.singles + m[i]! ≤ 6) &&
  m[15]! ≤ r.masks + (m.take 15).sum &&
  m[15]! ≤ r.singles + m[7]! + m[11]! + m[13]! + m[14]!

def supported (cs : List Cell) : Bool := total cs Cell.hit > 0

end Scope
