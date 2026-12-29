import Agenda

/- A finite proof of the bipartite matching/cover equality (Kőnig).
   This applies to optional rows and columns. Neither pinned endpoints
   nor the last visible world may be silently deleted. -/
namespace Agenda
variable {X W A : Type}

private theorem cons_cost (x : X) (xs : List X) (p : X → Prop) :
    cost (x :: xs) p = cost xs p + (by classical exact if p x then 1 else 0) := by
  classical
  simp [cost, List.countP_cons]

private theorem cost_ext (xs : List X) (p q : X → Prop)
    (h : ∀ x ∈ xs, p x ↔ q x) : cost xs p = cost xs q := by
  classical
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [cons_cost,cons_cost,ih (fun y hy => h y (by simp [hy]))]
    by_cases hp : p x
    · simp [hp,(h x (by simp)).mp hp]
    · simp [hp,mt (h x (by simp)).mpr hp]

private theorem sub_cost (xs ys : List X) (nd : xs.Nodup) (sub : xs ⊆ ys)
    (p : X → Prop) : cost xs p ≤ cost ys p := by
  classical
  induction xs generalizing p with
  | nil => exact Nat.zero_le _
  | cons x xs ih =>
    have rest := ih (List.nodup_cons.mp nd).2 (fun _ h => sub (by simp [h]))
      (fun y => p y ∧ y ≠ x)
    have eq : cost xs (fun y => p y ∧ y ≠ x) = cost xs p := by
      apply cost_ext
      intro y hy
      have ne : y ≠ x := fun e => (List.nodup_cons.mp nd).1 (e ▸ hy)
      simp [ne]
    rw [eq] at rest
    rw [cons_cost]
    by_cases hp : p x
    · have step (zs : List X) (mem : x ∈ zs) :
          cost zs (fun y => p y ∧ y ≠ x) < cost zs p := by
        induction zs with
        | nil => simp at mem
        | cons z zs iz =>
          rw [cons_cost,cons_cost]
          by_cases e : z = x
          · subst z
            have le := cost_mono zs (p := fun y => p y ∧ y ≠ x) (q := p) (fun _ h => h.1)
            have nope : ¬ (p x ∧ x ≠ x) := fun hn => hn.2 rfl
            rw [if_neg nope, if_pos hp]; omega
          · have := iz ((List.mem_cons.mp mem).resolve_left (Ne.symm e))
            simp [e,this]
      have := step ys (sub (by simp))
      simp [hp]; omega
    · have le := cost_mono ys (p := fun y => p y ∧ y ≠ x) (q := p) (fun _ h => h.1)
      simp [hp]; omega

private theorem add_cost (xs : List X) (nd : xs.Nodup) (x : X) (p : X → Prop) :
    cost xs (fun y => p y ∨ y = x) ≤ cost xs p + 1 := by
  classical
  induction xs with
  | nil => exact Nat.zero_le _
  | cons z zs ih =>
    obtain ⟨none,tail⟩ := List.nodup_cons.mp nd
    rw [cons_cost,cons_cost]
    by_cases eq : z = x
    · subst z
      have e : cost zs (fun y => p y ∨ y = x) = cost zs p := by
        apply cost_ext
        intro y hy
        have ne : y ≠ x := fun e => none (e ▸ hy)
        simp [ne]
      rw [e]
      split <;> split <;> omega
    · have := ih tail
      simp only [eq, or_false]
      omega

private theorem split_cost (xs : List X) (p q : X → Prop) :
    cost xs (fun x => p x ∧ q x) + cost xs (fun x => p x ∨ q x) =
      cost xs p + cost xs q := by
  classical
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [cons_cost,cons_cost,cons_cost,cons_cost]
    by_cases hp : p x <;> by_cases hq : q x <;> simp [hp,hq] <;> omega

def Hits (es : List (W × A)) (p : W → Prop) (q : A → Prop) :=
  ∀ e ∈ es, p e.1 ∨ q e.2

