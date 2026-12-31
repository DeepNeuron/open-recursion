import Value

namespace Forgotten.Pair

/-- Four cells of sizes 1,1,3,3 in that order. -/
abbrev Policy := Bool × Bool × Bool × Bool

def loss (a b c d : Nat) (p : Policy) :=
  (if p.1 then 1-a else a) + (if p.2.1 then 1-b else b) +
  (if p.2.2.1 then 3-c else c) + (if p.2.2.2 then 3-d else d)

def menu : List Policy := [
  (true,true,false,false), (true,false,true,false), (true,false,false,true),
  (false,true,true,false), (false,true,false,true), (false,false,true,true)]

/- The six two-against-two policies cover all balanced tasks to two mistakes. -/
set_option maxHeartbeats 800000 in
theorem sufficient :
    ∀ (a b : Fin 2) (c d : Fin 4), a.val + b.val + c.val + d.val = 4 →
      menu.any (fun p => decide (loss a.val b.val c.val d.val p ≤ 2)) = true := by
  decide

/-- Target with a one-vote majority in the specified direction in each cell. -/
def challenge (p : Policy) :=
  (p.1.toNat, p.2.1.toNat, 1+p.2.2.1.toNat, 1+p.2.2.2.toNat)

theorem balanced_challenge :
    menu.all (fun p =>
      let (a,b,c,d) := challenge p
      a+b+c+d == 4 && a ≤ 1 && b ≤ 1 && c ≤ 3 && d ≤ 3) = true := by decide

theorem unique (p q : Policy) :
    (let (a,b,c,d) := challenge p
     loss a b c d q ≤ 2) → q = p := by
  rcases p with ⟨w,x,y,z⟩
  rcases q with ⟨a,b,c,d⟩
  revert w x y z a b c d
  decide

def Covers (policies : List Policy) :=
  ∀ a b c d : Nat, a ≤ 1 → b ≤ 1 → c ≤ 3 → d ≤ 3 → a+b+c+d = 4 →
    ∃ p ∈ policies, loss a b c d p ≤ 2

theorem full : Covers menu := by
  intro a b c d ha hb hc hd total
  have ok := sufficient ⟨a,by omega⟩ ⟨b,by omega⟩ ⟨c,by omega⟩ ⟨d,by omega⟩ total
  simpa only [List.any_eq_true, decide_eq_true_eq] using ok

theorem necessary (policies : List Policy) (h : Covers policies) :
    ∀ p ∈ menu, p ∈ policies := by
  intro p hp
  have ok := List.all_eq_true.mp balanced_challenge p hp
  obtain ⟨a,b,c,d,eq⟩ : ∃ a b c d, challenge p = (a,b,c,d) :=
    ⟨_,_,_,_,rfl⟩
  simp only [eq, Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq] at ok
  obtain ⟨⟨⟨⟨total,ha⟩,hb⟩,hc⟩,hd⟩ := ok
  obtain ⟨q,hq,le⟩ := h a b c d ha hb hc hd total
  have same := unique p q
  rw [eq] at same
  exact (same le) ▸ hq

theorem count (xs ys : List Policy) (nd : xs.Nodup) (sub : ∀ x ∈ xs, x ∈ ys) :
    xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => exact Nat.zero_le _
  | cons a xs ih =>
    obtain ⟨outside, rest⟩ := List.nodup_cons.mp nd
    have mem := sub a (by simp)
    have small : ∀ x ∈ xs, x ∈ ys.erase a := by
      intro x hx
      have ne : x ≠ a := fun eq => outside (eq ▸ hx)
      exact (List.mem_erase_of_ne ne).mpr (sub x (by simp [hx]))
    have le := ih _ rest small
    rw [List.length_erase_of_mem mem] at le
    have pos := List.length_pos_of_mem mem
    simp only [List.length_cons]
    omega

theorem minimum (policies : List Policy) (h : Covers policies) : 6 ≤ policies.length := by
  have nodup : menu.Nodup := by decide
  exact count menu policies nodup (necessary policies h)

end Forgotten.Pair
