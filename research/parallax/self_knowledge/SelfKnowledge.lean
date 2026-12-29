import Std
namespace SelfKnowledge

abbrev W := Bool × Bool × Bool
def up : W → Bool
  | (x,y,z) => x || (y && z)

def critical (w : W) : W :=
  let (x,y,z) := w
  (up w && !up (false,y,z), up w && !up (x,false,z), up w && !up (x,y,false))

def zero : W := (false,false,false)
def backup : W := (false,true,true)
def main : W := (true,false,false)
def both : W := (true,true,true)

-- Truth tables in increasing order of 4x+2y+z.
def localBit : W → Bool
  | (false,y,z) => y || z
  | (true,y,z) => !y && !z

def remoteBit : W → Bool
  | (false,y,z) => !y && z
  | (true,y,z) => !(y && z)

def decode (live s t : Bool) : W :=
  if !live then zero else if t then main else if s then backup else zero

theorem pooling (w : W) :
    decode (up w) (localBit w) (remoteBit w) = critical w := by
  rcases w with ⟨x,y,z⟩
  cases x <;> cases y <;> cases z <;> decide

theorem reciprocal (a b : W) :
    (decode (up a) (localBit a) (remoteBit a),
     decode (up b) (localBit b) (remoteBit b)) = (critical a, critical b) := by
  rw [pooling, pooling]

-- Any single bit fails. All three rows are live and have different signatures.
theorem noOneBit (signal : W → Bool) (readout : Bool → Bool → W)
    (h : ∀ w, readout (up w) (signal w) = critical w) : False := by
  have a : readout true (signal backup) = backup := h backup
  have b : readout true (signal main) = main := h main
  have c : readout true (signal both) = zero := h both
  cases ha : signal backup <;> cases hb : signal main <;> cases hc : signal both <;>
    simp [ha,hb,hc] at a b c <;> simp_all [backup, main, zero]

-- With a live desk the two sensors classify the following five signatures.
-- A row is the predicted signature and the component to protect.
-- true protects main. false protects either one of the symmetric backup gates.
abbrev Row := W × Bool
def hamming (s t : W) : Nat :=
  (if s.1 = t.1 then 0 else 1) + (if s.2.1 = t.2.1 then 0 else 1) +
  (if s.2.2 = t.2.2 then 0 else 1)
def joint (s t : W) : Nat := if s = t then 0 else 1
def missed (truth : W) (coverMain : Bool) : Nat :=
  if truth = zero then 0 else if truth.1 = coverMain then 0 else 1

-- Marginal and joint prediction may be optimized separately.
def error (metric : W → W → Nat) (truth : W) (r : Row) := metric truth r.1

def own (metric : W → W → Nat) (yes no : Row) :=
  error metric backup yes + error metric main yes +
  error metric main no + error metric main no + error metric zero no
def other (metric : W → W → Nat) (yes no : Row) :=
  error metric backup no + error metric main yes +
  error metric main yes + error metric main yes + error metric zero no

private theorem conflict (r : Row) :
    3 ≤ error hamming backup r + error hamming main r ∧
    1 ≤ error joint backup r + error joint main r := by
  rcases r with ⟨⟨x,y,z⟩,p⟩
  cases x <;> cases y <;> cases z <;> cases p <;> decide

private theorem mainZero (r : Row) :
    1 ≤ error hamming main r + error hamming zero r ∧
    1 ≤ error joint main r + error joint zero r := by
  rcases r with ⟨⟨x,y,z⟩,p⟩
  cases x <;> cases y <;> cases z <;> cases p <;> decide

private theorem backupZero (r : Row) :
    2 ≤ error hamming backup r + error hamming zero r ∧
    1 ≤ error joint backup r + error joint zero r := by
  rcases r with ⟨⟨x,y,z⟩,p⟩
  cases x <;> cases y <;> cases z <;> cases p <;> decide

-- Initially down states can be predicted as zero and add no errors.
theorem floors (yes no : Row) :
    4 ≤ own hamming yes no ∧ 2 ≤ own joint yes no ∧
    2 ≤ other hamming yes no ∧ 1 ≤ other joint yes no := by
  have h := conflict yes
  have i := mainZero no
  have j := backupZero no
  unfold own other
  omega

theorem attainable :
    own hamming (zero,true) (main,true) = 4 ∧
    own joint (backup,true) (main,true) = 2 ∧
    other hamming (main,true) (zero,false) = 2 ∧
    other joint (main,true) (zero,false) = 1 := by decide

theorem protection (yes no : Bool) :
    1 ≤ missed backup yes + missed main yes + 2*missed main no ∧
    missed backup true + missed main true + 2*missed main true = 1 ∧
    missed backup false + 3*missed main true = 0 := by
  cases yes <;> cases no <;> decide

-- Cell-by-cell statement of the actual signatures and sensor values.
def profile (w : W) := (up w, localBit w, remoteBit w, critical w)
theorem liveCells :
    [backup,main,(true,false,true),(true,true,false),both].map profile =
    [(true,true,false,backup),(true,true,true,main),(true,false,true,main),
     (true,false,true,main),(true,false,false,zero)] := by decide

theorem flip (u v : Int) : (u-v)+(v-u) = 0 := by omega

-- In units of 1/n, k is the error mass of a symmetric message, k/n ≤ 1/2.
-- The local-yes cell has one backup and one main. The local-no cell has
-- two mains and one fully redundant desk. Each message gives a binary choice.
def yesCost (n k : Nat) := min (n-k) k + min k (n-k)
def noCost (n k : Nat) := min (2*(n-k)) k + min (2*k) (n-k)
theorem noise (n k : Nat) (h : 2*k ≤ n) :
    yesCost n k = 2*k ∧ noCost n k = min (3*k) n ∧
    (yesCost n k + noCost n k < n ↔ 5*k < n) := by
  unfold yesCost noCost
  omega

-- If a single bit supports a zero-regret protection policy, every
-- main-only row must have the opposite bit from the backup-only row.
-- In the 2+3 live split this also forces the redundant row to join backup.
def size (a b c d e : Bool) := a.toNat+b.toNat+c.toNat+d.toNat+e.toNat

theorem forcedSplit (a b c d e : Bool) (act : Bool → Bool)
    (ha : act a = false) (hb : act b = true)
    (hc : act c = true) (hd : act d = true)
    (h : size a b c d e = 2 ∨ size a b c d e = 3) :
    a = e ∧ b = c ∧ c = d ∧ a ≠ b := by
  have ab : a ≠ b := by intro eq; rw [eq, hb] at ha; contradiction
  have ac : a ≠ c := by intro eq; rw [eq, hc] at ha; contradiction
  have ad : a ≠ d := by intro eq; rw [eq, hd] at ha; contradiction
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;>
    simp_all [size]

#print axioms forcedSplit
#print axioms pooling
#print axioms reciprocal
#print axioms noOneBit
#print axioms floors
#print axioms attainable
#print axioms protection
#print axioms liveCells
#print axioms flip
#print axioms noise
end SelfKnowledge
