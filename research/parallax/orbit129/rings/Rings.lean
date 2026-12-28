import Std

namespace OrbitRings

/- Region i contains u_i and v_i. There is an internal edge u_i → v_i
   and a cross edge u_i → v_(i+1). Times need not be unique. -/
variable {n : Nat}

def succ (i : Fin n) : Fin n :=
  ⟨if i.val + 1 < n then i.val + 1 else 0, by split <;> omega⟩

theorem leaves (hn : 2 ≤ n) (i : Fin n) : succ i ≠ i := by
  simp only [succ, Ne, Fin.ext_iff]
  split <;> omega

def pred (i : Fin n) : Fin n :=
  ⟨if i.val = 0 then n - 1 else i.val - 1, by split <;> omega⟩

theorem step_back (i : Fin n) : succ (pred i) = i := by
  apply Fin.ext
  simp only [succ, pred]
  split <;> split <;> omega

/-- Atomic means equal times on the selected pairs. Every other edge
    remains strict. n ≥ 2 ensures that the cross edge really leaves. -/
def Schedule (S : Fin n → Prop) (u v : Fin n → Nat) (finish : Nat) :=
  (∀ i, S i → u i = v i) ∧
  (∀ i, ¬ S i → u i < v i) ∧
  (∀ i, u i < v (succ i)) ∧
  (∀ i, u i < finish ∧ v i < finish)

def Safe (S : Fin n → Prop) := ∃ u v finish, Schedule S u v finish

def rank (gap i : Fin n) :=
  if gap.val ≤ i.val then i.val - gap.val else n - gap.val + i.val

theorem bounded (gap i : Fin n) : rank gap i < n := by
  unfold rank
  split <;> omega

theorem advances (gap i : Fin n) (away : succ i ≠ gap) :
    rank gap i < rank gap (succ i) := by
  have ne : (succ i).val ≠ gap.val := fun e => away (Fin.ext e)
  simp only [rank, succ] at ne ⊢
  split at ne <;> rename_i h <;> simp only [h, if_true, if_false] <;>
    split <;> split <;> omega

theorem proper_safe (S : Fin n → Prop) (gap : Fin n) (missing : ¬ S gap) :
    Safe S := by
  classical
  refine ⟨rank gap, fun i => if S i then rank gap i else n, n+1, ?_, ?_, ?_, ?_⟩
  · intro i hi
    simp [hi]
  · intro i hi
    simpa [hi] using bounded gap i
  · intro i
    simp only
    split
    · rename_i h
      exact advances gap i (fun e => missing (e ▸ h))
    · exact bounded gap i
  · intro i
    have := bounded gap i
    simp only
    split <;> omega

theorem cycle_impossible (hn : 2 ≤ n) (S : Fin n → Prop)
    (all : ∀ i, S i) : ¬ Safe S := by
  rintro ⟨u, v, _, eq, _, step, _⟩
  have lower (m : Nat) : ∀ i, m ≤ u i := by
    induction m with
    | zero => exact fun i => Nat.zero_le _
    | succ k ih =>
      intro i
      have up := step (pred i)
      rw [step_back, ← eq i (all i)] at up
      exact Nat.lt_of_le_of_lt (ih _) up
  let start : Fin n := ⟨0, by omega⟩
  exact Nat.not_succ_le_self _ (lower (u start + 1) start)

theorem safe_iff (hn : 2 ≤ n) (S : Fin n → Prop) :
    Safe S ↔ ∃ gap, ¬ S gap := by
  classical
  constructor
  · intro h
    apply Classical.byContradiction
    intro no
    exact cycle_impossible hn S (fun i => by
      apply Classical.byContradiction
      intro hi
      exact no ⟨i, hi⟩) h
  · rintro ⟨gap, missing⟩
    exact proper_safe S gap missing

theorem everyPair (hn : 3 ≤ n) (i j : Fin n) :
    Safe (fun k => k = i ∨ k = j) := by
  rw [safe_iff (by omega)]
  let a : Fin n := ⟨0, by omega⟩
  let b : Fin n := ⟨1, by omega⟩
  let c : Fin n := ⟨2, by omega⟩
  by_cases x : a = i ∨ a = j
  · by_cases y : b = i ∨ b = j
    · refine ⟨c, ?_⟩
      simp only [a, b, c, Fin.ext_iff] at x y ⊢
      omega
    · exact ⟨b, y⟩
  · exact ⟨a, x⟩

end OrbitRings
