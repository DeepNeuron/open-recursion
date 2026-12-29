import Std

/- PARALLAX • The Governance Value of Knowledge. Synthetic ordinal comparisons.
   No data collection, operational permissions or release mechanism. -/
namespace GovernanceValue

structure Outcome where
  knowledge : Nat
  governance : Nat
  capability : Nat
  diffusion : Nat

/-- First argument is the candidate B. Second is the matched baseline A. -/
def Better (b a : Outcome) : Prop :=
  a.knowledge ≤ b.knowledge ∧ a.governance ≤ b.governance ∧
  b.capability ≤ a.capability ∧ b.diffusion ≤ a.diffusion ∧
  (a.knowledge < b.knowledge ∨ a.governance < b.governance ∨
   b.capability < a.capability ∨ b.diffusion < a.diffusion)

instance (b a : Outcome) : Decidable (Better b a) := by unfold Better; infer_instance

/-- Move costs to opposite sides so subtraction never truncates. -/
def Unanimous (b a : Outcome) : Prop :=
  ∀ k g c d : Nat, 0 < k → 0 < g → 0 < c → 0 < d →
    k*a.knowledge + g*a.governance + c*b.capability + d*b.diffusion <
    k*b.knowledge + g*b.governance + c*a.capability + d*a.diffusion

private theorem scale {x y w : Nat} (h : x < y) : w*x + w ≤ w*y := by
  simpa only [Nat.mul_succ] using Nat.mul_le_mul_left w (Nat.succ_le_of_lt h)

/-- All four slopes may vary independently without an upper bound.
    The converse builds a finite separating weight for any adverse coordinate. -/
theorem better_iff (b a : Outcome) : Better b a ↔ Unanimous b a := by
  constructor
  · rintro ⟨hk,hg,hc,hd,strict⟩ k g c d pk pg pc pd
    have h1 := Nat.mul_le_mul_left k hk
    have h2 := Nat.mul_le_mul_left g hg
    have h3 := Nat.mul_le_mul_left c hc
    have h4 := Nat.mul_le_mul_left d hd
    rcases strict with h | h | h | h
    · have := scale (w := k) h
      omega
    · have := scale (w := g) h
      omega
    · have := scale (w := c) h
      omega
    · have := scale (w := d) h
      omega
  · intro u
    let m := b.knowledge + b.governance + a.capability + a.diffusion + 1
    have pm : 0 < m := Nat.succ_pos _
    have t := u 1 1 1 1 (by decide) (by decide) (by decide) (by decide)
    have k := u m 1 1 1 pm (by decide) (by decide) (by decide)
    have g := u 1 m 1 1 (by decide) pm (by decide) (by decide)
    have c := u 1 1 m 1 (by decide) (by decide) pm (by decide)
    have d := u 1 1 1 m (by decide) (by decide) (by decide) pm
    simp only [Nat.one_mul] at t k g c d
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · apply Nat.le_of_not_gt; intro h
      have := scale (w := m) h
      omega
    · apply Nat.le_of_not_gt; intro h
      have := scale (w := m) h
      omega
    · apply Nat.le_of_not_gt; intro h
      have := scale (w := m) h
      omega
    · apply Nat.le_of_not_gt; intro h
      have := scale (w := m) h
      omega
    · omega

/-- Ordinal version. Reviewers can leave tradeoffs incomparable.
    Only isolated improvements and transitivity are required. -/
