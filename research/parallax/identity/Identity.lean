import Std

/-!
PARALLAX — The Geometry of Epistemic Identity

The observer sees time indices and reports of difference. The state
names below are hidden semantic witnesses. One fixed deterministic step
is applied repeatedly. No inverse or return oracle is given.
-/
namespace Identity

structure Trace where
  atTime : Nat → Nat
  step : ∀ i j, atTime i = atTime j → atTime (i+1) = atTime (j+1)

variable {x y : Trace} {a n N : Nat}

def First (x : Trace) (a n : Nat) :=
  a < n ∧ x.atTime a = x.atTime n ∧
  ∀ i j, i < n → j < n → x.atTime i = x.atTime j → i = j

/-- Among positions 0 through N there must be a repeat. -/
def Bounded (x : Trace) (N : Nat) :=
  ∃ i j, i < j ∧ j ≤ N ∧ x.atTime i = x.atTime j

def Refines (y x : Trace) :=
  ∀ i j, y.atTime i = y.atTime j → x.atTime i = x.atTime j

theorem first_exists (h : Bounded x N) : ∃ a n, n ≤ N ∧ First x a n := by
  induction N with
  | zero => obtain ⟨i,j,lt,le,_⟩ := h; omega
  | succ N ih =>
    by_cases small : Bounded x N
    · obtain ⟨a,n,le,f⟩ := ih small
      exact ⟨a,n,by omega,f⟩
    obtain ⟨a,n,lt,le,e⟩ := h
    refine ⟨a,n,le,lt,e,?_⟩
    intro i j hi hj eq
    rcases Nat.lt_trichotomy i j with l | r | g
    · exact (small ⟨i,j,l,by omega,eq⟩).elim
    · exact r
    · exact (small ⟨j,i,g,by omega,eq.symm⟩).elim

theorem shift (h : x.atTime a = x.atTime n) (d : Nat) :
    x.atTime (a+d) = x.atTime (n+d) := by
  induction d with
  | zero => exact h
  | succ d ih => exact x.step _ _ ih

/-- Two paths with a common collision reduce in lockstep to earlier indices. -/
theorem rewind (lt : a < n) (e : x.atTime a = x.atTime n)
    (f : y.atTime a = y.atTime n) (t : Nat) :
    ∃ i, i < n ∧ x.atTime i = x.atTime t ∧ y.atTime i = y.atTime t := by
  induction t using Nat.strongRecOn with
  | ind t ih =>
    by_cases before : t < n
    · exact ⟨t,before,rfl,rfl⟩
    obtain ⟨i,hi,u,v⟩ := ih (a + (t-n)) (by omega)
    have sum : n + (t-n) = t := by omega
    exact ⟨i, hi, u.trans ((shift e (t-n)).trans (congrArg x.atTime sum)), v.trans ((shift f (t-n)).trans (congrArg y.atTime sum))⟩

/-- One equality determines whether every equality of x holds in y. -/
theorem refinement_iff (h : First x a n) :
    Refines x y ↔ y.atTime a = y.atTime n := by
  refine ⟨fun sub => sub a n h.2.1, ?_⟩
  intro e i j eq
  obtain ⟨p,hp,xp,yp⟩ := rewind h.1 h.2.1 e i
  obtain ⟨q,hq,xq,yq⟩ := rewind h.1 h.2.1 e j
  have pq := h.2.2 p q hp hq (xp.trans (eq.trans xq.symm))
  exact yp.symm.trans ((congrArg y.atTime pq).trans yq)

/-- The full difference record through a horizon, used only for the
best-case information bound. Silence never serves as a positive label. -/
def Preserves (x y : Trace) (horizon : Nat) :=
  ∀ i j, i < j → j ≤ horizon → x.atTime i ≠ x.atTime j → y.atTime i ≠ y.atTime j

