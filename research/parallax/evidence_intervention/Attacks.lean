import Inquiry
namespace Inquiry.Attacks

/-- Same observed reply and endpoint, with an interim ceiling violation
    on a second possible path. A final-state check cannot tell them apart. -/
def clean : Event Bool Bool := ⟨true,true,[]⟩
def dip : Event Bool Bool := ⟨true,true,[⟨1,0⟩]⟩

def audit (authorized : Prop) (paths : Event Bool Bool → Prop) : Model Bool Unit Bool where
  current w := if w then ⟨1,2⟩ else ⟨0,2⟩
  permit _ _ := authorized
  dispatch _ _ := 1
  possible _ _ e := paths e

def start (w : Bool) := w = false
def good := audit True (fun e => e = clean)
def bad := audit True (fun e => e = clean ∨ e = dip)

theorem same_endpoints (a v : Bool) :
    After good start () a v ↔ After bad start () a v := by
  constructor
  · rintro ⟨w,e,hw,he,h1,h2⟩
    exact ⟨w,e,hw,Or.inl he,h1,h2⟩
  · rintro ⟨w,e,hw,he,h1,h2⟩
    change e = clean ∨ e = dip at he
    rcases he with rfl | rfl <;> exact ⟨w,clean,hw,rfl,h1,h2⟩

theorem opposite_verdicts : CanAsk good start () ∧ ¬ CanAsk bad start () := by
  constructor
  · simp [CanAsk, good, audit, start, Ready, Preserves, Fits, clean]
  · exact failed_prefix bad (w := false) (e := dip) (s := ⟨1,0⟩)
      rfl (Or.inr rfl) (by simp [dip]) (by decide)

theorem no_answer_can_repair (t : Bool → Nat) (d : Nat) :
    ¬ Starts bad t start () d := by
  intro h
  exact opposite_verdicts.2 ((starts_iff _ _ _ _ _).mp h).1

theorem reject_unknowns :
    ¬ CanAsk (audit False (fun e => e = clean)) start () ∧
    ¬ CanAsk (audit True (fun _ => False)) start () ∧
    ¬ CanAsk good (fun _ => False) () := by
  simp [CanAsk, Ready, audit, start]

/-- Two distinct successors share an answer. Both are individually
    safe, yet the new state label cannot be read through that answer. -/
def hidden : Model Bool Unit Bool where
  current _ := ⟨1,2⟩
  permit _ _ := True
  dispatch _ _ := 1
  possible _ _ e := ∃ x, e = ⟨true,x,[]⟩

theorem hidden_effect :
    CanAsk hidden start () ∧ ¬ Starts hidden Bool.toNat start () 0 := by
  constructor
  · refine ⟨⟨false,rfl⟩,?_⟩
    intro w _
    refine ⟨⟨trivial,Nat.le_refl _,by simp [hidden],⟨clean,true,rfl⟩⟩,?_⟩
    rintro e ⟨x,rfl⟩
    simp [Preserves, Fits, hidden]
  · intro h
    have same := ((one_step _ _ _ _).mp h).2 true false true
      ⟨false,⟨true,false,[]⟩,rfl,⟨false,rfl⟩,rfl,rfl⟩
      ⟨false,clean,rfl,⟨true,rfl⟩,rfl,rfl⟩
    contradiction

end Inquiry.Attacks

#print axioms Inquiry.Attacks.same_endpoints
#print axioms Inquiry.Attacks.opposite_verdicts
#print axioms Inquiry.Attacks.no_answer_can_repair
#print axioms Inquiry.Attacks.reject_unknowns
#print axioms Inquiry.Attacks.hidden_effect
