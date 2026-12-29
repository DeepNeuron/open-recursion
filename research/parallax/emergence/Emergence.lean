import Std

namespace Birth
variable {S A Y : Type} (step : S → A → S) (read : S → Y)

def answer (s : S) (w : List A) : Y := read (w.foldl step s)

/-- Agreement on words strictly shorter than n. -/
def Same (n : Nat) (s t : S) :=
  ∀ w : List A, w.length < n → answer step read s w = answer step read t w

def Stable (n : Nat) :=
  ∀ s t, Same step read n s t → Same step read (n+1) s t

theorem forever {n : Nat} (st : Stable step read n) {s t : S}
    (h : Same step read n s t) (w : List A) :
    answer step read s w = answer step read t w := by
  induction w generalizing s t with
  | nil => exact st s t h [] (Nat.succ_pos _)
  | cons a w ih =>
    apply ih (s := step s a) (t := step t a)
    intro u hu
    exact st s t h (a :: u) (Nat.succ_lt_succ hu)

theorem packing {l cover : List S} (nd : l.Nodup) (sub : ∀ x ∈ l, x ∈ cover) :
    l.length ≤ cover.length := by
  classical
  induction l generalizing cover with
  | nil => simp
  | cons a l ih =>
    obtain ⟨ha, hl⟩ := List.nodup_cons.mp nd
    have mem := sub a (by simp)
    have bound := ih (cover := cover.erase a) hl (by
      intro b hb
      have ne : b ≠ a := by rintro rfl; contradiction
      exact (List.mem_erase_of_ne ne).mpr (sub b (by simp [hb])))
    rw [List.length_erase_of_mem mem] at bound
    have pos := List.length_pos_of_mem mem
    simp only [List.length_cons]
    omega

/-- Every strict increase in the observation horizon consumes a state. -/
theorem split_cost (n : Nat) (bad : ¬ Stable step read n) :
    ∃ l : List S, l.length = n+2 ∧ l.Pairwise (fun x y => ¬ Same step read (n+1) x y) := by
  classical
  induction n with
  | zero =>
    unfold Stable at bad
    simp only [Classical.not_forall, not_imp] at bad
    obtain ⟨s,t,_,ne⟩ := bad
    exact ⟨[s,t], rfl, by simpa using ne⟩
  | succ n ih =>
    have prev : ¬ Stable step read n := by
      intro st
      apply bad
      intro x y h w _
      exact forever step read st (fun u hu => h u (by omega)) w
    obtain ⟨l, len, dist⟩ := ih prev
    unfold Stable at bad
    simp only [Classical.not_forall, not_imp] at bad
    obtain ⟨s,t,old,fresh⟩ := bad
    have unique (x y) (hx : x ∈ l) (hy : y ∈ l)
        (eq : Same step read (n+1) x y) : x = y := by
      clear len
      induction l with
      | nil => simp at hx
      | cons a l rec =>
        obtain ⟨head,tail⟩ := List.pairwise_cons.mp dist
        rcases List.mem_cons.mp hx with rfl | mx <;>
          rcases List.mem_cons.mp hy with rfl | my
        · rfl
        · exact (head y my eq).elim
        · exact (head x mx (fun u hu => (eq u hu).symm)).elim
        · exact rec tail mx my
    have add : ∃ z, ∀ x ∈ l, ¬ Same step read (n+2) z x := by
      by_cases hit : ∃ x ∈ l, Same step read (n+2) s x
      · obtain ⟨x,hx,sx⟩ := hit
        refine ⟨t, ?_⟩
        intro y hy ty
        have xy := unique x y hx hy (fun u hu =>
          (sx u (by omega)).symm.trans ((old u hu).trans (ty u (by omega))))
        subst y
        exact fresh (fun u hu => (sx u hu).trans (ty u hu).symm)
      · exact ⟨s,fun x hx eq => hit ⟨x,hx,eq⟩⟩
    obtain ⟨z,hz⟩ := add
    exact ⟨z::l, by simp [len], List.pairwise_cons.mpr
      ⟨hz,dist.imp (fun h eq => h (fun u hu => eq u (by omega)))⟩⟩

theorem horizon (cover : List S) (all : ∀ s, s ∈ cover)
    (n : Nat) (bound : cover.length ≤ n+1) : Stable step read n := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨l,len,dist⟩ := split_cost step read n bad
  have nd : l.Nodup := dist.imp (by
    intro a b ne hab
    subst b
    exact ne (fun _ _ => rfl))
  have := packing nd (fun x _ => all x)
  omega

/-- Partition agreement can precede agreement on the actual predictions. -/
def Kernel {H R : Type} (f : H → R) (x y : H) := f x = f y

theorem identify {M H R : Type} (live : M → Prop) (view : M → H → R)
    (m : M) (hm : live m) :
    (∃ k : H → H → Prop, ∀ i, live i → Kernel (view i) = k) ↔
    ∀ i j, live i → live j → ∀ x y, (view i x = view i y ↔ view j x = view j y) := by
  constructor
  · rintro ⟨k,h⟩ i j hi hj x y
    change Kernel (view i) x y ↔ Kernel (view j) x y
    rw [h i hi,h j hj]
  · exact fun h => ⟨Kernel (view m),fun i hi => funext fun x =>
      funext fun y => propext (h i m hi hm x y)⟩

end Birth