theorem cutoff (hy : Bounded y N) :
    Preserves x y N ↔ Refines y x := by
  constructor
  · intro p
    obtain ⟨b,m,le,f⟩ := first_exists hy
    exact (refinement_iff f).mpr (Classical.byContradiction
      fun ne => p b m f.1 le ne f.2.1)
  · exact fun sub i j _ _ ne eq => ne (sub i j eq)

theorem saturated (h : First x a N) (hy : Bounded y N) (sub : Refines y x) :
    Refines x y := by
  obtain ⟨b,m,lt,le,eq⟩ := hy
  have e := sub b m eq
  have last : m = N := by
    apply Classical.byContradiction
    intro ne
    have := h.2.2 b m (by omega) (by omega) e
    omega
  subst m
  have same := h.2.2 b a lt h.1 (e.trans h.2.1.symm)
  exact (refinement_iff h).mpr (same ▸ eq)

/-- Prepend a fresh state, without assuming that the original orbit is reversible. -/
def delay (x : Trace) : Trace where
  atTime
    | 0 => 0
    | i+1 => x.atTime i + 1
  step := by
    intro i j h
    cases i <;> cases j <;> simp at h ⊢
    exact x.step _ _ h

theorem delay_refines (x : Trace) : Refines (delay x) x := by
  intro i j h
  cases i <;> cases j <;> simp [delay] at h ⊢
  exact x.step _ _ h

theorem delay_first (h : First x a n) : First (delay x) (a+1) (n+1) := by
  refine ⟨by have := h.1; omega, congrArg Nat.succ h.2.1, ?_⟩
  intro i j hi hj eq
  cases i <;> cases j <;> simp [delay] at eq ⊢
  exact h.2.2 _ _ (by omega) (by omega) eq

/-- Exact identification from all differences through N is possible
precisely when the first repeat saturates the external bound. -/
theorem identification_iff (h : First x a n) (le : n ≤ N) :
    (∀ y, Bounded y N → Preserves x y N → Refines x y) ↔ n = N := by
  constructor
  · intro recover
    apply Classical.byContradiction
    intro ne
    have f := delay_first h
    have bd : Bounded (delay x) N := ⟨a+1,n+1,f.1,by omega,f.2.1⟩
    have e := recover (delay x) bd ((cutoff bd).mpr (delay_refines x)) a n h.2.1
    have := f.2.2 a n (by have := h.1; omega) (by omega) e
    have := h.1
    omega
  · rintro rfl y bd p
    exact saturated h bd ((cutoff bd).mp p)


/-- Mere finiteness gives no positive identity. Even with the entire
infinite difference record, any two different times can be split in
a larger but still finite orbit. -/
theorem no_known_bound (h : First x a n) {i j : Nat} (lt : i < j) :
    ∃ y M, Bounded y M ∧ Refines y x ∧ y.atTime i ≠ y.atTime j := by
  have extend (k : Nat) : ∃ y, First y (a+k) (n+k) ∧ Refines y x := by
    induction k with
    | zero => exact ⟨x,h,fun _ _ e => e⟩
    | succ k ih =>
      obtain ⟨y,f,sub⟩ := ih
      exact ⟨delay y,delay_first f,fun u v e => sub u v (delay_refines y u v e)⟩
  obtain ⟨y,f,sub⟩ := extend (j+1)
  exact ⟨y,n+(j+1),⟨_,_,f.1,Nat.le_refl _,f.2.1⟩,sub,
    fun e => Nat.ne_of_lt lt (f.2.2 i j (by omega) (by omega) e)⟩

/- Canonical representative for any valid first collision (a,n). -/
def tick (a n s : Nat) := if s + 1 = n then a else s + 1

def visit (a n : Nat) : Nat → Nat
  | 0 => 0
  | t+1 => tick a n (visit a n t)

def orbit (a n : Nat) : Trace where
  atTime := visit a n
  step := fun _ _ e => congrArg (tick a n) e

theorem initial (a : Nat) {t : Nat} (lt : t < n) : visit a n t = t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    simp only [visit, tick, ih (by omega)]
    exact if_neg (by omega)

