import Recovery

namespace Recovery.Seven

-- Sites in mask order A, B, AB, C, AC, BC, ABC.
abbrev Site := Fin 7
abbrev Link := Fin 9

def graph : Graph Site Link := fun i =>
  match i.val with
  | 0 => (0,2) | 1 => (0,4) | 2 => (1,2) | 3 => (1,5)
  | 4 => (2,6) | 5 => (3,4) | 6 => (3,5) | 7 => (4,6) | _ => (5,6)

def allLinks : List Link := [0,1,2,3,4,5,6,7,8]
def border (s : Past Site) := allLinks.filter (trace graph s)

theorem coverBound (xs ys : List Link) (distinct : xs.Nodup)
    (sub : ∀ e ∈ xs, e ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons e tail ih =>
    obtain ⟨fresh,rest⟩ := List.nodup_cons.mp distinct
    have h := sub e (by simp)
    have le := ih (ys.erase e) rest (by
      intro j hj
      have ne : j ≠ e := by rintro rfl; contradiction
      exact (List.mem_erase_of_ne ne).mpr (sub j (by simp [hj])))
    rw [List.length_erase_of_mem h] at le
    have pos : 0 < ys.length := by cases ys <;> simp_all
    simp only [List.length_cons]
    omega

theorem finiteCriterion (keep : Site → Prop) (m t : Nat) :
    recovers graph keep m t ↔
      ∀ s : Past Site, (∀ i, keep i → s i = false) → (∃ i, s i = true) →
        m + 2*t < (border s).length := by
  rw [decoder]
  constructor
  · intro cut s h ne
    apply cut s h ne
    intro e he
    exact List.mem_filter.mpr ⟨(by decide : ∀ j : Link, j ∈ allLinks) e,he⟩
  · intro cert s h ne edges cov
    apply Nat.lt_of_lt_of_le (cert s h ne)
    apply coverBound
    · exact List.Nodup.sublist List.filter_sublist (by decide : allLinks.Nodup)
    · exact fun e he => cov e (List.mem_filter.mp he).2

def pattern (a b ab c ac bc abc : Bool) : Past Site := fun i =>
  match i.val with
  | 0 => a | 1 => b | 2 => ab | 3 => c | 4 => ac | 5 => bc | _ => abc

theorem represent (s : Past Site) :
    s = pattern (s 0) (s 1) (s 2) (s 3) (s 4) (s 5) (s 6) := by
  funext i
  match i with
  | 0 | 1 | 2 | 3 | 4 | 5 | 6 => rfl

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem table : ∀ a b ab c ac bc abc : Bool,
    let s := pattern a b ab c ac bc abc
    (¬∀ i, s i ≠ true) →
    ((¬∀ i, s i ≠ false) → 1 < (border s).length) ∧
    (a = false → b = false → c = false → 2 < (border s).length) := by
  decide

theorem bounds (s : Past Site) (ne : ∃ i, s i = true) :
    ((∃ i, s i = false) → 1 < (border s).length) ∧
    (s 0 = false → s 1 = false → s 3 = false → 2 < (border s).length) := by
  have h := table (s 0) (s 1) (s 2) (s 3) (s 4) (s 5) (s 6)
  dsimp only at h
  rw [← represent] at h
  obtain ⟨i,hi⟩ := ne
  obtain ⟨low,high⟩ := h (fun none => none i hi)
  exact ⟨fun ⟨j,hj⟩ => low (fun none => none j hj), high⟩

theorem oneAnchor (keep : Site → Prop) (m : Nat) (small : m ≤ 1) :
    recovers graph keep m 0 ↔ ∃ i, keep i := by
  rw [finiteCriterion]
  constructor
  · intro cut
    apply Classical.byContradiction
    intro none
    have h := cut (fun _ => true) (fun i hi => False.elim (none ⟨i,hi⟩)) ⟨0,rfl⟩
    have zero : (border (fun _ => true)).length = 0 := by decide
    omega
  · rintro ⟨i,hi⟩ s off ne
    have h := (bounds s ne).1 ⟨i,off i hi⟩
    omega

def single (i : Site) : Past Site := fun j => decide (j = i)

theorem mustKeep {keep : Site → Prop} {m t : Nat} (ok : recovers graph keep m t)
    (i : Site) (deg : (border (single i)).length ≤ m + 2*t) : keep i := by
  apply Classical.byContradiction
  intro miss
  have h := (finiteCriterion keep m t).mp ok (single i) (by
    intro j hj
    have ne : j ≠ i := by rintro rfl; contradiction
    simp [single, ne]) ⟨i, by simp [single]⟩
  omega

theorem threeAnchors (keep : Site → Prop) :
    recovers graph keep 0 1 ↔ keep 0 ∧ keep 1 ∧ keep 3 := by
  constructor
  · intro ok
    exact ⟨mustKeep ok 0 (by decide), mustKeep ok 1 (by decide), mustKeep ok 3 (by decide)⟩
  · rintro ⟨a,b,c⟩
    apply (finiteCriterion keep 0 1).mpr
    exact fun s off ne => (bounds s ne).2 (off 0 a) (off 1 b) (off 3 c)

theorem allAnchors (keep : Site → Prop) :
    recovers graph keep 1 1 ↔ ∀ i, keep i := by
  constructor
  · intro ok i
    exact mustKeep ok i ((by decide : ∀ j, (border (single j)).length ≤ 3) i)
  · intro all
    apply (finiteCriterion keep 1 1).mpr
    rintro s off ⟨i,hi⟩
    have := off i (all i)
    simp [this] at hi

end Recovery.Seven

#print axioms Recovery.Seven.oneAnchor
#print axioms Recovery.Seven.threeAnchors
#print axioms Recovery.Seven.allAnchors