def Matching (es ms : List (W × A)) :=
  ms ⊆ es ∧ (ms.map Prod.fst).Nodup ∧ (ms.map Prod.snd).Nodup

private theorem charge (ms : List (W × A)) (p : W → Prop) (q : A → Prop)
    (h : Hits ms p q) :
    ms.length ≤ cost (ms.map Prod.fst) p + cost (ms.map Prod.snd) q := by
  classical
  induction ms with
  | nil => exact Nat.zero_le _
  | cons e ms ih =>
    have := ih (fun f hf => h f (by simp [hf]))
    simp only [List.length_cons,List.map_cons]
    rw [cons_cost,cons_cost]
    rcases h e (by simp) with he | he <;> simp only [if_pos he] <;> omega

theorem lower (ws : List W) (as' : List A)
    (allW : ∀ w, w ∈ ws) (allA : ∀ a, a ∈ as')
    {es ms : List (W × A)} (mat : Matching es ms) {p : W → Prop} {q : A → Prop}
    (cover : Hits es p q) : ms.length ≤ cost ws p + cost as' q :=
  Nat.le_trans (charge ms p q (fun e he => cover e (mat.1 he)))
    (Nat.add_le_add (sub_cost _ _ mat.2.1 (fun x _ => allW x) p)
                    (sub_cost _ _ mat.2.2 (fun x _ => allA x) q))

/-- Induct on the edge list. If removing both endpoints loses a matched
    edge, uncross two covers and keep the cheaper one after repair. -/
private theorem build (ws : List W) (as' : List A) (nw : ws.Nodup) (na : as'.Nodup)
    (n : Nat) (es : List (W × A)) (bound : es.length ≤ n) :
    ∃ ms p q, Matching es ms ∧ Hits es p q ∧ cost ws p + cost as' q ≤ ms.length := by
  classical
  induction n generalizing es with
  | zero =>
    have empty : es = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst es
    exact ⟨[], fun _ => False, fun _ => False, by simp [Matching], by simp [Hits], by simp [cost]⟩
  | succ n ih =>
    cases es with
    | nil =>
      exact ⟨[], fun _ => False, fun _ => False, by simp [Matching], by simp [Hits], by simp [cost]⟩
    | cons e es =>
      have len : es.length ≤ n := by simpa using bound
      obtain ⟨ms,p,q,mat,h,c⟩ := ih es len
      let keep := fun f : W × A => decide (f.1 ≠ e.1 ∧ f.2 ≠ e.2)
      obtain ⟨ts,r,s,mat',h',c'⟩ := ih (es.filter keep)
        (Nat.le_trans (List.length_filter_le _ _) len)
      have prior : Matching (e :: es) ms :=
        ⟨fun _ hx => List.mem_cons_of_mem _ (mat.1 hx),mat.2⟩
      by_cases live : p e.1 ∨ q e.2
      · refine ⟨ms,p,q,prior,?_,c⟩
        intro f hf
        rcases List.mem_cons.mp hf with rfl | rest
        · exact live
        · exact h _ rest
      by_cases grow : ms.length ≤ ts.length
      · refine ⟨e :: ts,fun w => p w ∨ w = e.1,q,?_,?_,?_⟩
        · refine ⟨?_,List.nodup_cons.mpr ⟨?_,mat'.2.1⟩,List.nodup_cons.mpr ⟨?_,mat'.2.2⟩⟩
          · intro f hf
            rcases List.mem_cons.mp hf with rfl | ht
            · exact List.mem_cons_self
            · exact List.mem_cons_of_mem _ (List.mem_filter.mp (mat'.1 ht)).1
          · intro used
            obtain ⟨f,hf,eq⟩ := List.mem_map.mp used
            have away : f.1 ≠ e.1 ∧ f.2 ≠ e.2 :=
              of_decide_eq_true (List.mem_filter.mp (mat'.1 hf)).2
            exact away.1 eq
          · intro used
            obtain ⟨f,hf,eq⟩ := List.mem_map.mp used
            have away : f.1 ≠ e.1 ∧ f.2 ≠ e.2 :=
              of_decide_eq_true (List.mem_filter.mp (mat'.1 hf)).2
            exact away.2 eq
        · intro f hf
          rcases List.mem_cons.mp hf with rfl | rest
          · exact .inl (.inr rfl)
          · exact (h _ rest).imp_left Or.inl
        · have := add_cost ws nw e.1 p
          rw [List.length_cons]
          omega
      have both (f : W × A) (hf : f ∈ e :: es) :
          (p f.1 ∨ q f.2 ∨ f = e) ∧
          (r f.1 ∨ s f.2 ∨ f.1 = e.1 ∨ f.2 = e.2) := by
        rcases List.mem_cons.mp hf with rfl | rest
        · exact ⟨.inr (.inr rfl), .inr (.inr (.inl rfl))⟩
        have base := h f rest
        have trimmed : f.1 ≠ e.1 ∧ f.2 ≠ e.2 → r f.1 ∨ s f.2 :=
          fun he => h' f (List.mem_filter.mpr ⟨rest,decide_eq_true he⟩)
        refine ⟨base.imp_right Or.inl, ?_⟩
        by_cases a : f.1 = e.1
        · exact .inr (.inr (.inl a))
        by_cases b : f.2 = e.2
        · exact .inr (.inr (.inr b))
        exact (trimmed ⟨a,b⟩).imp_right Or.inl
      let l := fun w => p w ∧ r w
      let u := fun w => p w ∨ r w
      let v := fun a => q a ∧ s a
      let t := fun a => q a ∨ s a
      have total : cost ws l + cost ws u + (cost as' v + cost as' t) ≤
          ms.length + ts.length := by
        unfold l u v t
        rw [split_cost,split_cost]
        omega
      by_cases left : cost ws l + cost as' t < ms.length
      · refine ⟨ms,l,fun a => t a ∨ a = e.2,prior,?_,?_⟩
        · intro f hf
          obtain ⟨orig,trim⟩ := both f hf
          rcases orig with hp | hq | eq
          · rcases trim with hr | hs | eq | eq
            · exact .inl ⟨hp,hr⟩
            · exact .inr (.inl (.inr hs))
            · exact False.elim (live (.inl (eq ▸ hp)))
            · exact .inr (.inr eq)
          · exact .inr (.inl (.inl hq))
          · exact .inr (.inr (congrArg Prod.snd eq))
        · have := add_cost as' na e.2 t
          omega
      · refine ⟨ms,fun w => u w ∨ w = e.1,v,prior,?_,?_⟩
        · intro f hf
          obtain ⟨orig,trim⟩ := both f hf
          rcases orig with hp | hq | eq
          · exact .inl (.inl (.inl hp))
          · rcases trim with hr | hs | eq | eq
            · exact .inl (.inl (.inr hr))
            · exact .inr ⟨hq,hs⟩
            · exact .inl (.inr eq)
            · exact False.elim (live (.inr (eq ▸ hq)))
          · exact .inl (.inr (congrArg Prod.fst eq))
        · have := add_cost ws nw e.1 u
          omega

theorem konig (ws : List W) (as' : List A) (nw : ws.Nodup) (na : as'.Nodup)
    (allW : ∀ w, w ∈ ws) (allA : ∀ a, a ∈ as') (es : List (W × A)) :
    ∃ ms p q, Matching es ms ∧ Hits es p q ∧ cost ws p + cost as' q = ms.length := by
  obtain ⟨ms,p,q,mat,h,c⟩ := build ws as' nw na es.length es (Nat.le_refl _)
  exact ⟨ms,p,q,mat,h,Nat.le_antisymm c (lower ws as' allW allA mat h)⟩
end Agenda
#print axioms Agenda.lower
#print axioms Agenda.konig