theorem canonical (lt : a < n) : First (orbit a n) a n := by
  refine ⟨lt, ?_, ?_⟩
  · change visit a n a = visit a n n
    rw [initial a lt]
    cases n with
    | zero => omega
    | succ n => simp [visit, tick, initial a (Nat.lt_succ_self n)]
  · intro i j hi hj e
    change visit a n i = visit a n j at e
    rwa [initial a hi, initial a hj] at e

theorem sharp {b : Nat} (ha : a < N) (hb : b < N) (ne : a ≠ b) :
    Preserves (orbit a N) (orbit b N) (N-1) ∧
    Preserves (orbit b N) (orbit a N) (N-1) ∧
    ¬ Refines (orbit a N) (orbit b N) := by
  have x := canonical ha
  have y := canonical hb
  refine ⟨?_,?_,?_⟩
  · intro i j lt le _ e
    exact (Nat.ne_of_lt lt) (y.2.2 i j (by omega) (by omega) e)
  · intro i j lt le _ e
    exact (Nat.ne_of_lt lt) (x.2.2 i j (by omega) (by omega) e)
  · intro sub
    exact ne (y.2.2 a b ha hb ((sub a N x.2.1).trans y.2.1.symm))

abbrev Pair := Nat × Nat
abbrev Panel := List (List Pair)

def clash (x : Trace) (s : List Pair) :=
  s.any fun p => x.atTime p.1 == x.atTime p.2

def cost (x : Trace) (r : Panel) := r.countP (clash x)

theorem cost_mono (sub : Refines x y) (r : Panel) : cost x r ≤ cost y r := by
  unfold cost
  induction r with
  | nil => exact Nat.le_refl _
  | cons s r ih =>
    have imp : clash x s = true → clash y s = true := by
      intro h
      obtain ⟨p, hp, e⟩ := List.any_eq_true.mp h
      exact List.any_eq_true.mpr ⟨p, hp, beq_iff_eq.mpr (sub _ _ (beq_iff_eq.mp e))⟩
    rw [List.countP_cons, List.countP_cons]
    by_cases c : clash x s = true
    · simp only [c, imp c, ↓reduceIte]; omega
    · rw [if_neg c]; omega

/-- An equality test with only N candidates. To force an equality, candidates using all N
states suffice. To force a difference, smaller candidates still matter. -/
theorem frontier (r : Panel) (f i j : Nat) :
    (∀ x, Bounded x N → cost x r ≤ f → x.atTime i = x.atTime j) ↔
    (∀ a, a < N → cost (orbit a N) r ≤ f → visit a N i = visit a N j) := by
  constructor
  · intro all a lt ok
    exact all (orbit a N) ⟨a,N,lt,Nat.le_refl _,(canonical lt).2.1⟩ ok
  · intro front x bd ok
    obtain ⟨a,n,le,h⟩ := first_exists bd
    clear bd
    induction dist : N - n generalizing x a n with
    | zero =>
      have e : n = N := by omega
      subst n
      have sub := (refinement_iff (canonical h.1)).mpr h.2.1
      exact sub i j (front a h.1 (Nat.le_trans (cost_mono sub r) ok))
    | succ k ih =>
      have sub := delay_refines x
      exact sub i j (ih (delay x) (Nat.le_trans (cost_mono sub r) ok)
        (a+1) (n+1) (by omega) (delay_first h) (by omega))

/-- Every admissible equality pattern has a finite canonical representative
with exactly the same set of source contradictions. -/
theorem finite_search (r : Panel) :
    (∃ x, Bounded x N ∧ cost x r ≤ n ∧ Refines x y ∧ Refines y x) ↔
    (∃ a m, a < m ∧ m ≤ N ∧ cost (orbit a m) r ≤ n ∧
      Refines (orbit a m) y ∧ Refines y (orbit a m)) := by
  constructor
  · rintro ⟨x, bd, ok, xy, yx⟩
    obtain ⟨a,m,le,h⟩ := first_exists bd
    have sub := (refinement_iff (canonical h.1)).mpr h.2.1
    have sup := (refinement_iff h).mpr (canonical h.1).2.1
    exact ⟨a,m,h.1,le,Nat.le_trans (cost_mono sub r) ok,
      fun i j e => xy i j (sub i j e), fun i j e => sup i j (yx i j e)⟩
  · rintro ⟨a,m,lt,le,ok,xy,yx⟩
    exact ⟨orbit a m,⟨a,m,lt,le,(canonical lt).2.1⟩,ok,xy,yx⟩

