import Ring

namespace Cave

def total {α : Type} (f : α → Nat) : List α → Nat
  | [] => 0
  | x::xs => f x + total f xs

theorem plus {α : Type} (f g : α → Nat) (xs : List α) :
    total (fun x => f x + g x) xs = total f xs + total g xs := by
  induction xs <;> simp [total, *] <;> omega

abbrev Bits := List Bool

def coupons : Nat → List Bits
  | 0 => [[],[]]
  | n+1 => (true :: List.replicate n false) :: (coupons n).map (false :: ·)

theorem size (n : Nat) : (coupons n).length = n + 2 := by
  induction n <;> simp [coupons, *] <;> omega

theorem sameCount (x : Bits) (xs : List Bits) :
    ((xs.map (false :: ·)).count (false :: x)) = xs.count x := by
  induction xs <;> simp [List.count_cons, *]

theorem zeroBits (x : Bits) (h : x.count true = 0) : x = List.replicate x.length false := by
  induction x with
  | nil => rfl
  | cons b xs ih =>
    cases b <;> simp [List.count_cons, List.replicate_succ] at *
    exact ih h

/-- Two coupons for silence, one for each possible lone flash. -/
theorem row (x : Bits) :
    2 ≤ x.count true + (coupons x.length).count x := by
  induction x with
  | nil => decide
  | cons b xs ih =>
    cases b with
    | false =>
      simp only [List.length_cons, coupons, List.count_cons, sameCount]
      simpa using ih
    | true =>
      by_cases h : xs.count true = 0
      · have e := zeroBits xs h
        simp only [List.length_cons, coupons, List.count_cons]
        have k : (true :: List.replicate xs.length false) = true :: xs := by rw [← e]
        simp [k, h]; omega
      · simp [List.count_cons]
        omega

theorem atMostOnce (x : Bits) (xs : List Bits) (h : xs.Nodup) :
    total (fun y => if x = y then 1 else 0) xs ≤ 1 := by
  induction xs with
  | nil => simp [total]
  | cons y ys ih =>
    obtain ⟨ne,nd⟩ := List.nodup_cons.mp h
    by_cases eq : x = y
    · subst y
      have none : ∀ zs : List Bits, x ∉ zs →
          total (fun z => if x = z then 1 else 0) zs = 0 := by
        intro zs
        induction zs with
        | nil => simp [total]
        | cons z zs iz =>
          simp only [List.mem_cons, not_or]
          intro hn
          simp [total, hn.1, iz hn.2]
      simp [total, none ys ne]
    · simpa [total, eq] using ih nd

theorem spend (xs cs : List Bits) (nd : xs.Nodup) :
    total (fun x => cs.count x) xs ≤ cs.length := by
  induction cs with
  | nil =>
    clear nd
    simp
    induction xs <;> simp [total, *]
  | cons x cs ih =>
    simp only [List.count_cons, beq_iff_eq, plus, List.length_cons]
    have h := atMostOnce x xs nd
    omega

theorem required (n : Nat) (xs : List Bits) (nd : xs.Nodup)
    (len : ∀ x ∈ xs, List.length x = n) :
    2 * xs.length ≤ total (fun x => x.count true) xs + (n+2) := by
  have s := spend xs (coupons n) nd
  rw [size] at s
  suffices 2 * xs.length ≤ total (fun x => x.count true) xs +
      total (fun x => (coupons n).count x) xs by omega
  clear s nd
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have h := row x
    rw [len x (by simp)] at h
    have g := ih (fun y hy => len y (by simp [hy]))
    simp only [List.length_cons, total]
    omega

def motions : List Motion := [
  ⟨0,false⟩, ⟨1,false⟩, ⟨2,false⟩, ⟨3,false⟩, ⟨4,false⟩,
  ⟨0,true⟩, ⟨1,true⟩, ⟨2,true⟩, ⟨3,true⟩, ⟨4,true⟩]

abbrev Probe := Word × Word

def blink (p : Probe) (m : Motion) :=
  decide (act (meaning p.2) (act m (act (meaning p.1) 0)) = 0)

theorem physical (p : Probe) (w : Word) :
    blink p (meaning w) = flash (p.1 ++ w ++ p.2) := by
  simp only [blink, flash, chain, represents]

theorem two (p : Probe) : total (fun m => if blink p m then 1 else 0) motions = 2 := by
  have f : ∀ (x j : Slot) (s : Bool),
      total (fun m => if act ⟨j,s⟩ (act m x) = 0 then 1 else 0) motions = 2 := by
    decide +kernel
  simp only [blink, decide_eq_true_eq]
  exact f _ _ _

def signature (ps : List Probe) (m : Motion) := ps.map (fun p => blink p m)

theorem hits (ps : List Probe) :
    total (fun m => (signature ps m).count true) motions = 2 * ps.length := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    simp only [signature] at ih ⊢
    simp only [List.map_cons, List.count_cons, beq_iff_eq, plus, List.length_cons]
    rw [ih, two p]
    omega

theorem mapped {α β : Type} (f : α → β) (g : β → Nat) (xs : List α) :
    total g (xs.map f) = total (fun x => g (f x)) xs := by
  induction xs <;> simp [total, *]

theorem minimum (ps : List Probe) (h : (motions.map (signature ps)).Nodup) :
    6 ≤ ps.length := by
  have l : ∀ x ∈ motions.map (signature ps), List.length x = ps.length := by
    simp [signature]
  have r := required ps.length _ h l
  rw [List.length_map, mapped, hits] at r
  have n : motions.length = 10 := rfl
  omega

end Cave
