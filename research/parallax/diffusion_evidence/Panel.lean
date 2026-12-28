import Evidence
namespace DiffusionEvidence.Panel
open GovernanceValue

/-- The synthetic world numbered w permits the first w steps. -/
def profile (w : Nat) : Profile := fun i => if i ≤ w then 0 else 2
def exactTier (w : Nat) : Nat := ceiling [profile w] 3 1
def reachesTwo (w : Nat) : Nat := if 2 ≤ exactTier w then 1 else 0
def worlds := [0,1,2,3]
def answer (q w : Nat) := q.testBit w

theorem targets :
    worlds.map exactTier = [0,1,2,3] ∧ worlds.map reachesTwo = [0,0,1,1] := by decide

/-- Each conflicting pair must be separated by a chosen question. -/
def separates (t : Nat → Nat) (ws qs : List Nat) : Bool :=
  ws.all fun x => ws.all fun y =>
    t x == t y || qs.any fun q => answer q x != answer q y

theorem hits_iff (t : Nat → Nat) (ws qs : List Nat) :
    separates t ws qs = true ↔
    ∀ x ∈ ws, ∀ y ∈ ws, t x ≠ t y → ∃ q ∈ qs, answer q x ≠ answer q y := by
  simp only [separates, List.all_eq_true, Bool.or_eq_true, beq_iff_eq,
    List.any_eq_true, bne_iff_ne]
  constructor
  · intro h x hx y hy ne
    exact (h x hx y hy).resolve_left ne
  · intro h x hx y hy
    by_cases he : t x = t y
    · exact Or.inl he
    exact Or.inr (h x hx y hy he)

def child (ws : List Nat) (q : Nat) (b : Bool) := ws.filter fun w => answer q w == b

/-- Depth-bounded search, with the same available menu at each node.
    Repeating a deterministic question cannot shrink a branch. -/
def search (t : Nat → Nat) (menu : List Nat) (ws : List Nat) : Nat → Bool
  | 0 => separates t ws []
  | d+1 => separates t ws [] || menu.any fun q =>
      search t menu (child ws q false) d && search t menu (child ws q true) d

/-- A leaf is sound if its remaining worlds agree. At a question node,
    both possible branches must admit a tree within the remaining budget. -/
inductive Tree (t : Nat → Nat) (m : List Nat) : List Nat → Nat → Prop where
  | leaf {ws d} (agree : ∀ x ∈ ws, ∀ y ∈ ws, t x = t y) : Tree t m ws d
  | ask {ws d q} (mem : q ∈ m) (l : Tree t m (child ws q false) d)
      (r : Tree t m (child ws q true) d) : Tree t m ws (d+1)

theorem search_iff (t : Nat → Nat) (m ws : List Nat) (d : Nat) :
    search t m ws d = true ↔ Tree t m ws d := by
  have leaf (s : List Nat) : separates t s [] = true ↔
      ∀ x ∈ s, ∀ y ∈ s, t x = t y := by simp [separates]
  induction d generalizing ws with
  | zero =>
    rw [search, leaf]
    constructor
    · exact Tree.leaf
    · intro h
      cases h with
      | leaf p => exact p
  | succ d ih =>
    simp only [search, Bool.or_eq_true, leaf, List.any_eq_true, Bool.and_eq_true, ih]
    constructor
    · rintro (p | ⟨q,h,l,r⟩)
      · exact Tree.leaf p
      · exact Tree.ask h l r
    · intro h
      cases h with
      | leaf p => exact Or.inl p
      | ask mem l r => exact Or.inr ⟨_,mem,l,r⟩

/-- All submenus of an ordered triple, including the empty panel. -/
def subsets : List Nat → List (List Nat)
  | [] => [[]]
  | q :: qs => let rest := subsets qs; rest ++ rest.map (q :: ·)

def fixed (t : Nat → Nat) (menu : List Nat) (d : Nat) : Bool :=
  (subsets menu).any fun qs => qs.length ≤ d && separates t worlds qs

theorem subsets_iff (qs menu : List Nat) :
    qs ∈ subsets menu ↔ qs.Sublist menu := by
  induction menu generalizing qs with
  | nil => simp [subsets]
  | cons a m ih =>
    simp only [subsets, List.mem_append, List.mem_map, List.sublist_cons_iff, ih]
    constructor
    · rintro (p | ⟨r,h,e⟩)
      · exact Or.inl p
      exact Or.inr ⟨r,e.symm,h⟩
    · rintro (p | ⟨r,e,h⟩)
      · exact Or.inl p
      exact Or.inr ⟨r,h,e.symm⟩

