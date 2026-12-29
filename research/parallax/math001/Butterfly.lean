-- Copyright 2026 David Turturean (adapted portions), Apache-2.0.
-- Modified for Open Recursion. See NOTICE-PSI and PROOF.md.
import Accounting
import AaronsonAmbainis.DetDefs

/-!
A compressed parity proof of the butterfly construction. P is the first
mark and Q the second. A column contributes X j for a mandatory mark,
1 + X j for an optional mark. See PROOF.md for the path and scope.
-/
noncomputable section
namespace Butterfly
open AaronsonAmbainis Finset MvPolynomial Equiv
variable {ι : Type} [Fintype ι] [DecidableEq ι]

def second (x y : Cube ι) (j : ι) : R ι :=
  if x j = y j then X j else 1 + X j

def first (w : Finset ι) (x u : Cube ι) (j : ι) : R ι :=
  if j ∈ w then if x j = u j then 1 + X j else X j
  else if x j = u j then 1 else 0

def lastMark (w : Finset ι) (x y : Cube ι) (j : ι) : R ι :=
  if j ∈ w then if x j = y j then 0 else 1 else second x y j

omit [Fintype ι] in
set_option maxHeartbeats 1000000 in
lemma cell (w : Finset ι) (x y : Cube ι) (j : ι) :
    (∑ b : Bool,
      (if j ∈ w then (if x j = b then 1 + X j else X j : R ι)
       else if x j = b then 1 else 0) *
      (if b = y j then X j else 1 + X j)) = lastMark w x y j := by
  have h (z : R ι) : (1+z)*(1+z) + z*z = 1 := by
    rw [mul_add, mul_one, add_mul, one_mul, add_assoc, add_assoc, add_assoc z (z*z), twice, add_zero,
        twice, add_zero]
  by_cases hj : j ∈ w <;> cases hx : x j <;> cases hy : y j <;>
    simp [lastMark, second, hj, hx, hy] <;>
    first | rw [mul_comm, twice] | exact h (X j) | rw [add_comm]; exact h (X j)

variable (g : Cube ι → Bool)
def plain (x y : Ones g) := ∏ j, second x.val y.val j
def frame (A : Cube ι → Finset ι) (x u : Ones g) := ∏ j, first (A x.val) x.val u.val j
def finalRow (A : Cube ι → Finset ι) (x y : Ones g) := ∏ j, lastMark (A x.val) x.val y.val j

