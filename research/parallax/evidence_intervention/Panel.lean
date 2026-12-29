import Inquiry
namespace Inquiry.Panel
open GovernanceValue

/-- Four latent worlds. The initial singleton ceilings come from #343. -/
def origin (w : Nat) := min (w + 1) 3
def profile (w : Nat) : Profile := fun i => if i ≤ origin w then 0 else 2

structure State where
  world : Nat
  cap : Nat
  reach : Nat

def initial := [0,1,2,3].map fun w => State.mk w (origin w) 0

theorem baseline :
    [0,1,2,3].map (fun w => ceiling [profile w] 3 1) =
    initial.map State.cap := by decide

structure Question where
  answers : Nat
  losses : Nat

def reply (q : Question) (s : State) := q.answers.testBit s.world

def advance (q : Question) (s : State) : State :=
  ⟨s.world, s.cap - (q.losses.testBit s.world).toNat, s.reach + 1⟩

def allowed (ss : List State) (q : Question) : Bool :=
  !ss.isEmpty && ss.all fun s =>
    decide (s.reach + 1 ≤ s.cap) &&
    decide ((advance q s).reach ≤ (advance q s).cap)

def child (ss : List State) (q : Question) (a : Bool) :=
  (ss.filter fun s => reply q s == a).map (advance q)

def agrees (t : State → Nat) (ss : List State) : Bool :=
  ss.all fun x => ss.all fun y => t x == t y

def resolve (t : State → Nat) (ss : List State) (q : Question) : Bool :=
  agrees t ss || (allowed ss q && agrees t (child ss q false) &&
    agrees t (child ss q true))

def win (t : State → Nat) (a b : Question) : Bool :=
  allowed initial a && resolve t (child initial a false) b &&
    resolve t (child initial a true) b

def original (s : State) := origin s.world

def row (a b : Question) : List Bool :=
  [allowed initial a, win original a b, win State.cap a b]

/-- Both orders permit the first question. Only one can finish. -/
theorem order_matters :
    row ⟨1,0⟩ ⟨2,0⟩ = [true,true,true] ∧
    row ⟨2,0⟩ ⟨1,0⟩ = [true,false,false] := by decide

/-- The old distinction disappears. The reply cannot reconstruct it. -/
theorem collapse :
    row ⟨1,12⟩ ⟨0,0⟩ = [true,false,true] ∧
    (initial.map (advance ⟨1,12⟩)).map State.cap = [1,2,2,2] := by decide

/-- Conversely the original ceiling can be known while the final
    ceiling is ambiguous, since a hidden loss splits a former tie. -/
theorem split_tie : row ⟨1,4⟩ ⟨2,0⟩ = [true,true,false] := by decide

theorem unsafe_reply : row ⟨1,1⟩ ⟨2,0⟩ = [false,false,false] := by decide

theorem cumulative :
    allowed initial ⟨2,2⟩ = true ∧
    allowed (child initial ⟨1,0⟩ false) ⟨2,2⟩ = false := by decide

end Inquiry.Panel

#print axioms Inquiry.Panel.baseline
#print axioms Inquiry.Panel.order_matters
#print axioms Inquiry.Panel.collapse
#print axioms Inquiry.Panel.split_tie
#print axioms Inquiry.Panel.unsafe_reply
#print axioms Inquiry.Panel.cumulative
