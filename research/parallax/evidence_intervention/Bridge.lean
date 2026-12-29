import Panel
namespace Inquiry.Panel

def model : Model State Question Bool where
  current s := ⟨s.reach,s.cap⟩
  permit _ _ := True
  dispatch s _ := s.reach + 1
  possible s q e := e = ⟨reply q s,advance q s,[]⟩

def members (ss : List State) (s : State) := s ∈ ss

theorem allowed_iff (ss : List State) (q : Question) :
    allowed ss q = true ↔ CanAsk model (members ss) q := by
  have n : (!ss.isEmpty) = true ↔ ∃ w, w ∈ ss := by cases ss <;> simp
  simp only [allowed, Bool.and_eq_true, n, List.all_eq_true, decide_eq_true_eq]
  simp [CanAsk, members, Ready, Preserves, model, Fits, advance,
    Nat.le_succ]

theorem child_eq (ss : List State) (q : Question) (a : Bool) :
    After model (members ss) q a = members (child ss q a) := by
  funext v
  apply propext
  simp [After, members, model, child, and_assoc]

def uniform (t : State → Nat) (S : State → Prop) : Prop :=
  ∀ x y, S x → S y → t x = t y

theorem agrees_iff (ss : List State) (t : State → Nat) :
    agrees t ss = true ↔ uniform t (members ss) := by
  simp only [agrees, List.all_eq_true, beq_iff_eq,uniform,members]
  constructor
  · exact fun h x y hx hy => h x hx y hy
  · exact fun h x hx y hy => h x y hx hy

/-- On a reachable safe branch, either the observer already knows the
    label or can identify it by asking the remaining question once.
    An empty branch is unreachable and vacuously uniform. -/
theorem resolve_iff (t : State → Nat) (ss : List State) (q : Question) :
    resolve t ss q = true ↔
    uniform t (members ss) ∨ Starts model t (members ss) q 0 := by
  simp only [resolve, Bool.or_eq_true, Bool.and_eq_true, agrees_iff, allowed_iff,
    one_step, child_eq]
  constructor
  · rintro (h | ⟨⟨ok,l⟩,r⟩)
    · exact Or.inl h
    exact Or.inr ⟨ok,fun a => by cases a; exact l; exact r⟩
  · rintro (h | ⟨ok,h⟩)
    · exact Or.inl h
    exact Or.inr ⟨⟨ok,h false⟩,h true⟩

theorem win_iff (t : State → Nat) (a b : Question) :
    win t a b = true ↔ CanAsk model (members initial) a ∧
      ∀ r, uniform t (After model (members initial) a r) ∨
        Starts model t (After model (members initial) a r) b 0 := by
  simp only [win,Bool.and_eq_true,allowed_iff,resolve_iff,child_eq]
  constructor
  · rintro ⟨⟨ok,l⟩,r⟩
    exact ⟨ok,fun x => by cases x; exact l; exact r⟩
  · rintro ⟨ok,h⟩
    exact ⟨⟨ok,h false⟩,h true⟩

/-- The finite solver supplies a genuine observation-based strategy
    in the general semantics. The converse would have to restrict the
    second question to b, as the grid does. -/
theorem policy_of_win {t : State → Nat} {a b : Question} (h : win t a b = true) :
    Starts model t (members initial) a 1 := by
  obtain ⟨ok,step⟩ := (win_iff t a b).mp h
  apply (starts_iff _ _ _ _ _).mpr
  refine ⟨ok,?_⟩
  rintro r ⟨u,hu⟩
  rcases step r with same | ⟨n,k,hk⟩
  · refine ⟨⟨u,hu⟩,.stop (t u),?_⟩
    intro v hv
    rw [Handles]
    refine ⟨?_,same u v hu hv⟩
    obtain ⟨w,e,hw,he,_,rfl⟩ := hv
    exact ((ok.2 w hw).2 e he).2.1
  · exact ⟨n,.ask b k,hk⟩

end Inquiry.Panel

#print axioms Inquiry.Panel.allowed_iff
#print axioms Inquiry.Panel.child_eq
#print axioms Inquiry.Panel.agrees_iff
#print axioms Inquiry.Panel.resolve_iff
#print axioms Inquiry.Panel.win_iff
#print axioms Inquiry.Panel.policy_of_win