def Responsive (r : Outcome → Outcome → Prop) : Prop :=
  (∀ x y z, r x y → r y z → r x z) ∧
  (∀ k k' g c d, k < k' → r ⟨k',g,c,d⟩ ⟨k,g,c,d⟩) ∧
  (∀ k g g' c d, g < g' → r ⟨k,g',c,d⟩ ⟨k,g,c,d⟩) ∧
  (∀ k g c c' d, c' < c → r ⟨k,g,c',d⟩ ⟨k,g,c,d⟩) ∧
  (∀ k g c d d', d' < d → r ⟨k,g,c,d'⟩ ⟨k,g,c,d⟩)

private theorem responsive_better : Responsive Better := by
  unfold Responsive Better
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> intros <;> (try dsimp at *) <;> omega

private theorem chain {r : Outcome → Outcome → Prop} (h : Responsive r)
    {x y z : Outcome} (xy : x = y ∨ r x y) (yz : y = z ∨ r y z) : x = z ∨ r x z := by
  rcases xy with rfl | a
  · exact yz
  rcases yz with rfl | b
  · exact Or.inr a
  exact Or.inr (h.1 _ _ _ a b)

theorem ordinal_iff (b a : Outcome) :
    Better b a ↔ ∀ r, Responsive r → r b a := by
  constructor
  · rcases a with ⟨k,g,c,d⟩
    rcases b with ⟨u,v,w,z⟩
    intro h r hr
    rcases hr with ⟨tr,hk,hg,hc,hd⟩
    have resp : Responsive r := ⟨tr,hk,hg,hc,hd⟩
    simp only [Better] at h
    have s1 : (⟨u,g,c,d⟩ : Outcome) = ⟨k,g,c,d⟩ ∨ r ⟨u,g,c,d⟩ ⟨k,g,c,d⟩ := by
      rcases Nat.eq_or_lt_of_le h.1 with e | l
      · exact Or.inl (by rw [e])
      exact Or.inr (hk _ _ _ _ _ l)
    have s2 : (⟨u,v,c,d⟩ : Outcome) = ⟨u,g,c,d⟩ ∨ r ⟨u,v,c,d⟩ ⟨u,g,c,d⟩ := by
      rcases Nat.eq_or_lt_of_le h.2.1 with e | l
      · exact Or.inl (by rw [e])
      exact Or.inr (hg _ _ _ _ _ l)
    have s3 : (⟨u,v,w,d⟩ : Outcome) = ⟨u,v,c,d⟩ ∨ r ⟨u,v,w,d⟩ ⟨u,v,c,d⟩ := by
      rcases Nat.eq_or_lt_of_le h.2.2.1 with e | l
      · exact Or.inl (by rw [e])
      exact Or.inr (hc _ _ _ _ _ l)
    have s4 : (⟨u,v,w,z⟩ : Outcome) = ⟨u,v,w,d⟩ ∨ r ⟨u,v,w,z⟩ ⟨u,v,w,d⟩ := by
      rcases Nat.eq_or_lt_of_le h.2.2.2.1 with e | l
      · exact Or.inl (by rw [e])
      exact Or.inr (hd _ _ _ _ _ l)
    rcases chain resp s4 (chain resp s3 (chain resp s2 s1)) with e | p
    · cases e
      omega
    exact p
  · exact fun h => h Better responsive_better

abbrev Pair := Outcome × Outcome

def Robust (worlds : List Pair) : Prop :=
  worlds ≠ [] ∧ ∀ p ∈ worlds, Better p.1 p.2

theorem robust_iff (worlds : List Pair) :
    Robust worlds ↔ worlds ≠ [] ∧ ∀ p ∈ worlds, Unanimous p.1 p.2 := by
  simp only [Robust, better_iff]

/-- One plausible exception (including equality) blocks strict certification. -/
theorem blocker {p : Pair} {ws : List Pair} (mem : p ∈ ws)
    (bad : ¬ Better p.1 p.2) : ¬ Robust ws := fun h => bad (h.2 p mem)

/-- Predicted incremental capability exposure given the whole prior disclosure
    history, evaluated at levels 1,2,3. Values outside this range are ignored. -/
abbrev Profile := Nat → Nat

def Pass (ws : List Profile) (limit i : Nat) : Prop := ∀ w ∈ ws, w i ≤ limit

instance (ws : List Profile) (limit i : Nat) : Decidable (Pass ws limit i) := by
  unfold Pass
  infer_instance

/-- Zero is the fallback. No positive tier follows from absent evidence. -/
def Feasible (ws : List Profile) (cap limit t : Nat) : Prop :=
  t = 0 ∨ (ws ≠ [] ∧ t ≤ cap ∧ t ≤ 3 ∧
    ∀ i, 1 ≤ i → i ≤ t → Pass ws limit i)

def ceiling (ws : List Profile) (cap limit : Nat) : Nat :=
  if ws.isEmpty then 0
  else if Pass ws limit 1 then
    if Pass ws limit 2 then
      if Pass ws limit 3 then min cap 3 else min cap 2
    else min cap 1
  else 0

/-- Exact greatest feasible prefix, including a nonmonotone exposure profile. -/
theorem greatest (ws : List Profile) (cap limit t : Nat) :
    t ≤ ceiling ws cap limit ↔ Feasible ws cap limit t := by
  have small : (∀ i, 1 ≤ i → i ≤ t → Pass ws limit i) →
      ((1 ≤ t → Pass ws limit 1) ∧ (2 ≤ t → Pass ws limit 2) ∧
       (3 ≤ t → Pass ws limit 3)) :=
    fun h => ⟨h 1 (by decide), h 2 (by decide), h 3 (by decide)⟩
  have eqv : Feasible ws cap limit t ↔
      t = 0 ∨ (ws ≠ [] ∧ t ≤ cap ∧ t ≤ 3 ∧
       (1 ≤ t → Pass ws limit 1) ∧ (2 ≤ t → Pass ws limit 2) ∧
       (3 ≤ t → Pass ws limit 3)) := by
    refine or_congr Iff.rfl ⟨?_, ?_⟩
    · rintro ⟨n,h,u,p⟩
      exact ⟨n,h,u,small p⟩
    · rintro ⟨n,h,u,x,y,z⟩
      refine ⟨n,h,u,fun i l r => ?_⟩
      have : i = 1 ∨ i = 2 ∨ i = 3 := by omega
      rcases this with e | e | e
      · subst i; exact x r
      · subst i; exact y r
      · subst i; exact z r
  rw [eqv]
  unfold ceiling
  cases ws with
  | nil => simp
  | cons w ws =>
    by_cases h : Pass (w :: ws) limit 1 <;> by_cases j : Pass (w :: ws) limit 2 <;>
      by_cases k : Pass (w :: ws) limit 3 <;> simp [h,j,k] <;> omega

/-- Enlarging a nonempty panel, raising exposure in a matched possibility,
    tightening tolerance or reducing authority can only lower the ceiling. -/
theorem caution {old new : List Profile} {a b l m : Nat}
    (covered : old ≠ []) (authority : b ≤ a) (threshold : m ≤ l)
    (worse : ∀ x ∈ old, ∃ y ∈ new, ∀ i, 1 ≤ i → i ≤ 3 → x i ≤ y i) :
    ceiling new b m ≤ ceiling old a l := by
  apply (greatest _ _ _ _).mpr
  have h := (greatest new b m _).mp (Nat.le_refl _)
  rcases h with z | ⟨_,cap,top,ok⟩
  · exact Or.inl z
  refine Or.inr ⟨covered, Nat.le_trans cap authority, top, ?_⟩
  intro i lo hi x hx
  obtain ⟨y,hy,e⟩ := worse x hx
  exact Nat.le_trans (e i lo (Nat.le_trans hi top))
    (Nat.le_trans (ok i lo hi y hy) threshold)

theorem ignorance {old new : List Profile} {cap limit : Nat}
    (nonempty : old ≠ []) (inc : ∀ x ∈ old, x ∈ new) :
    ceiling new cap limit ≤ ceiling old cap limit :=
  caution nonempty (Nat.le_refl _) (Nat.le_refl _)
    (fun x hx => ⟨x,inc x hx,fun _ _ _ => Nat.le_refl _⟩)

theorem review_iff (ws : List Profile) (cap limit : Nat) :
    1 ≤ ceiling ws cap limit ↔ ws ≠ [] ∧ 1 ≤ cap ∧ Pass ws limit 1 := by
  rw [greatest]
  constructor
  · rintro (h | ⟨n,a,_,h⟩)
    · contradiction
    exact ⟨n,a,h 1 (by decide) (by decide)⟩
  · rintro ⟨n,a,h⟩
    refine Or.inr ⟨n,a,by decide,fun i lo hi => ?_⟩
    have : i = 1 := by omega
    exact this.symm ▸ h

/-- An exact update law. One newly plausible world binds precisely when
    its own feasible ceiling is below the previous ceiling. -/
theorem add_world (w : Profile) {ws : List Profile} (covered : ws ≠ [])
    (cap limit : Nat) :
    ceiling (w :: ws) cap limit = min (ceiling ws cap limit) (ceiling [w] cap limit) := by
  apply Nat.le_antisymm
  · exact Nat.le_min.mpr
      ⟨ignorance covered (fun x hx => List.mem_cons_of_mem _ hx),
       ignorance (by simp) (by simp)⟩
  · let t := min (ceiling ws cap limit) (ceiling [w] cap limit)
    have old : Feasible ws cap limit t := (greatest _ _ _ _).mp (Nat.min_le_left _ _)
    have extra : Feasible [w] cap limit t := (greatest _ _ _ _).mp (Nat.min_le_right _ _)
    apply (greatest _ _ _ _).mpr
    rcases old with z | ⟨_,a,b,h⟩
    · exact Or.inl z
    rcases extra with z | ⟨_,_,_,k⟩
    · exact Or.inl z
    refine Or.inr ⟨by simp,a,b,?_⟩
    intro i lo hi x hx
    rcases List.mem_cons.mp hx with rfl | mem
    · exact k i lo hi x (by simp)
    · exact h i lo hi x mem

/-- Any rule that sees the same evidence in all listed worlds must obey
    the robust ceiling if it respects the policy in each world separately.
    Only the supplied possibilities are covered. -/
theorem indistinguishable {Evidence : Type} (observe : Profile → Evidence)
    (rule : Evidence → Nat) (record : Evidence) (ws : List Profile)
    (cap limit : Nat) (covered : ws ≠ [])
    (same : ∀ w ∈ ws, observe w = record) :
    (∀ w ∈ ws, Feasible [w] cap limit (rule (observe w))) ↔
    rule record ≤ ceiling ws cap limit := by
  rw [greatest]
  constructor
  · intro h
    have each (w : Profile) (hw : w ∈ ws) : Feasible [w] cap limit (rule record) := by
      simpa only [same w hw] using h w hw
    by_cases zero : rule record = 0
    · exact Or.inl zero
    obtain ⟨w,hw⟩ := List.exists_mem_of_ne_nil ws covered
    obtain ⟨_,a,b,_⟩ := (each w hw).resolve_left zero
    refine Or.inr ⟨covered,a,b,?_⟩
    intro i lo hi x hx
    exact ((each x hx).resolve_left zero).2.2.2 i lo hi x (by simp)
  · intro h w hw
    rw [same w hw, ← greatest]
    exact Nat.le_trans ((greatest _ _ _ _).mpr h)
      (ignorance (by simp) (by simpa using hw))

/-- Same two marginal outcome lists, different counterfactual matching.
    Even a strict improvement in mean knowledge can hide a losing world. -/
private def kOnly (k : Nat) : Outcome := ⟨k,0,0,0⟩

theorem matching_matters :
    Robust [(kOnly 1,kOnly 0), (kOnly 3,kOnly 2)] ∧
    ¬ Robust [(kOnly 1,kOnly 2), (kOnly 3,kOnly 0)] := by
  simp [Robust, Better, kOnly]

theorem tied_world :
    ¬ Robust [(kOnly 1,kOnly 0), (kOnly 2,kOnly 2)] :=
  blocker (p := (kOnly 2,kOnly 2)) (by simp) (by decide)

/-- A single plausible bad outcome cuts a public ceiling to review.
    The same reviewer access needs its own authority. -/
def quiet : Profile := fun _ => 0
def uncertain : Profile := fun i => if i = 1 then 0 else 2

theorem review_survives :
    ceiling [quiet] 3 1 = 3 ∧
    ceiling [quiet, uncertain] 3 1 = 1 ∧
    ceiling [quiet, uncertain] 0 1 = 0 ∧
    ceiling [] 3 1 = 0 := by decide

/-- Individually quiet artifacts might jointly expose more. This witnesses
    a possible interaction. Predicting it requires an external assessment. -/
private def package (left right : Bool) : Profile :=
  if left && right then uncertain else quiet

theorem composition :
    ceiling [package true false] 3 1 = 3 ∧
    ceiling [package false true] 3 1 = 3 ∧
    ceiling [package true true] 3 1 = 1 := by decide

/-- A low public estimate cannot skip a failed intermediate review. -/
theorem no_skipping : ceiling [fun i => if i = 2 then 2 else 0] 3 1 = 1 := by
  decide

/-- Dominance and disclosure are distinct judgments. -/
theorem separate :
    (Robust [(kOnly 1,kOnly 0)] ∧ ceiling [quiet] 0 0 = 0) ∧
    (¬ Robust [(kOnly 0,kOnly 1)] ∧ ceiling [quiet] 3 0 = 3) := by
  simp [Robust, Better, kOnly]
  decide

/-- Equal numbers of plausible worlds need not mean equal permissions. -/
theorem count_is_insufficient :
    ceiling [quiet, fun _ => 1] 3 1 = 3 ∧
    ceiling [quiet, uncertain] 3 1 = 1 ∧
    ceiling [quiet, fun _ => 2] 3 1 = 0 := by decide

end GovernanceValue

#print axioms GovernanceValue.better_iff
#print axioms GovernanceValue.ordinal_iff
#print axioms GovernanceValue.robust_iff
#print axioms GovernanceValue.blocker
#print axioms GovernanceValue.greatest
#print axioms GovernanceValue.caution
#print axioms GovernanceValue.ignorance
#print axioms GovernanceValue.review_iff
#print axioms GovernanceValue.add_world
#print axioms GovernanceValue.indistinguishable
#print axioms GovernanceValue.matching_matters
#print axioms GovernanceValue.tied_world
#print axioms GovernanceValue.review_survives
#print axioms GovernanceValue.composition
#print axioms GovernanceValue.no_skipping
#print axioms GovernanceValue.separate
#print axioms GovernanceValue.count_is_insufficient
