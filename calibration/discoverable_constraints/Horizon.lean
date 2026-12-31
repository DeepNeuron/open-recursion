import Closure

namespace Cave

/-- Every query is a finite reset experiment. The next word may depend
on the complete previous record. A leaf reports a proposed upper bound. -/
inductive Inquiry (A : Type) where
  | finish (bound : Nat)
  | probe (word : List A) (next : Nat → Inquiry A)

variable {S A : Type} (L : Lab S A Nat)

def verdict : Inquiry A → Nat
  | .finish k => k
  | .probe w k => verdict (k (visible L w))

/-- Only a finite horizon is examined along the realized branch. -/
theorem horizon (p : Inquiry A) :
    ∃ b, ∀ {T : Type} (M : Lab T A Nat),
      (∀ w : List A, w.length ≤ b → visible M w = visible L w) →
      verdict M p = verdict L p := by
  induction p with
  | finish k => exact ⟨0,fun _ _ => rfl⟩
  | probe w k ih =>
    obtain ⟨b,h⟩ := ih (visible L w)
    refine ⟨max b w.length,?_⟩
    intro T M same
    rw [verdict,verdict,same w (by omega)]
    exact h M (fun v hv => same v (by omega))

/-- A finite extra counter suffices. Before the trigger, *all* visible
reports of the original machine are reproduced, including multimodal codes. -/
def delayed (b extra : Nat) : Lab (S × Fin (b+2)) A Nat where
  initial := (L.initial,⟨0,by omega⟩)
  step := fun (s,k) a => (L.step s a,⟨min (b+1) (k.val+1),by omega⟩)
  see := fun (s,k) => if k.val ≤ b then L.see s else extra

theorem count_steps (b extra : Nat) (w : List A) :
    (after (delayed L b extra) w).1 = after L w ∧
    (after (delayed L b extra) w).2.val = min (b+1) w.length := by
  suffices ∀ n : Nat, ∀ v : List A, v.length ≤ n →
      (after (delayed L b extra) v).1 = after L v ∧
      (after (delayed L b extra) v).2.val = min (b+1) v.length from this _ w (Nat.le_refl _)
  intro n
  induction n with
  | zero =>
    intro v hv
    have : v = [] := List.length_eq_zero_iff.mp (by omega)
    subst v
    exact ⟨rfl,by simp [after,run,delayed]⟩
  | succ n ih =>
    intro v hv
    rcases List.eq_nil_or_concat v with rfl|⟨l,a,rfl⟩
    · exact ⟨rfl,by simp [after,run,delayed]⟩
    rw [List.concat_eq_append] at hv ⊢
    simp only [List.length_append,List.length_cons,List.length_nil] at hv
    obtain ⟨fst,snd⟩ := ih l (by omega)
    rw [extend,extend]
    change L.step (after (delayed L b extra) l).1 a = _ ∧ min (b+1) ((after (delayed L b extra) l).2.val+1) = _
    rw [fst,snd,List.length_append]
    simp only [List.length_cons,List.length_nil]
    exact ⟨True.intro,by omega⟩

theorem delayed_read (b extra : Nat) (w : List A) :
    visible (delayed L b extra) w = if w.length ≤ b then visible L w else extra := by
  obtain ⟨fst,snd⟩ := count_steps L b extra w
  change (if (after (delayed L b extra) w).2.val ≤ b then
    L.see (after (delayed L b extra) w).1 else extra) = _
  rw [fst,snd]
  unfold visible
  split <;> split <;> first | rfl | omega

/-- Even an unknown finite machine cannot have its entire future range
bounded by any such finite inquiry. The counter can wait one more step. -/
theorem no_ceiling (p : Inquiry A) (a : A) :
    ∃ b, ∀ extra > verdict L p,
      let other := delayed L b extra
      verdict other p = verdict L p ∧ Reach other extra ∧
      ∀ w : List A, w.length ≤ b → visible other w = visible L w := by
  obtain ⟨b,h⟩ := horizon L p
  refine ⟨b,?_⟩
  intro extra _
  have same (w : List A) (le : w.length ≤ b) :
      visible (delayed L b extra) w = visible L w := by rw [delayed_read,if_pos le]
  exact ⟨h _ same,⟨List.replicate (b+1) a,by rw [delayed_read,List.length_replicate,if_neg (by omega)]⟩,same⟩

end Cave
#print axioms Cave.no_ceiling