lemma collapse (A : Cube ι → Finset ι) (hA : ∀ x : Ones g, IsWing g x.1 (A x.1))
    (x y : Ones g) :
    (∑ u : Ones g, frame g A x u * plain g u y) = finalRow g A x y := by
  let F (u : Cube ι) := (∏ j, first (A x.1) x.1 u j) * ∏ j, second u y.1 j
  have zero (u : Cube ι) (hu : ¬ g u = true) : F u = 0 := by
    have he : ¬ diffSet x.1 u ⊆ A x.1 := by
      intro sub
      apply hu
      have ht := hA x _ sub
      have eq : flipSet x.val (diffSet x.val u) = u := by
        funext j
        simp only [flipSet, diffSet, mem_filter, mem_univ, true_and]
        cases x.val j <;> cases u j <;> simp
      rwa [eq] at ht
    obtain ⟨j,hj,hw⟩ := Finset.not_subset.mp he
    have hn : x.1 j ≠ u j := (mem_filter.mp hj).2
    dsimp [F]
    rw [prod_eq_zero (mem_univ j) (show first (A x.1) x.1 u j = 0 by simp [first,hw,hn]),zero_mul]
  change (∑ u : Ones g, F u.val) = _
  have hs := Fintype.sum_subtype_add_sum_subtype (fun u => g u = true) F
  rw [sum_eq_zero (s := univ) (f := fun u : {u // ¬ g u = true} => F u.val)
        (fun u _ => zero u.val u.property), add_zero] at hs
  rw [hs]
  unfold finalRow
  simp_rw [← cell, Fintype.prod_sum]
  exact sum_congr rfl fun u _ => by dsimp [F]; rw [← prod_mul_distrib]; rfl

lemma diag (w : Ones g → Ones g → R ι) (h : R ι →+* ZMod 2)
    (hw : ∀ x u, h (w x u) = if x = u then 1 else 0) :
    h (tally w) = 1 := by
  unfold tally
  simp only [map_sum,map_prod,hw]
  rw [sum_eq_single (Equiv.refl (Ones g))]
  · simp
  · intro y _ ne
    have hx : ∃ x, x ≠ y x := by
      by_contra! hn
      exact ne (Equiv.ext fun x => (hn x).symm)
    obtain ⟨x,hx⟩ := hx
    exact prod_eq_zero (mem_univ x) (if_neg hx)
  · simp

omit [DecidableEq ι] in
lemma coordinateDiag (x u : Ones g) (f : ι → ZMod 2)
    (hf : ∀ j, f j = if x.val j = u.val j then 1 else 0) :
    ∏ j, f j = if x = u then 1 else 0 := by
  by_cases h : x = u
  · subst u; simp [hf]
  rw [if_neg h]
  have hn : ∃ i, x.val i ≠ u.val i := by
    by_contra! e; exact h (Subtype.ext (funext e))
  obtain ⟨i,hi⟩ := hn
  exact prod_eq_zero (mem_univ i) (by simp [hf, hi])

lemma nonempty : (tally (plain g)).support.Nonempty := by
  have hd := diag g (plain g) (eval (fun _ => 1)) (by
    intro x u
    rw [plain,map_prod]
    apply coordinateDiag
    intro j
    split_ifs with h <;> simp [second,h,show (1:ZMod 2)+1=0 by decide])
  rw [nonempty_iff_ne_empty]
  intro he
  rw [support_eq_empty.mp he,map_zero] at hd
  exact zero_ne_one hd

lemma persists (m : ι →₀ ℕ) (hm : m ∈ (tally (plain g)).support)
    (hmin : ∀ b ∈ (tally (plain g)).support, ∑ i, m i ≤ ∑ i, b i)
    (A : Cube ι → Finset ι) (hA : ∀ x : Ones g, IsWing g x.1 (A x.1)) :
    m ∈ (tally (finalRow g A)).support := by
  have hf := diag g (frame g A) constantCoeff (by
    intro x u
    rw [frame,map_prod]
    apply coordinateDiag
    intro j
    by_cases hj : j ∈ A x.1 <;> by_cases he : x.val j = u.val j <;> simp [first,hj,he])
  have eq : finalRow g A = fun x y => ∑ u, frame g A x u * plain g u y :=
    funext fun x => funext fun y => (collapse g A hA x y).symm
  rw [eq,splitTally,mem_support_iff,keep _ _ hf m hmin]
  exact mem_support_iff.mp hm

omit [Fintype ι] in
lemma perCell (w : Finset ι) (x y : Cube ι) (j : ι) (a : ι →₀ ℕ)
    (ha : a ∈ (lastMark w x y j).support) :
    (if y j = x j then 1 else 0) ≤ a j ∧ a j ≤ (if j ∉ w then 1 else 0) ∧
    (∀ i, i ≠ j → a i = 0) := by
  by_cases hw : j ∈ w <;> by_cases h : x j = y j
  · simp [lastMark,hw,h] at ha
  · have hz : a = 0 := by simpa [lastMark,hw,h] using ha
    simp [hz,Ne.symm h,hw]
  · have hz : a = Finsupp.single j 1 := by
      have hx : a ∈ (X j : R ι).support := by simpa [lastMark,hw,second,h] using ha
      rwa [support_X,mem_singleton] at hx
    simp [hz,h,hw]; intro i hi; simp [hi]
  · have hs : a ∈ ((1 : R ι) + X j).support := by simpa [lastMark,hw,second,h] using ha
    have hm := support_add hs
    simp only [support_one,support_X,mem_union,mem_singleton] at hm
    rcases hm with rfl|rfl
    · simp [Ne.symm h,hw]
    · simp [Ne.symm h,hw]; intro i hi; simp [hi]

lemma perRow (A : Cube ι → Finset ι) (x y : Ones g) (j : ι)
    (a : ι →₀ ℕ) (ha : a ∈ (finalRow g A x y).support) :
    (if y.val j = x.val j then 1 else 0) ≤ a j ∧
    a j ≤ (if j ∉ A x.val then 1 else 0) := by
  have ht := interval univ (lastMark (A x.val) x.val y.val) j
    (fun i => if j = i then (if y.val j = x.val j then 1 else 0) else 0)
    (fun i => if j = i then (if j ∉ A x.val then 1 else 0) else 0)
    (by
      intro i _ u hu
      obtain ⟨hl,hh,ho⟩ := perCell _ _ _ _ _ hu
      by_cases he : j = i
      · subst i; simpa using And.intro hl hh
      · simp [he,ho j he]) a ha
  simpa using ht

lemma extract (A : Cube ι → Finset ι) (m : ι →₀ ℕ) (hm : m ∈ (tally (finalRow g A)).support) :
    ∃ y : Perm (Ones g), (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (y x).1) ∧
      ∀ j, (univ.filter fun x : Ones g => (y x).1 j = x.1 j).card ≤ m j ∧
        m j ≤ (univ.filter fun x : Ones g => j ∉ A x.1).card := by
  unfold tally at hm
  obtain ⟨y,_,hy⟩ := mem_biUnion.mp (support_sum hm)
  refine ⟨y,?_,?_⟩
  · intro x j hj
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    intro he
    have hz : finalRow g A x (y x) = 0 :=
      prod_eq_zero (mem_univ j) (by simp [lastMark,hj,he])
    rw [prod_eq_zero (mem_univ x) hz] at hy
    simp at hy
  · intro j
    simpa only [sum_boole, Nat.cast_id] using interval univ (fun x => finalRow g A x (y x)) j
      (fun x => if (y x).1 j = x.1 j then 1 else 0)
      (fun x => if j ∉ A x.1 then 1 else 0) (fun x _ => perRow g A x (y x) j) m hy

def force (j : ι) (x : Cube ι) : Finset ι := if g (flipSet x {j}) then {j} else ∅

omit [Fintype ι] in
lemma forceWing (j : ι) (x : Ones g) : IsWing g x.val (force g j x.val) := by
  intro s hs
  have sub : s ⊆ {j} := hs.trans (by unfold force; split <;> simp)
  by_cases hj : j ∈ s
  · have he := Subset.antisymm sub (singleton_subset_iff.mpr hj)
    subst s
    unfold force at hs
    split at hs
    · assumption
    · simp at hs
  · have he : s = ∅ := eq_empty_of_forall_notMem (fun i hi => hj (mem_singleton.mp (sub hi) ▸ hi))
    rw [he,show flipSet x.val ∅ = x.val by funext i; simp [flipSet]]; exact x.property

lemma forcedCap (j : ι) :
    (univ.filter fun x : Ones g => j ∉ force g j x.val).card = bdry g j := by
  unfold bdry
  refine Finset.card_bij (fun x _ => x.val) ?_ (fun _ _ _ _ h => Subtype.ext h) ?_
  · intro x hx
    have h := (mem_filter.mp hx).2
    cases hh : g (flipSet x.val {j}) <;> simp_all [force,x.property]
  · intro u hu
    obtain ⟨h,h'⟩ := (mem_filter.mp hu).2
    exact ⟨⟨u,h⟩, mem_filter.mpr ⟨mem_univ _, by change j ∉ force g j u; simp [force,h']⟩,rfl⟩

/-- PSI Theorem 3.1 without either determinant premise. -/
theorem constructive (A : Cube ι → Finset ι) (hA : ∀ x : Ones g, IsWing g x.1 (A x.1)) :
    ∃ τ : Equiv.Perm (Ones g), (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (τ x).1) ∧
      ∀ j, (univ.filter fun x : Ones g => (τ x).1 j = x.1 j).card ≤ bdry g j := by
  obtain ⟨m,hm,hmin⟩ := Finset.exists_min_image _ (fun a : ι →₀ ℕ => ∑ i, a i) (nonempty g)
  have allW := fun W hw => extract g W m (persists g m hm hmin W hw)
  obtain ⟨τ,hw,hτ⟩ := allW A hA
  refine ⟨τ, hw, fun j => ?_⟩
  obtain ⟨_,_,hj⟩ := allW (force g j) (forceWing g j)
  exact (hτ j).1.trans ((hj j).2.trans_eq (forcedCap g j))

#print axioms constructive
end Butterfly
end
