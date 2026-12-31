import Ring

namespace Inheritance
def total (f : Site → Nat) := f 0 + f 1 + f 2 + f 3 + f 4
def tally : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => tally n f + f n

theorem five (f : Site → Nat) (h : ∀ i, f i + f (nextSite i) ≤ 1) :
    total f ≤ 2 := by
  have a : f 0 + f 1 ≤ 1 := h 0
  have b : f 1 + f 2 ≤ 1 := h 1
  have c : f 2 + f 3 ≤ 1 := h 2
  have d : f 3 + f 4 ≤ 1 := h 3
  have e : f 4 + f 0 ≤ 1 := h 4
  unfold total
  omega

private theorem transpose (n : Nat) (g : Nat → Site → Nat) :
    tally n (fun m => total (g m)) = total (fun i => tally n (fun m => g m i)) := by
  induction n with
  | zero => simp [tally,total]
  | succ n ih =>
    rw [tally,ih]
    simp only [total,tally]
    omega

private theorem cap (n k : Nat) (f : Nat → Nat) (h : ∀ m, f m ≤ k) :
    tally n f ≤ n*k := by
  induction n with
  | zero => simp [tally]
  | succ n ih => rw [tally,Nat.succ_mul]; exact Nat.add_le_add ih (h n)

def atMark (a m : Nat) := if a = m then 1 else 0

private theorem once (a n : Nat) :
    tally n (atMark a) = if a < n then 1 else 0 := by
  induction n with
  | zero => simp [tally]
  | succ n ih =>
    rw [tally,ih]
    unfold atMark
    split <;> split <;> split <;> omega

def hits (f : Site → Nat) (m : Nat) := total (fun j => atMark (f j) m)
def present (f : Site → Nat) (m : Nat) := if hits f m = 0 then 0 else 1

private theorem mass (f : Site → Nat) (k : Nat) (bound : ∀ j, f j < k) :
    tally k (hits f) = 5 := by
  have h := transpose k (fun m j => atMark (f j) m)
  unfold hits
  rw [h]
  simp [total,once,bound]

def Proper (f : Site → Nat) := ∀ j, f j ≠ f (nextSite j)

private theorem perMark (f : Site → Nat) (p : Proper f) (m : Nat) :
    hits f m ≤ 2 := by
  apply five
  intro j
  have := p j
  unfold atMark
  split <;> split <;> omega

theorem at_least_three (f : Site → Nat) (k : Nat) (p : Proper f)
    (bound : ∀ j, f j < k) : 3 ≤ tally k (present f) := by
  have aux (n : Nat) : tally n (hits f) ≤ 2 * tally n (present f) := by
    induction n with
    | zero => simp [tally]
    | succ n ih =>
      have := perMark f p n
      rw [tally,tally]
      unfold present at *
      split <;> omega
  have h := aux k
  rw [mass f k bound] at h
  omega

theorem single_min {k : Nat} (mark : Site → Fin k) (w : Bool)
    (valid : Sound (fun x c => allowed w x c) tray mark) : 3 ≤ k := by
  let f := fun j => (mark j).val
  have p : Proper f := by
    intro j eq
    have edge : adj j (nextSite j) = true := by simp [adj]
    obtain ⟨c,a,b,d⟩ := (separation w _ _).mp edge
    exact d (valid _ _ c (Fin.ext eq) a b)
  have lo := at_least_three f k p (fun j => (mark j).isLt)
  have hi := cap k 1 (present f) (by intro m; unfold present; split <;> decide)
  omega

def stripe (i : Site) : Fin 3 := ⟨i.val % 3, Nat.mod_lt _ (by decide)⟩
theorem single_valid (w : Bool) : Sound (fun x c => allowed w x c) tray stripe := by
  intro x y c eq a b
  have h : ∀ i j : Site, adj i j = true → stripe i ≠ stripe j := by decide
  exact Classical.byContradiction fun ne => h x y ((separation w x y).mpr ⟨c,a,b,ne⟩) eq

def rows {k : Nat} (f : Grid → Fin k) (i j : Site) := (f (i,j)).val

private theorem row_proper {k : Nat} (w : Bool) (f : Grid → Fin k)
    (v : Sound (ok w) act f) (i : Site) : Proper (rows f i) := by
  intro j e
  apply (criterion w f).mp v (i,j) (i,nextSite j) _ (Fin.ext e)
  simp [clash,overlap,adj]

private theorem used (f : Site → Nat) (m : Nat) (h : present f m ≠ 0) :
    ∃ j, f j = m := by
  apply Classical.byContradiction
  intro no
  have none (j : Site) : f j ≠ m := fun e => no ⟨j,e⟩
  simp [present,hits,total,atMark,none] at h

