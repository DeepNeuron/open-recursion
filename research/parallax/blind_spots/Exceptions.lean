import BlindSpot

namespace BlindSpot
variable {A C : Type}

/-- No constant decision fits one class even after ignoring t distinct records. -/
def Resists (ok : C → A → Prop) (s : C → Prop) (t : Nat) :=
  ∀ a, ∀ skip : List C, skip.length ≤ t → ∃ c, s c ∧ c ∉ skip ∧ ¬ ok c a

private theorem length_bound {xs ys : List C} (nd : xs.Nodup)
    (sub : xs ⊆ ys) : xs.length ≤ ys.length := by
  classical
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨fresh,unique⟩ := List.nodup_cons.mp nd
    have mem : x ∈ ys := sub (by simp)
    have le : xs.length ≤ (ys.erase x).length := by
      apply ih unique
      intro y hy
      have ne : y ≠ x := fun e => fresh (e ▸ hy)
      exact (List.mem_erase_of_ne ne).mpr (sub (by simp [hy]))
    rw [List.length_erase_of_mem mem] at le
    have pos := List.length_pos_of_mem mem
    simp only [List.length_cons]
    omega

theorem resists_iff (ok : C → A → Prop) (s : C → Prop) (t : Nat) :
    Resists ok s t ↔ ∀ a, ∃ xs : List C, xs.Nodup ∧ xs.length = t+1 ∧
      ∀ c ∈ xs, s c ∧ ¬ok c a := by
  constructor
  · intro h a
    suffices grow : ∀ n ≤ t+1, ∃ xs : List C, xs.Nodup ∧ xs.length = n ∧
        ∀ c ∈ xs, s c ∧ ¬ok c a from grow _ (Nat.le_refl _)
    intro n
    induction n with
    | zero => exact fun _ => ⟨[], by simp⟩
    | succ n ih =>
      intro le
      obtain ⟨xs,nd,len,good⟩ := ih (by omega)
      obtain ⟨x,hx,fresh,fail⟩ := h a xs (by omega)
      refine ⟨x::xs,List.nodup_cons.mpr ⟨fresh,nd⟩,by simp [len],?_⟩
      intro c hc
      rcases List.mem_cons.mp hc with rfl | mem
      · exact ⟨hx,fail⟩
      · exact good c mem
  · intro h a skip le
    obtain ⟨xs,nd,len,good⟩ := h a
    apply Classical.byContradiction
    intro no
    have sub : xs ⊆ skip := by
      intro c hc
      exact Classical.byContradiction fun miss =>
        no ⟨c,(good c hc).1,miss,(good c hc).2⟩
    have := length_bound nd sub
    omega

theorem robust_witness (ok : C → A → Prop) (s : C → Prop) (t : Nat)
    (acts : List A) (all : ∀ a, a ∈ acts) (h : Resists ok s t) :
    ∃ xs : List C, xs.length ≤ acts.length * (t+1) ∧
      (∀ c ∈ xs, s c) ∧ Resists ok (fun c => c ∈ xs) t := by
  have blocks := (resists_iff _ _ _).mp h
  let pick := fun a => Classical.choose (blocks a)
  have spec (a : A) : (pick a).Nodup ∧ (pick a).length = t+1 ∧
      ∀ c ∈ pick a, s c ∧ ¬ok c a := Classical.choose_spec (blocks a)
  refine ⟨acts.flatMap pick,?_,?_,?_⟩
  · suffices eq : ∀ as' : List A, (as'.flatMap pick).length = as'.length * (t+1)
        from Nat.le_of_eq (eq acts)
    intro as'
    induction as' with
    | nil => simp
    | cons a rest ih => simp [ih,(spec a).2.1,Nat.succ_mul,Nat.add_comm]
  · intro c mem
    obtain ⟨a,_,hc⟩ := List.mem_flatMap.mp mem
    exact ((spec a).2.2 c hc).1
  · apply (resists_iff _ _ _).mpr
    intro a
    exact ⟨pick a,(spec a).1,(spec a).2.1,fun c hc =>
      ⟨List.mem_flatMap.mpr ⟨a, all a, hc⟩, ((spec a).2.2 c hc).2⟩⟩

/-- Sharpness. For each action make t+1 distinct cases excluding just
    that action. Dropping any one case lets the remaining t exceptions
    in its block be charged to the budget. -/
theorem sharp (A : Type) (t : Nat) :
    let ok := fun (c : A × Nat) (a : A) => c.1 ≠ a
    let panel := fun c : A × Nat => c.2 ≤ t
    Resists ok panel t ∧
      ∀ s, (∀ c, s c → panel c) → (∃ c, panel c ∧ ¬s c) → ¬Resists ok s t := by
  classical
  dsimp only
  let block := fun a : A => (List.range (t+1)).map (fun i => (a,i))
  have mem (a : A) (i : Nat) (le : i ≤ t) : (a,i) ∈ block a :=
    List.mem_map.mpr ⟨i,List.mem_range.mpr (by omega),rfl⟩
  constructor
  · apply (resists_iff _ _ _).mpr
    intro a
    refine ⟨block a,?_,by simp [block],?_⟩
    · unfold block
      exact List.Pairwise.map _ (fun i j h e => h (congrArg (fun z : A × Nat => z.2) e)) (List.nodup_range (n := t+1))
    · intro c hc
      obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hc
      exact ⟨Nat.le_of_lt_succ (List.mem_range.mp hi),fun eq => eq rfl⟩
  · rintro s sub ⟨⟨a,i⟩,le,missing⟩ bad
    obtain ⟨⟨b,j⟩,inS,kept,fail⟩ := bad a ((block a).erase (a,i))
      (by rw [List.length_erase_of_mem (mem a i le)]; simp [block])
    have eq : b = a := Classical.byContradiction fail
    subst b
    have diff : (a,j) ≠ (a,i) := fun e => missing (e ▸ inS)
    exact kept ((List.mem_erase_of_ne diff).mpr (mem a j (sub _ inS)))
end BlindSpot
