import Memory

/- Supplementary characterization of binary Parikh-matrix ambiguity.
   A complete cost-response policy is equivalent to the state (policy_iff). -/
namespace AffinityV
open Event

def Interior (a b z : Nat) : Prop :=
  2 ≤ a ∧ 2 ≤ b ∧ 2 ≤ z ∧ z + 2 ≤ a*b

def Fits (w : Word) (a b z : Nat) : Prop := na w = a ∧ nb w = b ∧ area w = z

theorem split_interior (u v : Word)
    (x : na (A :: u) = na (B :: v)) (y : nb (A :: u) = nb (B :: v))
    (t : area (A :: u) = area (B :: v)) :
    Interior (na (A :: u)) (nb (A :: u)) (area (A :: u)) := by
  simp only [na,nb,area] at *
  have h := bound v
  rw [← x] at h
  have ha : 2 ≤ na u + 1 := by
    by_cases h0 : na u = 0
    · rw [h0, Nat.zero_add, Nat.one_mul] at h
      omega
    · omega
  have hb : 2 ≤ nb u := by
    by_cases h0 : nb v = 0
    · rw [h0, Nat.mul_zero] at h
      omega
    · omega
  unfold Interior
  rw [y, Nat.mul_add, Nat.mul_one]
  omega

theorem distinct_interior (u v : Word)
    (x : na u = na v) (y : nb u = nb v) (t : area u = area v) (ne : u ≠ v) :
    Interior (na u) (nb u) (area u) := by
  induction u generalizing v with
  | nil => cases v with
    | nil => contradiction
    | cons f v => cases f <;> simp [na,nb] at x y
  | cons e u ih =>
    cases v with
    | nil => cases e <;> simp [na,nb] at x y
    | cons f v =>
      cases e <;> cases f
      · simp only [na,nb,area] at x y t ⊢
        have h := ih v (by omega) y (by omega) (fun h => ne (by rw [h]))
        unfold Interior at *
        rw [Nat.add_mul, Nat.one_mul]
        omega
      · exact split_interior u v x y t
      · rw [x,y,t]
        exact split_interior v u x.symm y.symm t.symm
      · simp only [na,nb,area] at x y t ⊢
        have h := ih v x (by omega) t (fun h => ne (by rw [h]))
        unfold Interior at *
        rw [Nat.mul_add, Nat.mul_one]
        omega

theorem two_paths (a b z : Nat) (h : Interior a b z) :
    ∃ u v : Word, Fits u a b z ∧ Fits v a b z ∧ u ≠ v := by
  unfold Interior at h
  match a,b with
  | 0,_ => omega
  | _,0 => omega
  | a+1,b+1 =>
    have hr : (a+1)*(b+1) = a*(b+1) + (b+1) := by rw [Nat.add_mul,Nat.one_mul]
    have hc : (a+1)*(b+1) = (a+1)*b + (a+1) := by rw [Nat.mul_add,Nat.mul_one]
    by_cases low : z < b+1
    · have ht := Nat.mul_le_mul_right b h.1
      obtain ⟨u,v,⟨x,y,t⟩,⟨x',y',t'⟩,ne⟩ := two_paths (a+1) b z (by
        unfold Interior
        rw [Nat.two_mul] at ht
        omega)
      exact ⟨B :: u,B :: v,⟨x,by simp [nb,y],t⟩,⟨x',by simp [nb,y'],t'⟩,
        fun e => ne (List.cons.inj e).2⟩
    · by_cases high : (a+1)*b < z
      · have ht := Nat.mul_le_mul_left a h.2.1
        rw [Nat.mul_two] at ht
        obtain ⟨u,v,⟨x,y,t⟩,⟨x',y',t'⟩,ne⟩ := two_paths a (b+1) (z-(b+1)) (by
          unfold Interior
          omega)
        exact ⟨A :: u,A :: v,⟨by simp [na,x],y,by simp [area,t,y]; omega⟩,
          ⟨by simp [na,x'],y',by simp [area,t',y']; omega⟩,fun e => ne (List.cons.inj e).2⟩
      · obtain ⟨u,x,y,t⟩ := fill a (b+1) (z-(b+1)) (by omega)
        obtain ⟨v,x',y',t'⟩ := fill (a+1) b z (by omega)
        exact ⟨A :: u,B :: v,⟨by simp [na,x],y,by simp [area,t,y]; omega⟩,
          ⟨x',by simp [nb,y'],t'⟩, by simp⟩
termination_by a+b

theorem ambiguous_iff (w : Word) :
    (∃ v, run v = run w ∧ v ≠ w) ↔ Interior (na w) (nb w) (area w) := by
  simp only [from_zero, State.mk.injEq]
  constructor
  · rintro ⟨v,⟨x,y,t⟩,ne⟩
    exact distinct_interior w v x.symm y.symm t.symm (Ne.symm ne)
  · intro h
    obtain ⟨u,v,hu,hv,ne⟩ := two_paths _ _ _ h
    by_cases e : u = w
    · exact ⟨v,hv,fun f => ne (e.trans f.symm)⟩
    · exact ⟨u,hu,e⟩

end AffinityV
#print axioms AffinityV.split_interior
#print axioms AffinityV.distinct_interior
#print axioms AffinityV.two_paths
#print axioms AffinityV.ambiguous_iff