private theorem row_cap {k : Nat} (f : Grid → Fin k) (v : Sound (ok true) act f) (m : Nat) :
    total (fun i => present (rows f i) m) ≤ 2 := by
  let g := fun m i => present (rows f i) m
  apply five
  intro i
  have dis : g m i = 0 ∨ g m (nextSite i) = 0 := by
    by_cases zero : g m i = 0
    · exact .inl zero
    right
    apply Classical.byContradiction
    intro nz
    obtain ⟨j,h⟩ := used (rows f i) m zero
    obtain ⟨l,e⟩ := used (rows f (nextSite i)) m nz
    apply (criterion true f).mp v (i,j) (nextSite i,l) _ (Fin.ext (h.trans e.symm))
    simp [clash,adj,overlap]
  have one (r : Site) : g m r ≤ 1 := by unfold g present; split <;> decide
  change g m i + g m (nextSite i) ≤ 1
  have left := one i
  have right := one (nextSite i)
  omega

theorem wide_capacity {k : Nat} (f : Grid → Fin k) (v : Sound (ok true) act f)
    (m : Nat) : total (fun i => hits (rows f i) m) ≤ 4 := by
  have bound (i : Site) : hits (rows f i) m ≤ 2 * present (rows f i) m := by
    have h := perMark _ (row_proper _ _ v i) m
    unfold present
    split <;> omega
  have high := row_cap f v m
  have a := bound 0
  have b := bound 1
  have c := bound 2
  have d := bound 3
  have e := bound 4
  simp only [total] at high ⊢
  omega

/-- Each row needs three marks. In the wide family a mark can appear
    in at most two rows, regardless of its column choices. -/
theorem wide_min {k : Nat} (f : Grid → Fin k) (v : Sound (ok true) act f) : 8 ≤ k := by
  let g := fun m i => present (rows f i) m
  have per (m : Nat) : total (g m) ≤ 2 := row_cap f v m
  have high := cap k 2 (fun m => total (g m)) per
  rw [transpose] at high
  have low (i : Site) : 3 ≤ tally k (fun m => g m i) :=
    at_least_three _ _ (row_proper _ _ v i) (fun j => (f (i,j)).isLt)
  have a := low 0
  have b := low 1
  have c := low 2
  have d := low 3
  have e := low 4
  simp only [total] at high
  omega

/-- A mark appears at most once per adjacent two-by-two square, hence
    at most twice across two adjacent rows. -/
theorem narrow_capacity {k : Nat} (f : Grid → Fin k) (v : Sound (ok false) act f)
    (m : Nat) : total (fun i => hits (rows f i) m) ≤ 5 := by
  have limit (i : Site) : hits (rows f i) m + hits (rows f (nextSite i)) m ≤ 2 := by
    have pack := five (fun j => atMark (rows f i j) m + atMark (rows f (nextSite i) j) m)
    have pair (j : Site) :
        atMark (rows f i j) m + atMark (rows f (nextSite i) j) m +
        (atMark (rows f i (nextSite j)) m + atMark (rows f (nextSite i) (nextSite j)) m) ≤ 1 := by
      have cross (a b : Site) (e : overlap false a b = true) :
          rows f i a ≠ rows f (nextSite i) b := by
        intro eq
        apply (criterion false f).mp v (i,a) (nextSite i,b) _ (Fin.ext eq)
        simp [clash,adj,e]
      have ab := cross j j (by simp [overlap])
      have ad := cross j (nextSite j) (by simp [overlap,adj])
      have cb := cross (nextSite j) j (by simp [overlap,adj])
      have cd := cross (nextSite j) (nextSite j) (by simp [overlap])
      have ac := row_proper _ _ v i j
      have bd := row_proper _ _ v (nextSite i) j
      unfold atMark
      split <;> split <;> split <;> split <;> omega
    have h := pack pair
    simp only [hits,total] at h ⊢
    omega
  let r := fun i => hits (rows f i) m
  have a : r 0 + r 1 ≤ 2 := limit 0
  have b : r 1 + r 2 ≤ 2 := limit 1
  have c : r 2 + r 3 ≤ 2 := limit 2
  have d : r 3 + r 4 ≤ 2 := limit 3
  have e : r 4 + r 0 ≤ 2 := limit 4
  change r 0 + r 1 + r 2 + r 3 + r 4 ≤ 5
  omega

theorem narrow_min {k : Nat} (f : Grid → Fin k) (v : Sound (ok false) act f) : 5 ≤ k := by
  have high := cap k 5 (fun m => total (fun i => hits (rows f i) m)) (narrow_capacity f v)
  rw [transpose] at high
  have count (i : Site) : tally k (hits (rows f i)) = 5 :=
    mass _ _ (fun j => (f (i,j)).isLt)
  simp only [total,count] at high
  omega

end Inheritance