namespace Six

def reports : Panel := [[(5,8)], [(5,9)], [(5,20)], [(5,25)]]

theorem feasible : cost (orbit 0 6) reports = 0 := by decide

theorem unique_table : ∀ a m : Fin 7, a.val < m.val →
    cost (orbit a.val m.val) reports ≤ 1 → a.val = 0 ∧ m.val = 6 := by
  decide

theorem recover_all (bd : Bounded x 6) (ok : cost x reports ≤ 1) :
    Refines x (orbit 0 6) ∧ Refines (orbit 0 6) x := by
  have refl : Refines x x := fun _ _ h => h
  obtain ⟨a,m,lt,le,okTable,sub,sup⟩ :=
    (finite_search (N := 6) (n := 1) (y := x) reports).mp ⟨x,bd,ok,refl,refl⟩
  obtain ⟨ha,hm⟩ := unique_table ⟨a,by omega⟩ ⟨m,by omega⟩ lt okTable
  change a = 0 at ha
  change m = 6 at hm
  subst a; subst m
  exact ⟨sup,sub⟩

theorem return_forced (bd : Bounded x 6) (ok : cost x reports ≤ 1) :
    x.atTime 0 = x.atTime 6 :=
  (recover_all bd ok).2 0 6 (by decide)

theorem slack_witness :
    cost (orbit 0 7) reports ≤ 1 ∧ (orbit 0 7).atTime 0 ≠ (orbit 0 7).atTime 6 := by
  decide

theorem grouped_witness :
    cost (orbit 0 4) [[(5,9),(5,25)],[(5,8)],[(5,20)]] ≤ 1 ∧
    (orbit 0 4).atTime 0 ≠ (orbit 0 4).atTime 6 := by decide

/- A matching lower bound, for clean panels with one comparison per
source. Either delayed rival contradicts the requested equality 0 = 6.
A single true inequality on the six-cycle cannot refute both rivals. -/
def cycle (p : Nat) : Trace where
  atTime := fun t => t % p
  step := by
    intro i j h
    rw [Nat.add_mod i, Nat.add_mod j, h]

def rival (p : Nat) := delay (cycle p)

theorem disjoint_hits (i j : Nat) (clean : (cycle 6).atTime i ≠ (cycle 6).atTime j) :
    (rival 2).atTime i = (rival 2).atTime j →
    (rival 3).atTime i ≠ (rival 3).atTime j := by
  cases i <;> cases j <;> simp [rival, delay, cycle] at clean ⊢ <;> omega

def singles (ps : List Pair) : Panel := ps.map fun p => [p]

theorem count_bound (ps : List Pair)
    (clean : ∀ p ∈ ps, (cycle 6).atTime p.1 ≠ (cycle 6).atTime p.2) :
    cost (rival 2) (singles ps) + cost (rival 3) (singles ps) ≤ ps.length := by
  induction ps with
  | nil => exact Nat.le_refl _
  | cons p ps ih =>
    have noBoth := disjoint_hits _ _ (clean p List.mem_cons_self)
    have tail := ih fun q h => clean q (List.mem_cons_of_mem p h)
    simp only [cost, singles, List.map_cons, List.countP_cons, List.length_cons,
      clash, List.any_cons, List.any_nil, Bool.or_false, beq_iff_eq] at tail ⊢
    split <;> split <;> omega

