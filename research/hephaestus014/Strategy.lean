import Boundary

namespace Lab

/-- A log is identifying when no other monotone rule can give those answers. -/
def Identifies (f : Rule) (log : List State) : Prop :=
  ∀ g : Rule, Down g → (∀ s ∈ log, f s = g s) → f = g

theorem must_query {f : Rule} {log : List State} (id : Identifies f log)
    (p : State) (alt : Down (flip f p)) : p ∈ log := by
  apply Classical.byContradiction
  intro absent
  have h := id _ alt (by
    intro s hs
    have ne : s ≠ p := by intro e; exact absent (e ▸ hs)
    simp [flip, ne])
  have bad := congrFun h p
  simp [flip] at bad

theorem lower_ten (log : List State) (id : Identifies atMostTwo log) :
    frontier ⊆ log :=
  fun _ h => must_query id _ (worst_witness.2.2.2 _ h)

theorem lower_six (log : List State) (id : Identifies allowed log) :
    pairs ⊆ log :=
  fun _ h => must_query id _ (necessary _ h)

inductive Tree
  | L
  | Q (query : State) (no yes : Tree)
open Tree

def path (f : Rule) : Tree → List State
  | L => []
  | Q q n y => q :: (if f q then path f y else path f n)

/-- Check both possible responses, removing only losses decided by closure. -/
def checks : Tree → List State → Nat → Bool
  | L, todo, _ => todo.isEmpty
  | Q _ _ _, _, 0 => false
  | Q q n y, todo, k+1 =>
    checks n (todo.filter fun s => !(subset q s)) k &&
    checks y (todo.filter fun s => !(subset s q)) k

theorem sound (f g : Rule) (hf : Down f) (hg : Down g)
    (t : Tree) (todo : List State) (k : Nat) (ok : checks t todo k = true)
    (same : ∀ p ∈ path f t, f p = g p) :
    (path f t).length ≤ k ∧ ∀ s ∈ todo, f s = g s := by
  induction t generalizing todo k with
  | L =>
    simp [checks] at ok
    simp [ok, path]
  | Q q n y ihN ihY =>
    cases k with
    | zero => simp [checks] at ok
    | succ k =>
      simp only [checks, Bool.and_eq_true] at ok
      have eq := same q (by simp [path])
      cases h : f q with
      | true =>
        simp only [path, h, if_true] at same ⊢
        have recY := ihY _ k ok.2 (fun p hp => same p (List.mem_cons_of_mem _ hp))
        refine ⟨Nat.succ_le_succ recY.1, ?_⟩
        intro s hs
        by_cases sub : subset s q = true
        · exact (hf.2 s q sub h).trans (hg.2 s q sub (eq.symm.trans h)).symm
        · exact recY.2 s (by simp [hs, sub])
      | false =>
        simp only [path, h, Bool.false_eq_true, if_false] at same ⊢
        have recN := ihN _ k ok.1 (fun p hp => same p (List.mem_cons_of_mem _ hp))
        refine ⟨Nat.succ_le_succ recN.1, ?_⟩
        intro s hs
        by_cases sub : subset q s = true
        · apply Bool.eq_iff_iff.mpr
          constructor
          · intro v; have := hf.2 q s sub v; simp [h] at this
          · intro v; have := hg.2 q s sub v; simp [← eq, h] at this
        · exact recN.2 s (by simp [hs, sub])

/-- Minimax search output. Q takes the mask, refusal branch and acceptance branch. -/
def strategy : Tree :=
  (Q 3
    (Q 1
      (Q 2
        (Q 4 (Q 8 L L) (Q 8 L (Q 12 L L)))
        (Q 4
          (Q 8 L (Q 10 L L))
          (Q 6
            (Q 8 L (Q 10 (Q 12 L L) (Q 12 L L)))
            (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L))))))
      (Q 2
        (Q 4
          (Q 8 L (Q 9 L L))
          (Q 5
            (Q 8 L (Q 9 (Q 12 L L) (Q 12 L L)))
            (Q 9 (Q 8 L (Q 12 L L)) (Q 12 L (Q 13 L L)))))
        (Q 5
          (Q 4
            (Q 8 L (Q 9 (Q 10 L L) (Q 10 L L)))
            (Q 6
              (Q 8 L (Q 9 (Q 10 (Q 12 L L) (Q 12 L L)) (Q 10 (Q 12 L L) (Q 12 L L))))
              (Q 9
                (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L)))
                (Q 10 (Q 12 L L) (Q 12 L (Q 14 L L))))))
          (Q 6
            (Q 9
              (Q 8 L (Q 10 (Q 12 L L) (Q 12 L L)))
              (Q 10 (Q 12 L (Q 13 L L)) (Q 12 L (Q 13 L L))))
            (Q 9
              (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L)))
              (Q 10 (Q 12 L (Q 13 L L)) (Q 12 L (Q 13 (Q 14 L L) (Q 14 L L)))))))))
    (Q 5
      (Q 6
        (Q 4
          (Q 9 (Q 8 L (Q 10 L L)) (Q 10 L (Q 11 L L)))
          (Q 9
            (Q 8 L (Q 10 (Q 12 L L) (Q 12 L L)))
            (Q 10 (Q 12 L L) (Q 11 (Q 12 L L) (Q 12 L L)))))
        (Q 9
          (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L)))
          (Q 10 (Q 12 L L) (Q 11 (Q 12 L (Q 14 L L)) (Q 12 L (Q 14 L L))))))
      (Q 6
        (Q 9
          (Q 8 L (Q 10 (Q 12 L L) (Q 12 L L)))
          (Q 10 (Q 12 L (Q 13 L L)) (Q 11 (Q 12 L (Q 13 L L)) (Q 12 L (Q 13 L L)))))
        (Q 7
          (Q 9
            (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L)))
            (Q 10
              (Q 12 L (Q 13 L L))
              (Q 11
                (Q 12 L (Q 13 (Q 14 L L) (Q 14 L L)))
                (Q 12 L (Q 13 (Q 14 L L) (Q 14 L L))))))
          (Q 9
            (Q 10 (Q 8 L (Q 12 L L)) (Q 12 L (Q 14 L L)))
            (Q 10
              (Q 12 L (Q 13 L L))
              (Q 11
                (Q 12 L (Q 13 (Q 14 L L) (Q 14 L L)))
                (Q 13 (Q 12 L (Q 14 L L)) (Q 14 L (Q 15 L L))))))))))

def unknowns : List State := [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]

private theorem certificate : checks strategy unknowns 10 = true := by decide

theorem upper_ten (f : Rule) (hf : Down f) :
    (path f strategy).length ≤ 10 ∧ Identifies f (path f strategy) := by
  refine ⟨(sound f f hf hf _ _ _ certificate (fun _ _ => rfl)).1, ?_⟩
  intro g hg same
  funext s
  have all : ∀ x : State, x = 0 ∨ x ∈ unknowns := by decide
  rcases all s with h | h
  · subst s; exact hf.1.trans hg.1.symm
  · exact (sound f g hf hg _ _ _ certificate same).2 s h

#print axioms lower_ten
#print axioms lower_six
#print axioms upper_ten
end Lab
