import Contrast

namespace Afterlife
variable {X : Type} [DecidableEq X]

def toggle (a : X) (w : World X) : World X := fun z => if z = a then !w z else w z

theorem twice (a : X) (w : World X) : toggle a (toggle a w) = w := by
  funext z
  by_cases e : z = a <;> simp [toggle,e]

theorem reverses (p : Bool) (x y : X) (ne : x ≠ y) (w : World X) :
    answer p x y (toggle x w) = !answer p x y w := by
  cases p <;> cases hx : w x <;> cases hy : w y <;>
    simp [answer,compareBits,toggle,ne.symm,hx,hy]

/-- Holding the visible data fixed, pair every world with an equally
    eligible opposite outcome. Applies to any deterministic response. -/
theorem paired_hit {O : Type} (p : Bool) (x y : X) (ne : x ≠ y)
    (read : World X → O) (blind : ∀ w, read (toggle x w) = read w)
    (guess : O → Bool) (w : World X) :
    ((guess (read w) == answer p x y w).toNat +
      (guess (read (toggle x w)) == answer p x y (toggle x w)).toNat) = 1 := by
  rw [blind,reverses p x y ne w]
  cases guess (read w) <;> cases answer p x y w <;> rfl

theorem wrong_pair (p : Bool) (x y i j : X) (xy : x ≠ y) (xi : x ≠ i) (xj : x ≠ j)
    (guess : Bool × Bool → Bool) (w : World X) :
    let hit := fun v : World X => (guess (v i,v j) == answer p x y v).toNat
    hit w + hit (toggle x w) = 1 :=
  paired_hit p x y xy (fun v => (v i,v j))
    (by intro v; simp [toggle, Ne.symm xi, Ne.symm xj]) guess w

private theorem pack {T : Type} [DecidableEq T] {l r : List T} (nd : l.Nodup) (s : ∀ z ∈ l, z ∈ r) :
    l.length ≤ r.length := by
  induction l generalizing r with
  | nil => simp
  | cons b bs rec =>
    obtain ⟨nb,nbs⟩ := List.nodup_cons.mp nd
    have mb := s b (by simp)
    have lb := rec (r := r.erase b) nbs (by
      intro z hz
      have other : z ≠ b := by rintro rfl; contradiction
      exact (List.mem_erase_of_ne other).mpr (s z (by simp [hz])))
    rw [List.length_erase_of_mem mb] at lb
    have := List.length_pos_of_mem mb
    simp only [List.length_cons]
    omega

/-- Distinct fixed inputs consume distinct requests. -/
theorem fixed_subset {T : Type} (route : T → T) (inputs : List T) (d : inputs.Nodup)
    (requests : List T) (covers : ∀ t ∈ inputs, route t ∈ requests)
    [DecidableEq T] :
    (inputs.filter (fun t => route t == t)).length ≤ requests.length := by
  apply pack (d.filter _)
  intro z hz
  obtain ⟨m,e⟩ := List.mem_filter.mp hz
  have eq : route z = z := beq_iff_eq.mp e
  exact eq ▸ covers z m

theorem complement (p a b c d : Bool) :
    compareBits p a b = compareBits p c d ↔
    (a.toNat + b.toNat + c.toNat + d.toNat) % 2 = 0 := by
  cases p <;> cases a <;> cases b <;> cases c <;> cases d <;> decide

end Afterlife