theorem fixed_iff_sublist (t : Nat → Nat) (m : List Nat) (d : Nat) :
    fixed t m d = true ↔
      ∃ qs : List Nat, qs.Sublist m ∧ qs.length ≤ d ∧
        ∀ x ∈ worlds, ∀ y ∈ worlds, t x ≠ t y → ∃ q ∈ qs, answer q x ≠ answer q y := by
  simp only [fixed, List.any_eq_true, subsets_iff, Bool.and_eq_true, decide_eq_true_eq,
    hits_iff]

/-- Unlimited adaptive repetitions cannot separate a conflicting pair if
    every available deterministic test gives them the same answer. -/
theorem tree_requires_separation {t : Nat → Nat} {m ws : List Nat} {d : Nat}
    (tree : Tree t m ws d) : separates t ws m = true := by
  rw [hits_iff]
  induction tree with
  | leaf agree =>
    intro x hx y hy ne
    exact (ne (agree x hx y hy)).elim
  | @ask s n q mem _ _ ih0 ih1 =>
    intro x hx y hy ne
    by_cases same : answer q x = answer q y
    · cases h : answer q y with
      | false => exact ih0 x (by simp [child,hx,same,h]) y (by simp [child,hy,h]) ne
      | true => exact ih1 x (by simp [child,hx,same,h]) y (by simp [child,hy,h]) ne
    · exact ⟨q,mem,same⟩

/-- Asking each available question once suffices whenever the full
    menu separates all conflicts. Hence a length-three cutoff is exact. -/
theorem separation_suffices (t : Nat → Nat) (m ws qs : List Nat)
    (sub : ∀ q ∈ qs, q ∈ m) (sep : separates t ws qs = true) :
    Tree t m ws qs.length := by
  induction qs generalizing ws with
  | nil =>
    apply Tree.leaf
    simpa [separates] using sep
  | cons q qs ih =>
    have rest : ∀ j ∈ qs, j ∈ m := fun j hj => sub j (by simp [hj])
    have step (b : Bool) : Tree t m (child ws q b) qs.length := by
      apply ih _ rest
      rw [hits_iff] at sep ⊢
      intro x hx y hy ne
      simp only [child,List.mem_filter,beq_iff_eq] at hx hy
      obtain ⟨j,hj,diff⟩ := sep x hx.1 y hy.1 ne
      rcases List.mem_cons.mp hj with rfl | h
      · exact (diff (hx.2.trans hy.2.symm)).elim
      · exact ⟨j,h,diff⟩
    exact Tree.ask (sub q (by simp)) (step false) (step true)

theorem any_depth_iff (t : Nat → Nat) (m ws : List Nat) :
    (∃ d, Tree t m ws d) ↔ Tree t m ws m.length := by
  constructor
  · rintro ⟨_,tree⟩
    exact separation_suffices t m ws m (fun _ h => h) (tree_requires_separation tree)
  · exact fun h => ⟨_,h⟩

def firstCost (works : Nat → Bool) : Option Nat := [0,1,2,3].find? works

def costs (m : List Nat) : List (Option Nat) :=
  [firstCost (fixed exactTier m), firstCost (search exactTier m worlds),
   firstCost (fixed reachesTwo m), firstCost (search reachesTwo m worlds)]

/-- Exact fixed, exact adaptive, threshold fixed, threshold adaptive. -/
theorem registered_gap :
    costs [3,1,4] = [some 3,some 2,some 1,some 1] := by decide

theorem adaptive_minimum :
    Tree exactTier [3,1,4] worlds 2 ∧ ¬ Tree exactTier [3,1,4] worlds 1 := by
  rw [← search_iff, ← search_iff]
  decide

theorem threshold_only :
    costs [3,3,3] = [none,none,some 1,some 1] ∧
    costs [5,5,5] = [none,none,none,none] := by decide

end DiffusionEvidence.Panel

#print axioms DiffusionEvidence.Panel.targets
#print axioms DiffusionEvidence.Panel.hits_iff
#print axioms DiffusionEvidence.Panel.search_iff
#print axioms DiffusionEvidence.Panel.registered_gap
#print axioms DiffusionEvidence.Panel.adaptive_minimum
#print axioms DiffusionEvidence.Panel.threshold_only
#print axioms DiffusionEvidence.Panel.subsets_iff
#print axioms DiffusionEvidence.Panel.fixed_iff_sublist
#print axioms DiffusionEvidence.Panel.tree_requires_separation
#print axioms DiffusionEvidence.Panel.separation_suffices
#print axioms DiffusionEvidence.Panel.any_depth_iff
