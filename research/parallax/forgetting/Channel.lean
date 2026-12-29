import Std

namespace Channel
variable {S M P A T L : Type}

/-- S includes the held-fixed world and noise tape. P indexes the allowed
    readers. A may itself be a sequence. M is the memory at a chosen cut. -/
def profile (reader : P → S → M → A) (outcome : S → A → T) (m : M) :=
  fun p s => outcome s (reader p s m)

/-- A label preserves all target effects exactly if every reader in the
    fixed menu can recover its target profile. This is a model-side test,
    not a claim that an agent can observe the held-fixed world. -/
theorem profileTest (reader : P → S → M → A) (outcome : S → A → T) (code : M → L) :
    (∀ x y, code x = code y → profile reader outcome x = profile reader outcome y) ↔
    ¬ ∃ x y p s, code x = code y ∧ outcome s (reader p s x) ≠ outcome s (reader p s y) := by
  constructor
  · rintro h ⟨x,y,p,s,e,ne⟩
    exact ne (congrFun (congrFun (h x y e) p) s)
  · intro h x y e
    funext p s
    exact Classical.byContradiction (fun ne => h ⟨x,y,p,s,e,ne⟩)

/-- Sharp when the policy family can route either memory to any of two
    actions in the chosen state. Without this assumption the forward
    implication holds but the reverse can fail. -/
theorem power (reader : P → S → M → A) (outcome : S → A → T)
    (x y : M) (s : S)
    (route : ∀ a b, ∃ p, reader p s x = a ∧ reader p s y = b) :
    (∃ p, outcome s (reader p s x) ≠ outcome s (reader p s y)) ↔
    ∃ a b, outcome s a ≠ outcome s b := by
  constructor
  · rintro ⟨p,ne⟩
    exact ⟨_,_,ne⟩
  · rintro ⟨a,b,ne⟩
    obtain ⟨p,u,v⟩ := route a b
    exact ⟨p, by rw [u,v]; exact ne⟩

/-- One other context bit. The two intervention differences are d0,d1.
    Their sum and difference are the unnormalized main and interaction
    coefficients of this derivative. Squaring first cannot hide cancellation. -/
theorem energy (d0 d1 : Int) :
    (d0 + d1)*(d0 + d1) + (d0 - d1)*(d0 - d1) =
    2*(d0*d0 + d1*d1) := by
  simp only [Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub]
  omega

/-- Disjoint gates. A change of action is possible, and the two actions
    can change a target, but never under the same context. -/
def gate (context memory : Bool) := context && memory
def downstream (context action : Bool) := !context && action

theorem misaligned :
    gate true false ≠ gate true true ∧ downstream false false ≠ downstream false true ∧
    ∀ c x y, downstream c (gate c x) = downstream c (gate c y) := by decide

#print axioms profileTest
#print axioms power
#print axioms energy
#print axioms misaligned
end Channel