theorem minimum_sources (ps : List Pair) (faults : Nat)
    (clean : ∀ p ∈ ps, (cycle 6).atTime p.1 ≠ (cycle 6).atTime p.2)
    (forceReturn : ∀ x, Bounded x 6 → cost x (singles ps) ≤ faults →
      x.atTime 0 = x.atTime 6) :
    2 * (faults + 1) ≤ ps.length := by
  have two : ¬ cost (rival 2) (singles ps) ≤ faults := by
    intro ok
    exact (show (rival 2).atTime 0 ≠ (rival 2).atTime 6 by decide)
      (forceReturn _ ⟨1,3,by decide,by decide,by decide⟩ ok)
  have three : ¬ cost (rival 3) (singles ps) ≤ faults := by
    intro ok
    exact (show (rival 3).atTime 0 ≠ (rival 3).atTime 6 by decide)
      (forceReturn _ ⟨1,4,by decide,by decide,by decide⟩ ok)
  have := count_bound ps clean
  omega

/-- Two comparisons with separate sources per copy. The theorem is
conditional on receiving these reports, with no delivery guarantee. -/
def panel (f : Nat) : List Pair :=
  List.replicate (f+1) (5,25) ++ List.replicate (f+1) (5,20)

theorem panel_size (f : Nat) : (panel f).length = 2 * (f + 1) := by
  simp [panel, Nat.two_mul]

theorem panel_clean (f : Nat) :
    ∀ p ∈ panel f, (cycle 6).atTime p.1 ≠ (cycle 6).atTime p.2 := by
  intro p hp
  simp [panel] at hp
  rcases hp with rfl | rfl <;> decide

theorem copies (p : Pair) (k : Nat) (h : x.atTime p.1 = x.atTime p.2) :
    cost x (singles (List.replicate k p)) = k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    simp only [cost, singles] at ih ⊢
    rw [List.replicate_succ, List.map_cons, List.countP_cons, ih]
    simp [clash, h]

theorem frontier_check : ∀ a : Fin 6,
    (orbit a.val 6).atTime 5 ≠ (orbit a.val 6).atTime 25 →
    (orbit a.val 6).atTime 5 ≠ (orbit a.val 6).atTime 20 →
    visit a.val 6 0 = visit a.val 6 6 := by decide

theorem optimal (f : Nat) :
    ∀ x, Bounded x 6 → cost x (singles (panel f)) ≤ f → x.atTime 0 = x.atTime 6 := by
  apply (frontier _ _ _ _).mpr
  intro a lt ok
  have split : cost (orbit a 6) (singles (List.replicate (f+1) (5,25))) +
      cost (orbit a 6) (singles (List.replicate (f+1) (5,20))) ≤ f := by
    simpa only [panel, singles, cost, List.map_append, List.countP_append] using ok
  apply frontier_check ⟨a,lt⟩
  · intro eq
    have := copies (x := orbit a 6) (5,25) (f+1) eq
    omega
  · intro eq
    have := copies (x := orbit a 6) (5,20) (f+1) eq
    omega

end Six
end Identity

#print axioms Identity.first_exists
#print axioms Identity.shift
#print axioms Identity.rewind
#print axioms Identity.refinement_iff
#print axioms Identity.cutoff
#print axioms Identity.saturated
#print axioms Identity.delay_refines
#print axioms Identity.delay_first
#print axioms Identity.identification_iff
#print axioms Identity.no_known_bound
#print axioms Identity.initial
#print axioms Identity.canonical
#print axioms Identity.sharp
#print axioms Identity.cost_mono
#print axioms Identity.frontier
#print axioms Identity.finite_search
#print axioms Identity.Six.feasible
#print axioms Identity.Six.unique_table
#print axioms Identity.Six.recover_all
#print axioms Identity.Six.return_forced
#print axioms Identity.Six.slack_witness
#print axioms Identity.Six.grouped_witness
#print axioms Identity.Six.disjoint_hits
#print axioms Identity.Six.count_bound
#print axioms Identity.Six.minimum_sources
#print axioms Identity.Six.panel_size
#print axioms Identity.Six.panel_clean
#print axioms Identity.Six.copies
#print axioms Identity.Six.frontier_check
#print axioms Identity.Six.optimal
